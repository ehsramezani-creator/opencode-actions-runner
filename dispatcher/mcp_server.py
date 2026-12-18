"""Minimal, bounded MCP stdio bridge for the OpenCode Actions Dispatcher.

Exposes only explicit Python test dispatch and result polling. It intentionally
has no arbitrary command, repository-write, or workflow-cancellation tool.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any

from .client import GitHubActionsClient, RunnerError, generate_task_id, validate_task


SERVER_NAME = "opencode-actions-dispatcher"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSION = "2024-11-05"
MAX_MESSAGE_BYTES = 1_000_000


def _client() -> GitHubActionsClient:
    repository = os.environ.get(
        "OPENCODE_ACTIONS_RUNNER_REPOSITORY",
        "ehsramezani-creator/opencode-actions-runner",
    )
    state_file = os.environ.get(
        "OPENCODE_ACTIONS_STATE_FILE", ".opencode-actions-state.json"
    )
    return GitHubActionsClient(repository, state_file=state_file, poll_interval=0.25)


TOOLS = [
    {
        "name": "dispatch_python_task",
        "description": (
            "Explicitly dispatch one supported Python test task to the configured "
            "GitHub Actions Runner repository. Returns a task_id immediately; "
            "poll get_python_task_result until a validated result is available. "
            "The source repository must be in ALLOWED_SOURCE_REPOSITORIES."
        ),
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["source_repository", "source_ref", "profile"],
            "properties": {
                "task_id": {"type": "string", "minLength": 1, "maxLength": 100},
                "source_repository": {
                    "type": "string",
                    "description": "GitHub source repository in owner/name form.",
                },
                "source_ref": {
                    "type": "string",
                    "description": "Branch, tag, or commit ref in the source repository.",
                },
                "profile": {
                    "type": "string",
                    "enum": ["python-unittest", "python-pytest"],
                },
                "working_directory": {
                    "type": "string",
                    "description": "Optional POSIX relative path inside the source checkout.",
                },
            },
        },
    },
    {
        "name": "get_python_task_result",
        "description": (
            "Check a previously dispatched task. Returns waiting/running status "
            "until its GitHub Actions run completes, then retrieves and validates "
            "the matching Result Artifact. Call repeatedly with the returned task_id."
        ),
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["task_id"],
            "properties": {
                "task_id": {"type": "string", "minLength": 1, "maxLength": 100}
            },
        },
    },
]


def _text_result(value: dict[str, Any], is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False)}],
        "isError": is_error,
    }


def _dispatch(arguments: dict[str, Any]) -> dict[str, Any]:
    task = dict(arguments)
    task.setdefault("task_id", generate_task_id())
    validate_task(task)
    client = _client()
    state = client.dispatch(task)
    return {
        "task_id": state["task_id"],
        "status": state["status"],
        "runner_repository": state["runner_repository"],
        "source_repository": state["source_repository"],
        "source_ref": state["source_ref"],
        "profile": state["profile"],
        "next_step": "Call get_python_task_result with this task_id until result is available.",
    }


def _get_result(arguments: dict[str, Any]) -> dict[str, Any]:
    task_id = arguments.get("task_id")
    if not isinstance(task_id, str) or not task_id or len(task_id) > 100:
        raise RunnerError("Invalid task_id")

    client = _client()
    states = client._load_states()
    state = states.get(task_id)
    if not isinstance(state, dict):
        raise RunnerError("Unknown task_id in the configured local state file")

    if state.get("status") == "dispatch_unknown":
        raise RunnerError(
            "Dispatch outcome is uncertain. Check GitHub Actions manually; do not resend this task_id."
        )

    if not state.get("workflow_run_id"):
        try:
            client.wait_for_run(state, timeout=1.0)
        except RunnerError as exc:
            if "Timed out waiting for workflow run" not in str(exc):
                raise
            return {
                "task_id": task_id,
                "status": "waiting_for_workflow_run",
                "message": "No matching workflow run is visible yet; poll again.",
            }

    run_id = state.get("workflow_run_id")
    if isinstance(run_id, bool) or not isinstance(run_id, int) or run_id <= 0:
        raise RunnerError("Stored workflow_run_id is invalid")

    raw, _ = client._request("GET", client._repo_path(f"/actions/runs/{run_id}"))
    try:
        run = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RunnerError("GitHub returned invalid workflow run JSON") from exc

    if run.get("status") != "completed":
        return {
            "task_id": task_id,
            "workflow_run_id": run_id,
            "workflow_run_url": run.get("html_url") or state.get("workflow_run_url"),
            "status": run.get("status", "unknown"),
            "message": "Workflow is not complete; poll again.",
        }

    # Reuse the Dispatcher's completion path so the local ledger records the
    # final workflow conclusion and completed_at (including the Jobs fallback).
    run = client.wait_for_completion(run, timeout=2.0, state=state)
    result = client.retrieve_result(run, task_id)
    client.record_result(state, result)
    return {
        "task_id": task_id,
        "workflow_run_id": run_id,
        "workflow_run_url": run.get("html_url") or state.get("workflow_run_url"),
        "workflow_conclusion": run.get("conclusion"),
        "result": result,
    }


def _handle(request: dict[str, Any]) -> dict[str, Any] | None:
    method = request.get("method")
    request_id = request.get("id")

    if method == "notifications/initialized" or method == "notifications/cancelled":
        return None

    if method == "initialize":
        params = request.get("params") or {}
        requested = params.get("protocolVersion", PROTOCOL_VERSION)
        version = requested if requested == PROTOCOL_VERSION else PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": (
                    "Use dispatch_python_task only after an explicit delegation decision. "
                    "Poll get_python_task_result with its task_id. Only the two fixed "
                    "Python test profiles are supported. No cancellation or arbitrary shell access."
                ),
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": request_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        params = request.get("params") or {}
        name = params.get("name")
        arguments = params.get("arguments") or {}
        try:
            if not isinstance(arguments, dict):
                raise RunnerError("Tool arguments must be an object")
            if name == "dispatch_python_task":
                result = _dispatch(arguments)
            elif name == "get_python_task_result":
                result = _get_result(arguments)
            else:
                raise RunnerError(f"Unknown tool: {name}")
            return {"jsonrpc": "2.0", "id": request_id, "result": _text_result(result)}
        except (RunnerError, OSError, ValueError, TypeError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": _text_result({"error": str(exc)}, is_error=True),
            }

    if request_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None


def main() -> int:
    """Serve newline-delimited JSON-RPC over stdin/stdout (MCP stdio)."""
    while True:
        line = sys.stdin.buffer.readline(MAX_MESSAGE_BYTES + 1)
        if not line:
            return 0
        if len(line) > MAX_MESSAGE_BYTES:
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Message exceeds size limit"},
            }
        else:
            try:
                request = json.loads(line)
                if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                    raise ValueError("Invalid JSON-RPC request")
                response = _handle(request)
            except (json.JSONDecodeError, ValueError) as exc:
                response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    raise SystemExit(main())
