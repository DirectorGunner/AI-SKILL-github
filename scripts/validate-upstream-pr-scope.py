#!/usr/bin/env python3
"""Validate a declared contribution scope without mutating the repository."""

from __future__ import annotations

import argparse
import dataclasses
import difflib
import fnmatch
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path, PurePosixPath
from typing import Any, Iterable
from urllib.parse import urlparse


SCHEMA_VERSION = 1
STATUSES = ("passed", "failed", "warned", "skipped", "not_run")
WAIVABLE_CHECK_IDS = {
    "churn.mechanical_substitution",
    "churn.existing_files",
    "churn.existing_lines",
    "scope.declared_path_missing",
}
IDENTIFIER_OR_TOKEN = re.compile(
    r"[A-Za-z_][A-Za-z0-9_]*|0[xX][0-9A-Fa-f]+|\d+(?:\.\d+)?|[^\s]"
)
HEX_SHA = re.compile(r"^[0-9A-Fa-f]{40}(?:[0-9A-Fa-f]{24})?$")


class InputError(ValueError):
    """The caller supplied an invalid manifest, path, or repository."""


def strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON property: {key}")
        result[key] = value
    return result


def require_object(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InputError(f"{label} must be an object")
    return value


def require_keys(
    value: dict[str, Any],
    label: str,
    required: Iterable[str],
    optional: Iterable[str] = (),
) -> None:
    required_set = set(required)
    allowed = required_set | set(optional)
    missing = sorted(required_set - set(value))
    unknown = sorted(set(value) - allowed)
    if missing:
        raise InputError(f"{label} missing required properties: {missing}")
    if unknown:
        raise InputError(f"{label} has unknown properties: {unknown}")


def require_string(value: Any, label: str, *, nonempty: bool = True) -> str:
    if not isinstance(value, str):
        raise InputError(f"{label} must be a string")
    if nonempty and not value.strip():
        raise InputError(f"{label} must not be empty")
    return value


def require_bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise InputError(f"{label} must be a boolean")
    return value


def require_nonnegative_int(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InputError(f"{label} must be a nonnegative integer")
    return value


def normalize_pattern(value: Any, label: str) -> str:
    pattern = require_string(value, label)
    if "\\" in pattern:
        raise InputError(f"{label} must use forward slashes")
    if pattern.startswith("/") or re.match(r"^[A-Za-z]:", pattern):
        raise InputError(f"{label} must be repository-relative")
    parts = PurePosixPath(pattern).parts
    if ".." in parts or "." in parts:
        raise InputError(f"{label} must not contain traversal segments")
    return pattern


def require_pattern_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise InputError(f"{label} must be an array")
    result = [normalize_pattern(item, f"{label}[{index}]") for index, item in enumerate(value)]
    if len(result) != len(set(result)):
        raise InputError(f"{label} contains duplicate patterns")
    return result


def require_string_list(value: Any, label: str, *, allow_empty: bool = True) -> list[str]:
    if not isinstance(value, list):
        raise InputError(f"{label} must be an array")
    result = [require_string(item, f"{label}[{index}]") for index, item in enumerate(value)]
    if not allow_empty and not result:
        raise InputError(f"{label} must contain at least one declaration")
    if len(result) != len(set(result)):
        raise InputError(f"{label} contains duplicate values")
    return result


@dataclasses.dataclass(frozen=True)
class RenameRule:
    old: str
    new: str


@dataclasses.dataclass(frozen=True)
class ProtectedPath:
    pattern: str
    reason: str


@dataclasses.dataclass(frozen=True)
class ProtectedMatch:
    path: str
    regex: str
    reason: str


@dataclasses.dataclass(frozen=True)
class Waiver:
    check_id: str
    path: str | None
    reason: str
    approved_by: str
    date: str


@dataclasses.dataclass(frozen=True)
class Manifest:
    upstream: str
    remote: str
    base_ref: str
    base_sha: str
    intent: str
    exclusions: tuple[str, ...]
    invariants: tuple[str, ...]
    required_checks: tuple[str, ...]
    owner_reserved_actions: tuple[str, ...]
    allowed_modified: tuple[str, ...]
    allowed_added: tuple[str, ...]
    allowed_deleted: tuple[str, ...]
    allowed_renamed: tuple[RenameRule, ...]
    allowed_binary: tuple[str, ...]
    protected: tuple[ProtectedPath, ...]
    protected_matches: tuple[ProtectedMatch, ...]
    existing_line_endings: str
    existing_bom: str
    new_line_endings: str
    reject_whitespace_only: bool
    mechanical_substitution_count: int
    existing_files_changed: int
    existing_lines_changed: int
    waivers: tuple[Waiver, ...]


def load_manifest(path: Path) -> tuple[Manifest, str]:
    try:
        raw = path.read_bytes()
    except OSError as exception:
        raise InputError(f"cannot read manifest: {exception}") from exception
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError as exception:
        raise InputError("manifest must be BOM-less UTF-8") from exception
    try:
        data = json.loads(decoded, object_pairs_hook=strict_object)
    except json.JSONDecodeError as exception:
        raise InputError(f"invalid JSON: {exception}") from exception

    root = require_object(data, "manifest")
    require_keys(
        root,
        "manifest",
        (
            "schema_version",
            "repository",
            "intent",
            "exclusions",
            "invariants",
            "required_checks",
            "owner_reserved_actions",
            "paths",
            "text_policy",
            "review_thresholds",
            "waivers",
        ),
    )
    if root["schema_version"] != SCHEMA_VERSION:
        raise InputError(f"schema_version must be {SCHEMA_VERSION}")

    repository = require_object(root["repository"], "repository")
    require_keys(repository, "repository", ("upstream", "remote", "base_ref", "base_sha"))
    base_sha = require_string(repository["base_sha"], "repository.base_sha").lower()
    if HEX_SHA.fullmatch(base_sha) is None:
        raise InputError("repository.base_sha must be a full 40- or 64-character Git object ID")

    paths = require_object(root["paths"], "paths")
    require_keys(
        paths,
        "paths",
        (
            "allowed_modified",
            "allowed_added",
            "allowed_deleted",
            "allowed_renamed",
            "allowed_binary",
            "protected",
            "protected_matches",
        ),
    )
    allowed_modified = require_pattern_list(paths["allowed_modified"], "paths.allowed_modified")
    allowed_added = require_pattern_list(paths["allowed_added"], "paths.allowed_added")
    allowed_deleted = require_pattern_list(paths["allowed_deleted"], "paths.allowed_deleted")
    allowed_binary = require_pattern_list(paths["allowed_binary"], "paths.allowed_binary")

    if not isinstance(paths["allowed_renamed"], list):
        raise InputError("paths.allowed_renamed must be an array")
    renames: list[RenameRule] = []
    for index, item in enumerate(paths["allowed_renamed"]):
        obj = require_object(item, f"paths.allowed_renamed[{index}]")
        require_keys(obj, f"paths.allowed_renamed[{index}]", ("from", "to"))
        renames.append(
            RenameRule(
                normalize_pattern(obj["from"], f"paths.allowed_renamed[{index}].from"),
                normalize_pattern(obj["to"], f"paths.allowed_renamed[{index}].to"),
            )
        )

    if not isinstance(paths["protected"], list):
        raise InputError("paths.protected must be an array")
    protected: list[ProtectedPath] = []
    for index, item in enumerate(paths["protected"]):
        obj = require_object(item, f"paths.protected[{index}]")
        require_keys(obj, f"paths.protected[{index}]", ("path", "reason"))
        protected.append(
            ProtectedPath(
                normalize_pattern(obj["path"], f"paths.protected[{index}].path"),
                require_string(obj["reason"], f"paths.protected[{index}].reason"),
            )
        )

    if not isinstance(paths["protected_matches"], list):
        raise InputError("paths.protected_matches must be an array")
    protected_matches: list[ProtectedMatch] = []
    for index, item in enumerate(paths["protected_matches"]):
        obj = require_object(item, f"paths.protected_matches[{index}]")
        require_keys(obj, f"paths.protected_matches[{index}]", ("path", "regex", "reason"))
        regex = require_string(obj["regex"], f"paths.protected_matches[{index}].regex")
        try:
            re.compile(regex)
        except re.error as exception:
            raise InputError(
                f"paths.protected_matches[{index}].regex is invalid: {exception}"
            ) from exception
        protected_matches.append(
            ProtectedMatch(
                normalize_pattern(obj["path"], f"paths.protected_matches[{index}].path"),
                regex,
                require_string(obj["reason"], f"paths.protected_matches[{index}].reason"),
            )
        )

    text_policy = require_object(root["text_policy"], "text_policy")
    require_keys(
        text_policy,
        "text_policy",
        ("existing_line_endings", "existing_bom", "new_line_endings", "reject_whitespace_only"),
    )
    existing_line_endings = require_string(
        text_policy["existing_line_endings"], "text_policy.existing_line_endings"
    )
    existing_bom = require_string(text_policy["existing_bom"], "text_policy.existing_bom")
    new_line_endings = require_string(
        text_policy["new_line_endings"], "text_policy.new_line_endings"
    )
    if existing_line_endings not in {"preserve", "lf", "crlf", "any"}:
        raise InputError("text_policy.existing_line_endings has an unsupported value")
    if existing_bom not in {"preserve", "forbid", "any"}:
        raise InputError("text_policy.existing_bom has an unsupported value")
    if new_line_endings not in {"lf", "crlf", "any"}:
        raise InputError("text_policy.new_line_endings has an unsupported value")

    thresholds = require_object(root["review_thresholds"], "review_thresholds")
    require_keys(
        thresholds,
        "review_thresholds",
        ("mechanical_substitution_count", "existing_files_changed", "existing_lines_changed"),
    )

    if not isinstance(root["waivers"], list):
        raise InputError("waivers must be an array")
    waivers: list[Waiver] = []
    for index, item in enumerate(root["waivers"]):
        obj = require_object(item, f"waivers[{index}]")
        require_keys(
            obj,
            f"waivers[{index}]",
            ("check_id", "reason", "approved_by", "date"),
            ("path",),
        )
        check_id = require_string(obj["check_id"], f"waivers[{index}].check_id")
        if check_id not in WAIVABLE_CHECK_IDS:
            raise InputError(
                f"waivers[{index}] targets hard or unsupported check {check_id}; "
                f"allowed review-only checks are {sorted(WAIVABLE_CHECK_IDS)}"
            )
        waiver_path = obj.get("path")
        if waiver_path is not None:
            waiver_path = normalize_pattern(waiver_path, f"waivers[{index}].path")
        waivers.append(
            Waiver(
                check_id,
                waiver_path,
                require_string(obj["reason"], f"waivers[{index}].reason"),
                require_string(obj["approved_by"], f"waivers[{index}].approved_by"),
                require_string(obj["date"], f"waivers[{index}].date"),
            )
        )

    manifest = Manifest(
        require_string(repository["upstream"], "repository.upstream"),
        require_string(repository["remote"], "repository.remote"),
        require_string(repository["base_ref"], "repository.base_ref"),
        base_sha,
        require_string(root["intent"], "intent"),
        tuple(require_string_list(root["exclusions"], "exclusions")),
        tuple(require_string_list(root["invariants"], "invariants", allow_empty=False)),
        tuple(require_string_list(root["required_checks"], "required_checks", allow_empty=False)),
        tuple(
            require_string_list(
                root["owner_reserved_actions"],
                "owner_reserved_actions",
                allow_empty=False,
            )
        ),
        tuple(allowed_modified),
        tuple(allowed_added),
        tuple(allowed_deleted),
        tuple(renames),
        tuple(allowed_binary),
        tuple(protected),
        tuple(protected_matches),
        existing_line_endings,
        existing_bom,
        new_line_endings,
        require_bool(text_policy["reject_whitespace_only"], "text_policy.reject_whitespace_only"),
        require_nonnegative_int(
            thresholds["mechanical_substitution_count"],
            "review_thresholds.mechanical_substitution_count",
        ),
        require_nonnegative_int(
            thresholds["existing_files_changed"], "review_thresholds.existing_files_changed"
        ),
        require_nonnegative_int(
            thresholds["existing_lines_changed"], "review_thresholds.existing_lines_changed"
        ),
        tuple(waivers),
    )
    return manifest, hashlib.sha256(raw).hexdigest()


@dataclasses.dataclass
class Check:
    check_id: str
    status: str
    detail: str
    path: str | None = None
    waived: bool = False


class Report:
    def __init__(self, manifest: Manifest | None = None) -> None:
        self.manifest = manifest
        self.checks: list[Check] = []

    def add(self, check_id: str, status: str, detail: str, path: str | None = None) -> None:
        if status not in STATUSES:
            raise AssertionError(f"unknown status: {status}")
        waived = False
        if status in {"failed", "warned"} and self.manifest is not None:
            for waiver in self.manifest.waivers:
                if waiver.check_id != check_id:
                    continue
                if waiver.path is not None and path is not None and not path_matches(path, waiver.path):
                    continue
                if waiver.path is not None and path is None:
                    continue
                status = "passed"
                waived = True
                detail = (
                    f"WAIVED by {waiver.approved_by} on {waiver.date}: {waiver.reason}; "
                    f"original finding: {detail}"
                )
                break
        self.checks.append(Check(check_id, status, detail, path, waived))

    def as_dict(
        self,
        *,
        command: str,
        manifest_sha256: str | None,
        source_identity: str | None,
        strict: bool,
    ) -> dict[str, Any]:
        counts = {status: sum(check.status == status for check in self.checks) for status in STATUSES}
        return {
            "schema_version": 1,
            "command": command,
            "manifest_sha256": manifest_sha256,
            "source_identity": source_identity,
            "strict": strict,
            "summary": {
                **counts,
                "strict_blocked": bool(counts["failed"] or (strict and counts["warned"])),
            },
            "checks": [dataclasses.asdict(check) for check in self.checks],
        }


def run_git(
    repo: Path,
    args: list[str],
    *,
    check: bool = True,
    text: bool = False,
) -> subprocess.CompletedProcess[Any]:
    environment = os.environ.copy()
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    environment["GIT_TERMINAL_PROMPT"] = "0"
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=environment,
        capture_output=True,
        text=text,
        encoding="utf-8" if text else None,
        errors="replace" if text else None,
        check=False,
    )
    if check and result.returncode != 0:
        stderr = result.stderr.strip() if text else result.stderr.decode("utf-8", "replace").strip()
        raise InputError(f"git {' '.join(args)} failed: {stderr}")
    return result


def resolve_commit(repo: Path, revision: str) -> str:
    return run_git(repo, ["rev-parse", "--verify", f"{revision}^{{commit}}"], text=True).stdout.strip().lower()


def path_matches(path: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(path, pattern)


def any_match(path: str, patterns: Iterable[str]) -> bool:
    return any(path_matches(path, pattern) for pattern in patterns)


def remote_slug(url: str) -> tuple[str, str] | None:
    value = url.strip()
    if re.match(r"^[^/@]+@[^:]+:.+$", value):
        host, path = value.split("@", 1)[1].split(":", 1)
    else:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https", "ssh", "git"} or not parsed.hostname:
            return None
        host = parsed.hostname
        path = parsed.path.lstrip("/")
    if path.endswith(".git"):
        path = path[:-4]
    if len(PurePosixPath(path).parts) < 2:
        return None
    return host.casefold(), "/".join(PurePosixPath(path).parts[-2:]).casefold()


def upstream_matches(declared: str, actual_url: str) -> bool:
    parsed = remote_slug(actual_url)
    if parsed is None:
        return False
    actual_host, actual_path = parsed
    declared_value = declared.strip().removesuffix(".git").strip("/")
    parts = declared_value.split("/")
    if len(parts) == 2:
        return actual_path == declared_value.casefold()
    if len(parts) == 3:
        return actual_host == parts[0].casefold() and actual_path == "/".join(parts[1:]).casefold()
    return False


@dataclasses.dataclass(frozen=True)
class Change:
    status: str
    path: str
    old_path: str | None = None
    untracked: bool = False


def parse_name_status(raw: bytes) -> list[Change]:
    fields = raw.decode("utf-8", "surrogateescape").split("\0")
    if fields and fields[-1] == "":
        fields.pop()
    changes: list[Change] = []
    index = 0
    while index < len(fields):
        status_field = fields[index]
        index += 1
        status = status_field[:1]
        if status in {"R", "C"}:
            if index + 1 >= len(fields):
                raise InputError("malformed Git rename/copy status output")
            old_path, new_path = fields[index], fields[index + 1]
            index += 2
            changes.append(Change(status, new_path, old_path))
        else:
            if index >= len(fields):
                raise InputError("malformed Git name-status output")
            changes.append(Change(status, fields[index]))
            index += 1
    return changes


def parse_numstat(raw: bytes) -> list[tuple[int | None, int | None, tuple[str, ...]]]:
    """Parse `git diff --numstat -z`, including its rename/copy form."""
    fields = raw.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    rows: list[tuple[int | None, int | None, tuple[str, ...]]] = []
    index = 0
    while index < len(fields):
        header = fields[index]
        index += 1
        parts = header.split(b"\t", 2)
        if len(parts) != 3:
            raise InputError("malformed Git numstat output")
        added_raw, deleted_raw, path_raw = parts
        added = int(added_raw) if added_raw.isdigit() else None
        deleted = int(deleted_raw) if deleted_raw.isdigit() else None
        if path_raw:
            paths = (path_raw.decode("utf-8", "surrogateescape"),)
        else:
            if index + 1 >= len(fields):
                raise InputError("malformed Git numstat rename/copy output")
            paths = (
                fields[index].decode("utf-8", "surrogateescape"),
                fields[index + 1].decode("utf-8", "surrogateescape"),
            )
            index += 2
        rows.append((added, deleted, paths))
    return rows


def read_index_blob(repo: Path, path: str) -> bytes | None:
    result = run_git(repo, ["show", f":{path}"], check=False)
    return result.stdout if result.returncode == 0 else None


def git_blob(repo: Path, revision: str, path: str) -> bytes | None:
    result = run_git(repo, ["show", f"{revision}:{path}"], check=False)
    return result.stdout if result.returncode == 0 else None


def read_candidate(repo: Path, mode: str, path: str, head: str) -> bytes | None:
    if mode == "worktree":
        candidate = (repo / Path(path)).resolve()
        try:
            candidate.relative_to(repo.resolve())
        except ValueError as exception:
            raise InputError(f"candidate path escapes repository: {path}") from exception
        return candidate.read_bytes() if candidate.is_file() else None
    if mode == "index":
        return read_index_blob(repo, path)
    return git_blob(repo, resolve_commit(repo, head), path)


def snapshot_bytes(
    repo: Path,
    manifest: Manifest,
    changes: list[Change],
    mode: str,
    head: str,
) -> bytes:
    chunks = [manifest.base_sha.encode(), b"\0", mode.encode(), b"\0"]
    for change in sorted(changes, key=lambda item: (item.path, item.status, item.old_path or "")):
        chunks.extend(
            [
                change.status.encode(),
                b"\0",
                (change.old_path or "").encode("utf-8", "surrogateescape"),
                b"\0",
                change.path.encode("utf-8", "surrogateescape"),
                b"\0",
            ]
        )
        candidate = read_candidate(repo, mode, change.path, head)
        if candidate is not None:
            chunks.extend([hashlib.sha256(candidate).digest(), b"\0"])
    return b"".join(chunks)


def collect_changes(repo: Path, manifest: Manifest, mode: str, head: str) -> tuple[list[Change], str]:
    base = manifest.base_sha
    if mode == "worktree":
        raw = run_git(repo, ["diff", "--name-status", "-z", "--find-renames", base, "--"]).stdout
        changes = parse_name_status(raw)
        known = {change.path for change in changes}
        untracked_raw = run_git(repo, ["ls-files", "--others", "--exclude-standard", "-z"]).stdout
        untracked = untracked_raw.decode("utf-8", "surrogateescape").split("\0")
        changes.extend(
            Change("A", path, untracked=True)
            for path in untracked
            if path and path not in known
        )
        identity = hashlib.sha256(snapshot_bytes(repo, manifest, changes, mode, head)).hexdigest()
        return sorted(changes, key=lambda change: (change.path.casefold(), change.status)), identity
    if mode == "index":
        raw = run_git(repo, ["diff", "--cached", "--name-status", "-z", "--find-renames", base, "--"]).stdout
        changes = parse_name_status(raw)
        identity = hashlib.sha256(snapshot_bytes(repo, manifest, changes, mode, head)).hexdigest()
        return changes, identity

    head_sha = resolve_commit(repo, head)
    raw = run_git(
        repo,
        ["diff", "--name-status", "-z", "--find-renames", f"{base}...{head_sha}", "--"],
    ).stdout
    return parse_name_status(raw), head_sha


def decode_text(data: bytes | None) -> tuple[str, bool] | None:
    if data is None or b"\0" in data:
        return None
    bom = data.startswith(b"\xef\xbb\xbf")
    try:
        return data.decode("utf-8-sig"), bom
    except UnicodeDecodeError:
        return None


def newline_style(data: bytes) -> str:
    crlf = data.count(b"\r\n")
    without_crlf = data.replace(b"\r\n", b"")
    lf = without_crlf.count(b"\n")
    cr = without_crlf.count(b"\r")
    kinds = sum(bool(count) for count in (crlf, lf, cr))
    if kinds == 0:
        return "none"
    if kinds > 1:
        return "mixed"
    if crlf:
        return "crlf"
    if lf:
        return "lf"
    return "cr"


def style_satisfies(style: str, required: str) -> bool:
    return required == "any" or style == "none" or style == required


def diff_args(mode: str, base: str, head: str, *options: str) -> list[str]:
    if mode == "worktree":
        return ["diff", *options, base, "--"]
    if mode == "index":
        return ["diff", "--cached", *options, base, "--"]
    return ["diff", *options, f"{base}...{head}", "--"]


def diff_text(repo: Path, manifest: Manifest, mode: str, head: str) -> str:
    result = run_git(
        repo,
        diff_args(mode, manifest.base_sha, head, "--no-color", "--no-ext-diff", "--unified=0"),
        text=True,
    )
    return result.stdout


def repeated_replacements(patch: str) -> dict[tuple[str, str], int]:
    counts: dict[tuple[str, str], int] = {}
    deleted: list[str] = []
    added: list[str] = []

    def flush() -> None:
        if not deleted or not added:
            deleted.clear()
            added.clear()
            return
        pairs: list[tuple[str, str]] = []
        if len(deleted) == len(added):
            pairs = list(zip(deleted, added))
        else:
            matcher = difflib.SequenceMatcher(None, deleted, added, autojunk=False)
            for tag, old_start, old_end, new_start, new_end in matcher.get_opcodes():
                if tag == "replace":
                    pairs.extend(zip(deleted[old_start:old_end], added[new_start:new_end]))
        for old_line, new_line in pairs:
            if difflib.SequenceMatcher(None, old_line, new_line, autojunk=False).ratio() < 0.45:
                continue
            old_tokens = IDENTIFIER_OR_TOKEN.findall(old_line)
            new_tokens = IDENTIFIER_OR_TOKEN.findall(new_line)
            matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens, autojunk=False)
            replacements: list[tuple[str, str]] = []
            for tag, old_start, old_end, new_start, new_end in matcher.get_opcodes():
                if tag in {"replace", "delete", "insert"}:
                    old_part = " ".join(old_tokens[old_start:old_end]) or "<empty>"
                    new_part = " ".join(new_tokens[new_start:new_end]) or "<empty>"
                    replacements.append((old_part, new_part))
            if len(replacements) == 1:
                key = replacements[0]
                counts[key] = counts.get(key, 0) + 1
        deleted.clear()
        added.clear()

    for line in patch.splitlines():
        if line.startswith("@@") or line.startswith("diff --git"):
            flush()
            continue
        if line.startswith("---") or line.startswith("+++"):
            continue
        if line.startswith("-"):
            deleted.append(line[1:])
        elif line.startswith("+"):
            added.append(line[1:])
        elif deleted or added:
            flush()
    flush()
    return counts


def list_base_paths(repo: Path, base: str) -> list[str]:
    raw = run_git(repo, ["ls-tree", "-r", "--name-only", "-z", base]).stdout
    return [path for path in raw.decode("utf-8", "surrogateescape").split("\0") if path]


def emit_common_checks(
    report: Report,
    repo: Path,
    manifest: Manifest,
    manifest_sha: str,
    approved_manifest_sha: str | None,
) -> None:
    report.add(
        "manifest.declarations",
        "passed",
        (
            f"exclusions={len(manifest.exclusions)} invariants={len(manifest.invariants)} "
            f"required_checks={len(manifest.required_checks)} "
            f"owner_reserved_actions={len(manifest.owner_reserved_actions)}; "
            "these declarations require manual review"
        ),
    )
    if approved_manifest_sha is None:
        report.add(
            "manifest.approved_hash",
            "warned",
            f"manifest is not bound to an approved SHA-256; current={manifest_sha}",
        )
    elif approved_manifest_sha.casefold() != manifest_sha.casefold():
        report.add(
            "manifest.approved_hash",
            "failed",
            f"approved={approved_manifest_sha} current={manifest_sha}",
        )
    else:
        report.add("manifest.approved_hash", "passed", f"approved SHA-256 matches {manifest_sha}")

    root = Path(run_git(repo, ["rev-parse", "--show-toplevel"], text=True).stdout.strip()).resolve()
    if root != repo.resolve():
        report.add("repository.root", "failed", f"repo={repo.resolve()} actual_root={root}")
    else:
        report.add("repository.root", "passed", f"repository root is {root}")

    remote_result = run_git(repo, ["remote", "get-url", manifest.remote], check=False, text=True)
    if remote_result.returncode != 0:
        report.add("repository.remote", "failed", f"remote {manifest.remote!r} is unavailable")
    else:
        url = remote_result.stdout.strip()
        if upstream_matches(manifest.upstream, url):
            report.add("repository.remote", "passed", f"{manifest.remote} resolves to {url}")
        else:
            report.add(
                "repository.remote",
                "failed",
                f"declared upstream {manifest.upstream!r} does not match {url!r}",
            )

    resolved = resolve_commit(repo, manifest.base_ref)
    if resolved != manifest.base_sha:
        report.add(
            "base.identity",
            "failed",
            f"{manifest.base_ref} resolves to {resolved}, expected {manifest.base_sha}",
        )
    else:
        report.add("base.identity", "passed", f"base is {resolved}")


def validate_preflight(report: Report, repo: Path, manifest: Manifest) -> str:
    base_paths = list_base_paths(repo, manifest.base_sha)
    for protected in manifest.protected:
        matches = [path for path in base_paths if path_matches(path, protected.pattern)]
        report.add(
            "scope.protected_declared",
            "passed" if matches else "failed",
            (
                f"protected pattern matches {len(matches)} base path(s): {protected.reason}"
                if matches
                else f"protected pattern matches no base path: {protected.reason}"
            ),
            protected.pattern,
        )
    if not manifest.protected:
        report.add("scope.protected_declared", "warned", "no protected upstream paths were declared")

    for protected_match in manifest.protected_matches:
        if protected_match.path not in base_paths:
            report.add(
                "scope.protected_match_declared",
                "failed",
                "protected-match path is absent from the base",
                protected_match.path,
            )
            continue
        text = decode_text(git_blob(repo, manifest.base_sha, protected_match.path))
        matches = re.findall(protected_match.regex, text[0]) if text is not None else []
        report.add(
            "scope.protected_match_declared",
            "passed" if matches else "failed",
            (
                f"protected regex matches {len(matches)} base fragment(s): {protected_match.reason}"
                if matches
                else f"protected regex is not comparable or matches no base fragment: {protected_match.reason}"
            ),
            protected_match.path,
        )
    if not manifest.protected_matches:
        report.add("scope.protected_match_declared", "skipped", "no protected text matches declared")

    dirty = run_git(repo, ["status", "--porcelain=v1", "-z"]).stdout
    if dirty:
        report.add(
            "repository.preexisting_changes",
            "warned",
            "repository already has changes; isolate or declare them before treating this as a pre-edit baseline",
        )
    else:
        report.add("repository.preexisting_changes", "passed", "repository is clean at preflight")
    report.add("scope.proposed_diff", "not_run", "preflight does not inspect a proposed diff")
    return manifest.base_sha


def verify_scope(
    report: Report,
    repo: Path,
    manifest: Manifest,
    mode: str,
    head: str,
) -> str:
    changes, identity = collect_changes(repo, manifest, mode, head)
    candidate_head = identity if mode == "range" else head
    if mode == "range":
        ancestor = run_git(repo, ["merge-base", "--is-ancestor", manifest.base_sha, identity], check=False)
        report.add(
            "base.ancestor",
            "passed" if ancestor.returncode == 0 else "failed",
            "base is an ancestor of the proposed head" if ancestor.returncode == 0 else "base is not an ancestor of the proposed head",
        )
    else:
        report.add("base.ancestor", "skipped", f"ancestor check does not apply to {mode} mode")

    declared_patterns = {
        "M": manifest.allowed_modified,
        "A": manifest.allowed_added,
        "D": manifest.allowed_deleted,
    }
    used_patterns: set[tuple[str, str]] = set()
    existing_paths_changed: set[str] = set()

    for change in changes:
        protected_hit = next(
            (
                protected
                for protected in manifest.protected
                if path_matches(change.path, protected.pattern)
                or (change.old_path is not None and path_matches(change.old_path, protected.pattern))
            ),
            None,
        )
        report.add(
            "scope.protected_path",
            "failed" if protected_hit else "passed",
            f"protected upstream path changed: {protected_hit.reason}" if protected_hit else "path is outside protected patterns",
            change.path,
        )

        if change.status in {"R", "C"}:
            allowed = any(rule.old == change.old_path and rule.new == change.path for rule in manifest.allowed_renamed)
            report.add(
                "scope.rename",
                "passed" if allowed else "failed",
                f"declared {change.status} {change.old_path} -> {change.path}" if allowed else f"undeclared {change.status} {change.old_path} -> {change.path}",
                change.path,
            )
            if change.old_path:
                existing_paths_changed.add(change.old_path)
            continue

        expected = declared_patterns.get(change.status)
        if expected is None:
            report.add("scope.unexpected_status", "failed", f"unsupported or conflicted Git status {change.status}", change.path)
            continue
        matching = [pattern for pattern in expected if path_matches(change.path, pattern)]
        report.add(
            "scope.changed_path",
            "passed" if matching else "failed",
            f"{change.status} is declared by {matching[0]}" if matching else f"{change.status} path is outside the declared allowlist",
            change.path,
        )
        used_patterns.update((change.status, pattern) for pattern in matching)
        if change.status in {"M", "D"}:
            existing_paths_changed.add(change.path)

    all_declared = {
        *(("M", pattern) for pattern in manifest.allowed_modified),
        *(("A", pattern) for pattern in manifest.allowed_added),
        *(("D", pattern) for pattern in manifest.allowed_deleted),
    }
    for status, pattern in sorted(all_declared - used_patterns):
        report.add("scope.declared_path_missing", "warned", f"declared {status} pattern matched no proposed change", pattern)
    if not changes:
        report.add("scope.changed_path", "warned", "proposed snapshot contains no changes")

    base_paths = list_base_paths(repo, manifest.base_sha)
    for protected in manifest.protected:
        for path in (path for path in base_paths if path_matches(path, protected.pattern)):
            base_data = git_blob(repo, manifest.base_sha, path)
            proposed = read_candidate(repo, mode, path, candidate_head)
            report.add(
                "scope.protected_bytes",
                "passed" if base_data == proposed else "failed",
                "protected bytes match the base" if base_data == proposed else f"protected bytes differ from the base: {protected.reason}",
                path,
            )
    if not manifest.protected:
        report.add("scope.protected_bytes", "warned", "no protected upstream paths were declared")

    for protected_match in manifest.protected_matches:
        base_decoded = decode_text(git_blob(repo, manifest.base_sha, protected_match.path))
        proposed_decoded = decode_text(read_candidate(repo, mode, protected_match.path, candidate_head))
        if base_decoded is None or proposed_decoded is None:
            report.add("scope.protected_match", "failed", "protected text match cannot be compared as UTF-8", protected_match.path)
            continue
        base_matches = re.findall(protected_match.regex, base_decoded[0])
        proposed_matches = re.findall(protected_match.regex, proposed_decoded[0])
        report.add(
            "scope.protected_match",
            "passed" if base_matches and base_matches == proposed_matches else "failed",
            f"{len(base_matches)} protected match(es) unchanged" if base_matches and base_matches == proposed_matches else f"protected text changed or base regex has no matches: {protected_match.reason}",
            protected_match.path,
        )
    if not manifest.protected_matches:
        report.add("scope.protected_match", "skipped", "no protected text matches declared")

    for change in changes:
        if change.status == "D":
            continue
        old_path = change.old_path or change.path
        base_data = git_blob(repo, manifest.base_sha, old_path)
        proposed = read_candidate(repo, mode, change.path, candidate_head)
        decoded_new = decode_text(proposed)
        decoded_base = decode_text(base_data)
        if decoded_new is None or (base_data is not None and decoded_base is None):
            report.add(
                "scope.binary_change",
                "passed" if any_match(change.path, manifest.allowed_binary) else "failed",
                "binary change is explicitly declared" if any_match(change.path, manifest.allowed_binary) else "binary change lacks an allowed_binary declaration",
                change.path,
            )
            continue
        report.add("scope.binary_change", "passed", "change is UTF-8 text", change.path)
        assert proposed is not None
        new_style = newline_style(proposed)
        if base_data is None:
            report.add(
                "text.new_line_endings",
                "passed" if style_satisfies(new_style, manifest.new_line_endings) else "failed",
                f"new file style={new_style} required={manifest.new_line_endings}",
                change.path,
            )
        else:
            assert decoded_base is not None
            base_style = newline_style(base_data)
            line_ok = new_style == base_style if manifest.existing_line_endings == "preserve" else style_satisfies(new_style, manifest.existing_line_endings)
            report.add(
                "text.line_endings",
                "passed" if line_ok else "failed",
                f"line endings preserved as {new_style}" if line_ok else f"base={base_style} proposed={new_style} policy={manifest.existing_line_endings}",
                change.path,
            )
            base_bom = decoded_base[1]
            new_bom = decoded_new[1]
            bom_ok = manifest.existing_bom == "any" or (manifest.existing_bom == "preserve" and base_bom == new_bom) or (manifest.existing_bom == "forbid" and not new_bom)
            report.add("text.bom", "passed" if bom_ok else "failed", f"base_bom={base_bom} proposed_bom={new_bom} policy={manifest.existing_bom}", change.path)
            if manifest.reject_whitespace_only:
                whitespace_only = re.sub(r"\s+", "", decoded_base[0]) == re.sub(r"\s+", "", decoded_new[0]) and base_data != proposed
                report.add("text.whitespace_only", "failed" if whitespace_only else "passed", "change is whitespace-only" if whitespace_only else "change includes non-whitespace content", change.path)
        if base_data is None:
            trailing = [
                number
                for number, line in enumerate(decoded_new[0].splitlines(), start=1)
                if line.endswith((" ", "\t"))
            ]
            report.add(
                "text.trailing_whitespace",
                "failed" if trailing else "passed",
                (
                    f"trailing whitespace at lines {trailing[:10]}"
                    if trailing
                    else "new file contains no trailing whitespace"
                ),
                change.path,
            )
        else:
            report.add(
                "text.trailing_whitespace",
                "skipped",
                "existing-file trailing whitespace is checked only on added lines by git diff --check",
                change.path,
            )

    untracked_additions = [change for change in changes if change.untracked]
    if mode == "worktree" and untracked_additions:
        for change in untracked_additions:
            absolute = (repo / Path(change.path)).resolve()
            untracked_check = run_git(
                repo,
                [
                    "diff",
                    "--no-index",
                    "--check",
                    "--",
                    "/dev/null",
                    str(absolute),
                ],
                check=False,
                text=True,
            )
            diagnostic = "\n".join(
                value.strip()
                for value in (untracked_check.stdout, untracked_check.stderr)
                if value.strip()
            )
            clean = untracked_check.returncode in {0, 1} and not diagnostic
            report.add(
                "diff.untracked_check",
                "passed" if clean else "failed",
                (
                    "untracked file passes git diff --no-index --check"
                    if clean
                    else diagnostic
                    or f"git diff --no-index --check exited {untracked_check.returncode}"
                ),
                change.path,
            )
    else:
        report.add(
            "diff.untracked_check",
            "skipped",
            "no untracked additions require a separate no-index whitespace check",
        )

    diff_check = run_git(
        repo,
        diff_args(mode, manifest.base_sha, candidate_head, "--check"),
        check=False,
        text=True,
    )
    report.add("diff.check", "passed" if diff_check.returncode == 0 else "failed", diff_check.stdout.strip() or diff_check.stderr.strip() or "git diff --check passed")

    replacement_counts = repeated_replacements(diff_text(repo, manifest, mode, candidate_head))
    threshold = manifest.mechanical_substitution_count
    repeated = sorted(((old, new, count) for (old, new), count in replacement_counts.items() if threshold and count >= threshold), key=lambda item: (-item[2], item[0], item[1]))
    if threshold == 0:
        report.add("churn.mechanical_substitution", "skipped", "mechanical substitution threshold is disabled")
    elif repeated:
        old, new, count = repeated[0]
        report.add("churn.mechanical_substitution", "warned", f"repeated token substitution {old!r} -> {new!r} occurs {count} times")
    else:
        report.add("churn.mechanical_substitution", "passed", f"no repeated token substitution reached threshold {threshold}")

    existing_count = len(existing_paths_changed)
    report.add("churn.existing_files", "warned" if existing_count > manifest.existing_files_changed else "passed", f"existing files changed={existing_count} threshold={manifest.existing_files_changed}")

    numstat = run_git(
        repo,
        diff_args(mode, manifest.base_sha, candidate_head, "--numstat", "-z"),
    ).stdout
    existing_lines = 0
    for added, deleted, paths in parse_numstat(numstat):
        if added is None or deleted is None:
            continue
        if any(path in existing_paths_changed for path in paths):
            existing_lines += added + deleted
    report.add("churn.existing_lines", "warned" if existing_lines > manifest.existing_lines_changed else "passed", f"existing-file lines changed={existing_lines} threshold={manifest.existing_lines_changed}")
    return identity


def render_text(payload: dict[str, Any]) -> str:
    lines = [
        f"command={payload['command']}",
        f"manifest_sha256={payload['manifest_sha256']}",
        f"source_identity={payload['source_identity']}",
    ]
    for status in STATUSES:
        lines.append(f"\n{status.upper()}")
        matching = [check for check in payload["checks"] if check["status"] == status]
        if not matching:
            lines.append("- none")
            continue
        for check in matching:
            path = f" [{check['path']}]" if check.get("path") else ""
            waived = " (waived)" if check.get("waived") else ""
            lines.append(f"- {check['check_id']}{path}{waived}: {check['detail']}")
    summary = payload["summary"]
    lines.append("\nSUMMARY " + " ".join(f"{status}={summary[status]}" for status in STATUSES))
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("preflight", "verify"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("--repo", type=Path, required=True)
        subparser.add_argument("--manifest", type=Path, required=True)
        subparser.add_argument("--approved-manifest-sha256")
        subparser.add_argument("--strict", action="store_true")
        subparser.add_argument("--format", choices=("text", "json"), default="text")
        if command == "verify":
            subparser.add_argument("--mode", choices=("worktree", "index", "range"), required=True)
            subparser.add_argument("--head", default="HEAD")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = Report()
    manifest_sha: str | None = None
    source_identity: str | None = None
    try:
        repo = args.repo.resolve(strict=True)
        manifest_path = args.manifest.resolve(strict=True)
        manifest, manifest_sha = load_manifest(manifest_path)
        report.manifest = manifest
        emit_common_checks(report, repo, manifest, manifest_sha, args.approved_manifest_sha256)
        source_identity = validate_preflight(report, repo, manifest) if args.command == "preflight" else verify_scope(report, repo, manifest, args.mode, args.head)
    except (InputError, OSError) as exception:
        report.add("manifest.or_repository_input", "failed", str(exception))
        payload = report.as_dict(command=args.command, manifest_sha256=manifest_sha, source_identity=source_identity, strict=args.strict)
        print(json.dumps(payload, indent=2, sort_keys=True) if args.format == "json" else render_text(payload), end="")
        return 2

    payload = report.as_dict(command=args.command, manifest_sha256=manifest_sha, source_identity=source_identity, strict=args.strict)
    print(json.dumps(payload, indent=2, sort_keys=True) if args.format == "json" else render_text(payload), end="")
    return 1 if payload["summary"]["strict_blocked"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
