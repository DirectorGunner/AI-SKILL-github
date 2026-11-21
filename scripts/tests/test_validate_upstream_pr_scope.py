from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "validate-upstream-pr-scope.py"


class UpstreamScopeValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        if shutil.which("git") is None:
            self.skipTest("git is unavailable")
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "--initial-branch=main")
        self.git("config", "user.name", "Fixture Owner")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("remote", "add", "origin", "https://github.com/example/upstream.git")
        self.write("core/Factory.cs", "public static Chunk New(uint version) => Build(version);\n")
        self.write("src/Model.cs", "public class Model { }\n")
        self.write("src/Factory.cs", self.factory_text("Chunk.New"))
        self.write(
            "src/Legacy.cs",
            "public class Legacy {    \n    public int Existing => 0;\n}\n",
        )
        self.write("src/DeleteMe.cs", "public class DeleteMe { }\n")
        self.write(
            "src/RenameMe.cs",
            (
                "public class RenameMe\n"
                "{\n"
                "    public int One => 1;\n"
                "    public int Two => 2;\n"
                "    public int Three => 3;\n"
                "}\n"
            ),
        )
        self.write("src/ümlaut.cs", "public class Umlaut { }\n")
        self.git("add", ".")
        self.git("commit", "-m", "baseline")
        self.base = self.git("rev-parse", "HEAD").stdout.strip()
        self.git("branch", "baseline", self.base)
        self.manifest_path = self.root / "scope.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args],
            cwd=self.repo,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )

    def write(self, relative: str, text: str, *, bom: bool = False) -> None:
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        data = text.encode("utf-8")
        if bom:
            data = b"\xef\xbb\xbf" + data
        path.write_bytes(data)

    @staticmethod
    def factory_text(call: str) -> str:
        return "".join(f"case {index}: return {call}<Parser{index}>(version);\n" for index in range(6))

    def manifest(self, **overrides: object) -> dict[str, object]:
        manifest: dict[str, object] = {
            "schema_version": 1,
            "repository": {
                "upstream": "example/upstream",
                "remote": "origin",
                "base_ref": "baseline",
                "base_sha": self.base,
            },
            "intent": "Add a diagnostic without replacing the existing factory.",
            "exclusions": ["No renderer changes."],
            "invariants": ["Normal behavior remains unchanged."],
            "required_checks": ["Focused tests pass."],
            "owner_reserved_actions": ["The owner controls push and PR creation."],
            "paths": {
                "allowed_modified": ["src/Model.cs"],
                "allowed_added": ["diagnostics/**"],
                "allowed_deleted": [],
                "allowed_renamed": [],
                "allowed_binary": [],
                "protected": [
                    {
                        "path": "core/Factory.cs",
                        "reason": "The established public factory remains upstream-owned.",
                    }
                ],
                "protected_matches": [
                    {
                        "path": "core/Factory.cs",
                        "regex": "(?m)^public static Chunk New\\(uint version\\).*$",
                        "reason": "Preserve the public factory signature and body.",
                    }
                ],
            },
            "text_policy": {
                "existing_line_endings": "preserve",
                "existing_bom": "preserve",
                "new_line_endings": "lf",
                "reject_whitespace_only": True,
            },
            "review_thresholds": {
                "mechanical_substitution_count": 5,
                "existing_files_changed": 8,
                "existing_lines_changed": 500,
            },
            "waivers": [],
        }
        for key, value in overrides.items():
            manifest[key] = value
        return manifest

    def write_manifest(self, manifest: dict[str, object]) -> str:
        raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
        self.manifest_path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def run_validator(
        self,
        command: str,
        manifest: dict[str, object],
        *,
        mode: str | None = None,
        head: str = "HEAD",
        approve: bool = True,
        strict: bool = True,
    ) -> tuple[subprocess.CompletedProcess[str], dict[str, object]]:
        digest = self.write_manifest(manifest)
        arguments = [
            sys.executable,
            str(SCRIPT),
            command,
            "--repo",
            str(self.repo),
            "--manifest",
            str(self.manifest_path),
            "--format",
            "json",
        ]
        if approve:
            arguments.extend(("--approved-manifest-sha256", digest))
        if strict:
            arguments.append("--strict")
        if mode is not None:
            arguments.extend(("--mode", mode, "--head", head))
        result = subprocess.run(arguments, capture_output=True, text=True, encoding="utf-8")
        return result, json.loads(result.stdout)

    @staticmethod
    def statuses(payload: dict[str, object], check_id: str) -> list[str]:
        return [
            check["status"]
            for check in payload["checks"]
            if check["check_id"] == check_id
        ]

    def make_positive_changes(self) -> None:
        self.write("src/Model.cs", "public class Model { public int Count => 1; }\n")
        self.write("diagnostics/Scan.cs", "public class Scan { }\n")

    def test_preflight_passes_on_clean_declared_baseline(self) -> None:
        result, payload = self.run_validator("preflight", self.manifest())
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(0, payload["summary"]["failed"])
        self.assertIn("not_run", self.statuses(payload, "scope.proposed_diff"))

    def test_valid_minimal_worktree_passes(self) -> None:
        self.make_positive_changes()
        result, payload = self.run_validator("verify", self.manifest(), mode="worktree")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(0, payload["summary"]["failed"])
        self.assertEqual(0, payload["summary"]["warned"])

    def test_index_and_range_modes_pass(self) -> None:
        self.make_positive_changes()
        self.git("add", "src/Model.cs", "diagnostics/Scan.cs")
        index_result, index_payload = self.run_validator("verify", self.manifest(), mode="index")
        self.assertEqual(0, index_result.returncode, index_result.stdout + index_result.stderr)
        self.assertEqual(0, index_payload["summary"]["failed"])

        self.git("commit", "-m", "feature")
        range_result, range_payload = self.run_validator("verify", self.manifest(), mode="range")
        self.assertEqual(0, range_result.returncode, range_result.stdout + range_result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD").stdout.strip(), range_payload["source_identity"])

    def test_protected_path_change_fails(self) -> None:
        self.write("core/Factory.cs", "public static Chunk New(uint version) => Other(version);\n")
        result, payload = self.run_validator("verify", self.manifest(), mode="worktree")
        self.assertEqual(1, result.returncode)
        self.assertIn("failed", self.statuses(payload, "scope.protected_path"))
        self.assertIn("failed", self.statuses(payload, "scope.protected_bytes"))

    def test_unexpected_path_fails(self) -> None:
        self.make_positive_changes()
        self.write("src/Extra.cs", "public class Extra { }\n")
        result, payload = self.run_validator("verify", self.manifest(), mode="worktree")
        self.assertEqual(1, result.returncode)
        self.assertIn("failed", self.statuses(payload, "scope.changed_path"))

    def test_crlf_and_bom_mutation_fail(self) -> None:
        self.write(
            "src/Model.cs",
            "public class Model {\r\n    public int Count => 1;\r\n}\r\n",
            bom=True,
        )
        manifest = self.manifest()
        manifest["paths"]["allowed_added"] = []
        result, payload = self.run_validator("verify", manifest, mode="worktree")
        self.assertEqual(1, result.returncode)
        self.assertIn("failed", self.statuses(payload, "text.line_endings"))
        self.assertIn("failed", self.statuses(payload, "text.bom"))

    def test_repeated_wrapper_substitution_blocks_strict_mode(self) -> None:
        self.write("src/Factory.cs", self.factory_text("CreateImplemented"))
        manifest = self.manifest()
        manifest["paths"]["allowed_modified"] = ["src/Factory.cs"]
        manifest["paths"]["allowed_added"] = []
        result, payload = self.run_validator("verify", manifest, mode="worktree")
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("warned", self.statuses(payload, "churn.mechanical_substitution"))
        self.assertTrue(payload["summary"]["strict_blocked"])

    def test_unapproved_deletion_and_rename_fail(self) -> None:
        (self.repo / "src/DeleteMe.cs").unlink()
        delete_manifest = self.manifest()
        delete_manifest["paths"]["allowed_modified"] = []
        delete_manifest["paths"]["allowed_added"] = []
        delete_result, delete_payload = self.run_validator(
            "verify", delete_manifest, mode="worktree"
        )
        self.assertEqual(1, delete_result.returncode)
        self.assertIn("failed", self.statuses(delete_payload, "scope.changed_path"))

        self.git("restore", "src/DeleteMe.cs")
        self.git("mv", "src/RenameMe.cs", "src/Renamed.cs")
        rename_result, rename_payload = self.run_validator(
            "verify", delete_manifest, mode="worktree"
        )
        self.assertEqual(1, rename_result.returncode)
        self.assertIn("failed", self.statuses(rename_payload, "scope.rename"))

    def test_approved_rename_passes_and_text_drift_is_checked(self) -> None:
        self.git("mv", "src/RenameMe.cs", "src/Renamed.cs")
        manifest = self.manifest()
        manifest["paths"]["allowed_modified"] = []
        manifest["paths"]["allowed_added"] = []
        manifest["paths"]["allowed_renamed"] = [
            {"from": "src/RenameMe.cs", "to": "src/Renamed.cs"}
        ]

        accepted, accepted_payload = self.run_validator(
            "verify", manifest, mode="worktree"
        )
        self.assertEqual(0, accepted.returncode, accepted.stdout + accepted.stderr)
        self.assertIn("passed", self.statuses(accepted_payload, "scope.rename"))
        self.assertIn("passed", self.statuses(accepted_payload, "text.line_endings"))
        self.assertIn("passed", self.statuses(accepted_payload, "text.bom"))

        original = (self.repo / "src/Renamed.cs").read_text(encoding="utf-8")
        self.write("src/Renamed.cs", original.replace("\n", "\r\n"), bom=True)
        rejected, rejected_payload = self.run_validator(
            "verify", manifest, mode="worktree"
        )
        self.assertEqual(1, rejected.returncode, rejected.stdout + rejected.stderr)
        self.assertIn("failed", self.statuses(rejected_payload, "text.line_endings"))
        self.assertIn("failed", self.statuses(rejected_payload, "text.bom"))

    def test_required_declaration_arrays_cannot_be_empty(self) -> None:
        for key in ("invariants", "required_checks", "owner_reserved_actions"):
            with self.subTest(key=key):
                manifest = self.manifest()
                manifest[key] = []
                result, payload = self.run_validator("preflight", manifest)
                self.assertEqual(2, result.returncode)
                self.assertIn(
                    "failed", self.statuses(payload, "manifest.or_repository_input")
                )

        exclusions = self.manifest()
        exclusions["exclusions"] = []
        accepted, accepted_payload = self.run_validator("preflight", exclusions)
        self.assertEqual(0, accepted.returncode, accepted.stdout + accepted.stderr)
        self.assertEqual(0, accepted_payload["summary"]["failed"])

    def test_only_review_warnings_can_be_waived(self) -> None:
        self.write("src/Model.cs", "public class Model { public int Count => 1; }\n")
        manifest = self.manifest()
        manifest["waivers"] = [
            {
                "check_id": "scope.declared_path_missing",
                "path": "diagnostics/**",
                "reason": "The optional diagnostic file was not needed after review.",
                "approved_by": "Repository owner",
                "date": "2026-11-16",
            }
        ]
        accepted, accepted_payload = self.run_validator(
            "verify", manifest, mode="worktree"
        )
        self.assertEqual(0, accepted.returncode, accepted.stdout + accepted.stderr)
        waived = [
            check
            for check in accepted_payload["checks"]
            if check["check_id"] == "scope.declared_path_missing"
        ]
        self.assertTrue(waived)
        self.assertTrue(all(check["waived"] for check in waived))

        forbidden = self.manifest()
        forbidden["waivers"] = [
            {
                "check_id": "scope.protected_path",
                "path": "core/Factory.cs",
                "reason": "Attempt to waive a hard protection gate.",
                "approved_by": "Repository owner",
                "date": "2026-11-16",
            }
        ]
        rejected, rejected_payload = self.run_validator("preflight", forbidden)
        self.assertEqual(2, rejected.returncode)
        self.assertIn(
            "failed", self.statuses(rejected_payload, "manifest.or_repository_input")
        )

    def test_numstat_handles_non_ascii_existing_path(self) -> None:
        self.write("src/ümlaut.cs", "public class Umlaut { public int Count => 1; }\n")
        manifest = self.manifest()
        manifest["paths"]["allowed_modified"] = ["src/ümlaut.cs"]
        manifest["paths"]["allowed_added"] = []
        manifest["review_thresholds"]["existing_lines_changed"] = 0
        result, payload = self.run_validator(
            "verify", manifest, mode="worktree", strict=False
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        findings = [
            check
            for check in payload["checks"]
            if check["check_id"] == "churn.existing_lines"
        ]
        self.assertEqual("warned", findings[0]["status"])
        self.assertIn("existing-file lines changed=2", findings[0]["detail"])

    def test_untracked_no_index_check_catches_space_before_tab(self) -> None:
        self.write("diagnostics/Scan.cs", " \tpublic class Scan { }\n")
        manifest = self.manifest()
        manifest["paths"]["allowed_modified"] = []
        result, payload = self.run_validator(
            "verify", manifest, mode="worktree"
        )
        self.assertEqual(1, result.returncode)
        self.assertIn("failed", self.statuses(payload, "diff.untracked_check"))

    def test_stale_base_ref_fails(self) -> None:
        self.git("commit", "--allow-empty", "-m", "later")
        manifest = self.manifest()
        manifest["repository"]["base_ref"] = "HEAD"
        result, payload = self.run_validator("preflight", manifest)
        self.assertEqual(1, result.returncode)
        self.assertIn("failed", self.statuses(payload, "base.identity"))

    def test_duplicate_json_property_is_rejected(self) -> None:
        self.manifest_path.write_text(
            '{"schema_version":1,"schema_version":1}\n', encoding="utf-8", newline="\n"
        )
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "preflight",
                "--repo",
                str(self.repo),
                "--manifest",
                str(self.manifest_path),
                "--format",
                "json",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(2, result.returncode)
        self.assertIn("failed", self.statuses(payload, "manifest.or_repository_input"))

    def test_wrong_approved_manifest_hash_fails(self) -> None:
        self.write_manifest(self.manifest())
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "preflight",
                "--repo",
                str(self.repo),
                "--manifest",
                str(self.manifest_path),
                "--approved-manifest-sha256",
                "0" * 64,
                "--strict",
                "--format",
                "json",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(1, result.returncode)
        self.assertIn("failed", self.statuses(payload, "manifest.approved_hash"))

    def test_existing_trailing_whitespace_is_scoped_to_changed_lines(self) -> None:
        self.write(
            "src/Legacy.cs",
            (
                "public class Legacy {    \n"
                "    public int Existing => 0;\n"
                "    public int Added => 1;\n"
                "}\n"
            ),
        )
        manifest = self.manifest()
        manifest["paths"]["allowed_modified"] = ["src/Legacy.cs"]
        manifest["paths"]["allowed_added"] = []

        accepted, accepted_payload = self.run_validator(
            "verify", manifest, mode="worktree"
        )
        self.assertEqual(0, accepted.returncode, accepted.stdout + accepted.stderr)
        self.assertIn("passed", self.statuses(accepted_payload, "diff.check"))
        self.assertIn("skipped", self.statuses(accepted_payload, "text.trailing_whitespace"))

        self.write(
            "src/Legacy.cs",
            (
                "public class Legacy {    \n"
                "    public int Existing => 0;\n"
                "    public int Added => 1;    \n"
                "}\n"
            ),
        )
        rejected, rejected_payload = self.run_validator(
            "verify", manifest, mode="worktree"
        )
        self.assertEqual(1, rejected.returncode)
        self.assertIn("failed", self.statuses(rejected_payload, "diff.check"))


if __name__ == "__main__":
    unittest.main()
