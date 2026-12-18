"""Command-line entry point for OpenCode tool/command integration."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .client import GitHubActionsClient, RunnerError, generate_task_id, validate_task


def main() -> int:
    parser = argparse.ArgumentParser(description="Dispatch a supported Python test task to GitHub Actions.")
    parser.add_argument("--repository", required=True, help="Runner repository, owner/name")
    parser.add_argument("--task-file", help="UTF-8 JSON Task payload")
    parser.add_argument("--cancel-run-id", type=int, help="Request cancellation of an existing workflow run; does not dispatch a task")
    parser.add_argument("--state-file", default=".opencode-actions-state.json")
    parser.add_argument("--run-timeout", type=float, default=180)
    parser.add_argument("--completion-timeout", type=float, default=1000)
    args = parser.parse_args()
    try:
        client = GitHubActionsClient(args.repository, state_file=args.state_file)
        if args.cancel_run_id is not None:
            client.cancel_run(args.cancel_run_id)
            print(json.dumps({"workflow_run_id": args.cancel_run_id, "status": "cancel_requested"}, indent=2))
            return 0
        if not args.task_file:
            parser.error("--task-file is required unless --cancel-run-id is used")
        task = json.loads(Path(args.task_file).read_text(encoding="utf-8"))
        if not isinstance(task, dict):
            raise RunnerError("Task file must contain a JSON object")
        task.setdefault("task_id", generate_task_id())
        validate_task(task)
        state = client.dispatch(task)
        run = client.wait_for_run(state, timeout=args.run_timeout)
        completed = client.wait_for_completion(
            run, timeout=args.completion_timeout, state=state
        )
        result = client.retrieve_result(completed, task["task_id"])
        client.record_result(state, result)
        print(json.dumps({"task": state, "workflow_run": completed, "result": result}, indent=2))
        return 0 if result["status"] == "succeeded" else 1
    except (OSError, json.JSONDecodeError, RunnerError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
