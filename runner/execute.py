#!/usr/bin/env python3
"""Validate and execute allowlisted Python test profiles on a GitHub-hosted runner."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path, PurePosixPath
from typing import Any

PROFILES = {
    "python-unittest": [sys.executable, "-m", "unittest", "discover", "-v"],
    "python-pytest": [sys.executable, "-m", "pytest", "-q"],
}
REPOSITORY_RE = re.compile(r"^(?!\.{1,2}/)[A-Za-z0-9_.-]+/(?!\.{1,2}$)[A-Za-z0-9_.-]+$")
TASK_ID_RE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
REF_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._/-]{0,199}$")
MAX_OUTPUT_CHARS = 30_000


class TaskError(ValueError):
    """A rejected or malformed task request."""


def validate_ref(ref: Any) -> bool:
    if not isinstance(ref, str) or not REF_RE.fullmatch(ref):
        return False
    if ref.startswith("/") or ref.endswith(("/", ".")) or ".." in ref or "//" in ref or "@{" in ref:
        return False
    return all(not part.startswith(".") and not part.endswith(".lock") for part in ref.split("/"))


def load_task() -> dict[str, Any]:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        raise TaskError("GITHUB_EVENT_PATH is not available")
    try:
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TaskError(f"Unable to read repository_dispatch event: {exc}") from exc
    if not isinstance(event, dict) or not isinstance(event.get("client_payload"), dict):
        raise TaskError("client_payload must be an object")
    task = event["client_payload"]
    allowed = {"task_id", "source_repository", "source_ref", "profile", "working_directory"}
    unknown = sorted(set(task) - allowed)
    if unknown:
        raise TaskError(f"Unknown task field(s): {', '.join(unknown)}")

    task_id = task.get("task_id")
    repository = task.get("source_repository")
    ref = task.get("source_ref")
    profile = task.get("profile")
    working_directory = task.get("working_directory", ".")

    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        raise TaskError("task_id must contain 1-100 letters, digits, dot, underscore or hyphen")
    if not isinstance(repository, str) or not REPOSITORY_RE.fullmatch(repository):
        raise TaskError("source_repository must use owner/repository format")
    allowed_repositories = {
        item.strip().lower()
        for item in os.environ.get("ALLOWED_SOURCE_REPOSITORIES", "").split(",")
        if item.strip()
    }
    if not allowed_repositories:
        raise TaskError("ALLOWED_SOURCE_REPOSITORIES is not configured; refusing all source checkouts")
    if repository.lower() not in allowed_repositories:
        raise TaskError(f"Source repository is not allowlisted: {repository}")
    if not validate_ref(ref):
        raise TaskError("source_ref is not a valid supported Git ref")
    if not isinstance(profile, str) or profile not in PROFILES:
        raise TaskError(f"profile must be one of: {', '.join(sorted(PROFILES))}")
    if not isinstance(working_directory, str) or not working_directory or "\\" in working_directory:
        raise TaskError("working_directory must be a non-empty POSIX relative path")
    path = PurePosixPath(working_directory)
    if path.is_absolute() or any(part in ("..", "") for part in path.parts):
        raise TaskError("working_directory cannot traverse outside the source checkout")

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
    started = time.monotonic()
    task: dict[str, Any] | None = None
    try:
        task = load_task()
        if "--validate-only" in sys.argv:
            print(f"Validated task {task['task_id']} ({task['profile']})")
            return 0

        source_root = Path(os.environ.get("SOURCE_DIR", "source")).resolve(strict=True)
        target = (source_root / task["working_directory"]).resolve(strict=True)
        if not target.is_relative_to(source_root) or not target.is_dir():
            raise TaskError("working_directory does not resolve to a directory inside the source checkout")

        command = PROFILES[task["profile"]]
        print(f"Task: {task['task_id']}")
        print(f"Profile: {task['profile']}")
        print(f"Working directory: {task['working_directory']}")
        completed = subprocess.run(
            command,
            cwd=target,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=10 * 60,
            check=False,
        )
        output = completed.stdout[-MAX_OUTPUT_CHARS:]
        result = {
            **task,
            "status": "succeeded" if completed.returncode == 0 else "failed",
            "exit_code": completed.returncode,
            "duration_seconds": round(time.monotonic() - started, 3),
            "output": output,
        }
        write_result(result)
        print(output, end="")
        print(f"Task finished with exit code {completed.returncode}")
        return completed.returncode
    except subprocess.TimeoutExpired as exc:
        output = exc.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        result = {
            "task_id": (task or {}).get("task_id"),
            **(task or {}),
            "status": "timed_out",
            "duration_seconds": round(time.monotonic() - started, 3),
            "output": str(output)[-MAX_OUTPUT_CHARS:],
            "error": "Execution exceeded the 600-second task timeout",
        }
        write_result(result)
        print(result["error"], file=sys.stderr)
        return 124
    except Exception as exc:
        result = {
            "task_id": (task or {}).get("task_id"),
            **(task or {}),
            "status": "failed",
            "duration_seconds": round(time.monotonic() - started, 3),
            "error": f"{type(exc).__name__}: {exc}"[:2000],
        }
        write_result(result)
        print(result["error"], file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
