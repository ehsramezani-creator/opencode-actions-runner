# OpenCode Actions Runner

A separate, GitHub-hosted execution service that OpenCode can call when a supported task is better suited to an isolated cloud runner.

## Initial scope

This first version intentionally supports only two fixed, non-configurable profiles:

- `python-unittest` — runs `python -m unittest discover -v`.
- `python-pytest` — installs pytest and runs `python -m pytest -q`.

It does **not** accept shell commands, scripts, or arbitrary executable strings from the dispatch payload. It checks out a public source repository and runs the selected test profile on GitHub-hosted Ubuntu.

## Dispatch contract

Send a `repository_dispatch` event to this repository with event type `task.requested` and a `client_payload` such as:

```json
{
  "event_type": "task.requested",
  "client_payload": {
    "task_id": "prime-tests-001",
    "source_repository": "OWNER/PUBLIC-REPOSITORY",
    "source_ref": "main",
    "profile": "python-unittest",
    "working_directory": "."
  }
}
```

The payload must follow `protocol/task-schema.json`. The workflow runs from the default branch. The caller needs a GitHub token authorized to dispatch an event to this repository (typically a fine-grained token with repository Actions write permission).

## Result retrieval

The workflow creates an artifact named `task-result-<run_id>` containing `runner-result.json`. The caller should:

1. Record the dispatch response/run correlation information.
2. Find the workflow run triggered by the dispatch.
3. Poll until the run completes.
4. Download the result artifact and read `runner-result.json`.

The artifact is retained for seven days. The result includes the task ID, status, exit code, duration, and captured output (bounded to the last 30,000 characters).

## Security boundaries

- The workflow grants only `contents: read` to its `GITHUB_TOKEN`.
- Checkout actions are pinned to commit SHAs and do not persist Git credentials.
- No repository secrets are passed to the task process.
- Source checkout is intended for public repositories only.
- Only allowlisted profiles are accepted; the payload cannot provide a command.
- Each job has a 15-minute limit; the test process has a 10-minute limit.
- The runner is ephemeral. It must not be treated as a trusted environment for secrets or private source code.

Tests execute code from the selected source repository. Therefore, dispatch only repositories and refs whose code is trusted for execution. A public runner repository is not itself an authorization boundary.

## Current limitations

- No OpenCode-side client or automatic fallback integration exists yet.
- Only Python unittest and pytest profiles are implemented.
- Private source repositories, arbitrary build commands, file uploads, and returning modified source files are not supported.
- The caller must correlate the dispatch with its workflow run and download the artifact.

These are deliberate first-version limits, not claims that every local execution failure can be transferred to GitHub Actions.
