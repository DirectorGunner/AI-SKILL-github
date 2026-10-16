# GitHub Actions: Reusable Workflows

Open when declaring, calling or nesting reusable workflows and passing inputs, secrets or outputs.

## Defining and calling

A reusable workflow declares `on: workflow_call` and its accepted inputs, secrets and outputs.
Call it from a job's `uses`, not from a step. The referenced workflow must exist and declare the
inputs used by its caller. This caller fragment needs a workflow trigger above `jobs:`:

```yaml
jobs:
  call:
    uses: octo-org/repo/.github/workflows/build.yml@main
    with:
      config-path: .github/labeler.yml
    secrets: inherit
```

The example repository and file are placeholders. A same-repository call may instead use
`./.github/workflows/build.yml`, without an `@ref`. For a remote workflow, a full reviewed commit
SHA is immutable; branches and tags can move.

## Secrets, outputs and nesting

`secrets: inherit` is supported for calls within the same organization or enterprise. Otherwise,
pass the permitted secrets by name. Inherited secrets go to the directly called workflow; further
nested calls must forward them explicitly. Only pass secrets to workflows you trust.

Read declared workflow outputs through `needs.<job>.outputs.<name>` in dependent jobs. Outputs must
be mapped from the called workflow's jobs through its `on.workflow_call.outputs` declaration.

There are at most ten levels: the top-level caller plus nine reusable-workflow levels. Loops are
not allowed, every workflow must be accessible to the caller, and permissions can stay the same or
decrease through the call chain, never increase.

## Related

[Workflow syntax](actions-workflow-syntax.md) · [Runners and tokens](actions-runners-and-token.md) ·
[Feature index](actions-runners-and-features.md)
