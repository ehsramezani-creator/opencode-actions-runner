#!/usr/bin/env python3
"""Execute a small allowlisted set of project checks on a GitHub-hosted runner."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

PROFILES = {
    "python-unittest": [sys.executable, "-m", "unittest", "discover", "-v"],
    "python-pytest": [sys.executable, "-m", "pytest", "-q"],
}
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
REF_RE = re.compile(r"^[A-Za-z0-9_./-]{1,200}$")
TASK_ID_RE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")


class TaskError(ValueError):
    pass


def load_task() -> dict[str, Any]:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        raise TaskError("GITHUB_EVENT_PATH is not available")
    try:
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        task = event["client_payload"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise TaskError(f"Invalid repository_dispatch payload: {exc}") from exc
    if not isinstance(task, dict):
        raise TaskError("client_payload must be an object")

    task_id = task.get("task_id")
    repository = task.get("source_repository")
    ref = task.get("source_ref")
    profile = task.get("profile")
    working_directory = task.get("working_directory", ".")

    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        raise TaskError("task_id must contain 1-100 letters, digits, dot, underscore or hyphen")
    if not isinstance(repository, str) or not REPOSITORY_RE.fullmatch(repository):
        raise TaskError("source_repository must use owner/repository format")
    if not isinstance(ref, str) or not REF_RE.fullmatch(ref) or ".." in ref or ref.startswith("/"):
        raise TaskError("source_ref is invalid")
    if not isinstance(profile, str) or profile not in PROFILES:
        raise TaskError(f"profile must be one of: {', '.join(sorted(PROFILES))}")
    if not isinstance(working_directory, str) or not working_directory or Path(working_directory).is_absolute():
        raise TaskError("working_directory must be a relative path")
    if any(part in ("..", "") for part in Path(working_directory).parts):
        raise TaskError("working_directory cannot traverse outside the checked-out repository")

    return {
        "task_id": task_id,
        "source_repository": repository,
        "source_ref": ref,
        "profile": profile,
        "working_directory": working_directory,
    }


def write_result(result: dict[str, Any]) -> None:
    Path("runner-result.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    started = time.time()
    try:
        task = load_task()
        if "--validate-only" in sys.argv:
            print(f"Validated task {task['task_id']} ({task['profile']})")
            return 0

        source_root = Path(os.environ.get("SOURCE_DIR", "source")).resolve()
        target = (source_root / task["working_directory"]).resolve()
        if not target.is_relative_to(source_root) or not target.is_dir():
            raise TaskError("working_directory does not exist inside the source checkout")

        command = PROFILES[task["profile"]]
        print(f"Task: {task['task_id']}")
        print(f"Profile: {task['profile']}")
        print(f"Working directory: {task['working_directory']}")
        print(f"Command: {' '.join(command)}")
        completed = subprocess.run(
            command,
            cwd=target,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=10 * 60,
            check=False,
        )
        result = {
            "task_id": task["task_id"],
            "status": "succeeded" if completed.returncode == 0 else "failed",
            "exit_code": completed.returncode,
            "profile": task["profile"],
            "source_repository": task["source_repository"],
            "source_ref": task["source_ref"],
            "duration_seconds": round(time.time() - started, 3),
            "output": completed.stdout[-30000:],
        }
        write_result(result)
        print(completed.stdout, end="")
        print(f"Task finished with exit code {completed.returncode}")
        return completed.returncode
    except (TaskError, subprocess.TimeoutExpired) as exc:
        result = {
            "status": "failed",
            "error": str(exc),
            "duration_seconds": round(time.time() - started, 3),
        }
        write_result(result)
        print(f"Task runner error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
