# Test Report — 2026-12-18

## Scope

Local test evidence previously captured in this conversation for the OpenCode Actions Runner repository.

**Tested code commit:** `06e66f9d41b6d2d287e26d7af9a92fe465c80840`  
**Branch:** `dev`  
**Environment:** Windows / PowerShell 7 (as reported by the executed terminal session).

## Recorded executions

| Command | Result |
|---|---|
| `python -m unittest discover -s tests -p "test_dispatcher.py" -v` | 25 tests passed; 0 failures; exit code 0; no `ResourceWarning` observed. |
| `python -m unittest discover -s tests -v` | 45 tests run; 0 failures; 1 skipped; exit code 0. |
| `python -m unittest discover -s tests -p "test_runner.py" -k symlink -v` | 1 Symlink test passed; 0 failures; 0 skipped; exit code 0. |

The full-suite skip was caused by the normal user's Windows permission restriction for creating a Symlink. The Symlink test was then run separately with the required permission and passed.

## Static contract review

The current `dev` versions of `protocol/task-schema.json`, `runner/execute.py`, `dispatcher/client.py`, `dispatcher/cli.py`, `.github/workflows/task-runner.yml`, and the related tests were fetched directly from GitHub and reviewed together.

One real validation gap was found: Python treats `bool` as a subclass of `int`, so the Dispatcher could accept `true` as a workflow run ID in completion polling and artifact retrieval. It has been corrected:
- `dispatcher/client.py`: reject boolean, non-integer, and non-positive run IDs before API requests. Commit: `a9397338f5d9adf312f796db2db54ff131cc945b`.
- `tests/test_dispatcher.py`: add regression tests for both completion polling and artifact retrieval. Commit: `e0a7f78c25f6f5111f0517fabda7482b8b8492f2`.

## Important verification limitation

The three recorded test runs above were executed on commit `06e66f9d41b6d2d287e26d7af9a92fe465c80840`, before the two latest regression tests and their code fix. The new tests have been committed but have **not** yet been executed in the user's Windows environment. Therefore, this report does not claim that the latest `dev` HEAD has passed the full test suite.

This file is a durable summary of the actual results reported from the terminal session, not a verbatim raw test log. GitHub Actions execution and a real result Artifact are outside the evidence recorded here.
