"""Minimal GitHub Actions dispatcher and result retriever.

Uses only the Python standard library. The caller supplies a GitHub token with
Actions: read and Contents: write permission on the runner repository.
"""
from __future__ import annotations

import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
import io
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPOSITORY_RE = re.compile(r"^(?!\.{1,2}/)[A-Za-z0-9_.-]+/(?!\.{1,2}$)[A-Za-z0-9_.-]+$")
REF_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._/-]{0,199}$")
TASK_ID_RE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
RESULT_STATUSES = {"succeeded", "failed", "timed_out"}


class RunnerError(RuntimeError):
    """Expected dispatcher, GitHub API, or result validation failure."""


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Do not leak GitHub bearer credentials to a cross-origin redirect target."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            source = urllib.parse.urlsplit(req.full_url)
            target = urllib.parse.urlsplit(newurl)
            if (source.scheme, source.netloc) != (target.scheme, target.netloc):
                redirected.remove_header("Authorization")
                redirected.remove_header("Proxy-Authorization")
                redirected.unredirected_hdrs.pop("Authorization", None)
                redirected.unredirected_hdrs.pop("Proxy-Authorization", None)
        return redirected


def generate_task_id() -> str:
    """Return a collision-resistant ID suitable for the Task protocol."""
    return "task-" + uuid.uuid4().hex


def validate_task(task: dict[str, Any]) -> None:
    required = {"task_id", "source_repository", "source_ref", "profile"}
    allowed = required | {"working_directory"}
    if not isinstance(task, dict) or set(task) - allowed or not required <= set(task):
        raise RunnerError("Task contains missing or unsupported fields")
    if not isinstance(task["task_id"], str) or not TASK_ID_RE.fullmatch(task["task_id"]):
        raise RunnerError("Invalid task_id")
    if not isinstance(task["source_repository"], str) or not REPOSITORY_RE.fullmatch(task["source_repository"]):
        raise RunnerError("Invalid source_repository")
    ref = task["source_ref"]
    if (not isinstance(ref, str) or not REF_RE.fullmatch(ref) or ref.startswith("/")
            or ref.endswith(("/", ".")) or ".." in ref or "//" in ref or "@{" in ref
            or any(part.startswith(".") or part.endswith(".lock") for part in ref.split("/"))):
        raise RunnerError("Invalid source_ref")
    if not isinstance(task["profile"], str) or task["profile"] not in {"python-unittest", "python-pytest"}:
        raise RunnerError("Unsupported profile")
    wd = task.get("working_directory", ".")
    if not isinstance(wd, str) or not wd or "\\" in wd or wd.startswith("/") or any(p == ".." for p in wd.split("/")):
        raise RunnerError("Invalid working_directory")


def validate_result(result: Any, expected_task_id: str, expected_run_id: int) -> dict[str, Any]:
    if not isinstance(result, dict):
        raise RunnerError("Result must be a JSON object")
    allowed = {"task_id", "source_repository", "source_ref", "profile", "working_directory", "status", "exit_code", "duration_seconds", "output", "error"}
    required = {"task_id", "status", "duration_seconds"}
    if set(result) - allowed or not required <= set(result):
        raise RunnerError("Result contains missing or unsupported fields")
    if result.get("task_id") != expected_task_id:
        raise RunnerError("Result task_id does not match dispatched task")
    if not isinstance(result.get("status"), str) or result["status"] not in RESULT_STATUSES:
        raise RunnerError("Result status is invalid")
    duration = result.get("duration_seconds")
    if (isinstance(duration, bool) or not isinstance(duration, (int, float))
            or duration < 0 or (isinstance(duration, float) and not math.isfinite(duration))):
        raise RunnerError("Result duration_seconds is invalid")
    if "output" in result and (not isinstance(result["output"], str) or len(result["output"]) > 30000):
        raise RunnerError("Result output is invalid or too large")
    if "error" in result and (not isinstance(result["error"], str) or len(result["error"]) > 2000):
        raise RunnerError("Result error is invalid or too large")
    for field in ("source_repository", "source_ref", "profile", "working_directory"):
        if field in result and not isinstance(result[field], str):
            raise RunnerError(f"Result {field} must be a string")
    if "profile" in result and result["profile"] not in {"python-unittest", "python-pytest"}:
        raise RunnerError("Result profile is invalid")
    if "exit_code" in result and (isinstance(result["exit_code"], bool) or not isinstance(result["exit_code"], int)):
        raise RunnerError("Result exit_code is invalid")
    if isinstance(expected_run_id, bool) or not isinstance(expected_run_id, int) or expected_run_id <= 0:
        raise RunnerError("Expected workflow run ID is invalid")
    return result


class GitHubActionsClient:
    def __init__(
        self,
        runner_repository: str,
        token: str | None = None,
        state_file: str | Path = ".opencode-actions-state.json",
        api_url: str | None = None,
        poll_interval: float = 5,
    ) -> None:
        if not REPOSITORY_RE.fullmatch(runner_repository):
            raise RunnerError("runner_repository must use owner/repository format")
        self.repository = runner_repository
        self.token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not self.token:
            raise RunnerError("Set GITHUB_TOKEN or GH_TOKEN; token is never written to state/logs")
        self.api_url = (api_url or os.environ.get("GITHUB_API_URL") or "https://api.github.com").rstrip("/")
        self.state_file = Path(state_file)
        self.poll_interval = max(0.25, poll_interval)
        self._opener = urllib.request.build_opener(_SafeRedirectHandler())

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None,
                 accept: str = "application/vnd.github+json") -> tuple[bytes, dict[str, str]]:
        url = self.api_url + path
        data = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(
            url, data=data, method=method,
            headers={
                "Accept": accept,
                "Authorization": "Bearer " + self.token,
                "X-GitHub-Api-Version": "2022-11-28",
                "Content-Type": "application/json",
                "User-Agent": "opencode-actions-runner",
            },
        )
        for attempt in range(4):
            try:
                with self._opener.open(request, timeout=30) as response:
                    return response.read(), dict(response.headers.items())
            except urllib.error.HTTPError as exc:
                try:
                    body = exc.read().decode("utf-8", errors="replace")[:1000]
                    status_code = exc.code
                    retry_after = exc.headers.get("Retry-After")
                finally:
                    exc.close()
                if method == "GET" and status_code in (403, 429, 500, 502, 503, 504) and attempt < 3:
                    delay = min(30, int(retry_after)) if retry_after and retry_after.isdigit() else 2 ** attempt
                    time.sleep(delay)
                    continue
                raise RunnerError(f"GitHub API {status_code}: {body}") from exc
            except (urllib.error.URLError, TimeoutError) as exc:
                # Never automatically retry a write: a lost response could hide a successful dispatch.
                if method == "GET" and attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                raise RunnerError(f"GitHub API connection failed: {exc}") from exc
        raise RunnerError("GitHub API request failed after retries")

    def _repo_path(self, suffix: str) -> str:
        owner, repo = self.repository.split("/", 1)
        return f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}{suffix}"

    def _load_states(self) -> dict[str, Any]:
        if not self.state_file.exists():
            return {}
        try:
            stored = json.loads(self.state_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RunnerError("Local dispatcher state is unreadable; refusing to overwrite it") from exc
        if isinstance(stored, dict) and isinstance(stored.get("tasks"), dict):
            return stored["tasks"]
        if isinstance(stored, dict) and isinstance(stored.get("task_id"), str):
            return {stored["task_id"]: stored}
        raise RunnerError("Local dispatcher state has an unsupported structure")

    def _save_state(self, state: dict[str, Any]) -> None:
        states = self._load_states()
        states[state["task_id"]] = state
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.state_file.with_suffix(self.state_file.suffix + ".tmp")
        temporary.write_text(json.dumps({"tasks": states}, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, self.state_file)
    def dispatch(self, task: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(task, dict):
            raise RunnerError("Task must be a JSON object")
        if not task.get("task_id"):
            task["task_id"] = generate_task_id()
        validate_task(task)
        # A run-name embeds the unique ID, allowing an unambiguous lookup after
        # repository_dispatch (whose API response intentionally has no run ID).
        if task["task_id"] in self._load_states():
            raise RunnerError("This task_id is already recorded locally; refusing duplicate dispatch")
        started = datetime.now(timezone.utc).isoformat()
        state = {
            "task_id": task["task_id"],
            "runner_repository": self.repository,
            "source_repository": task["source_repository"],
            "source_ref": task["source_ref"],
            "profile": task["profile"],
            "dispatch_started_at": started,
            "status": "dispatching",
            "workflow_run_id": None,
        }
        self._save_state(state)
        payload = {"event_type": "task.requested", "client_payload": task}
        try:
            self._request("POST", self._repo_path("/dispatches"), payload)
        except RunnerError as exc:
            state["status"] = "dispatch_unknown"
            self._save_state(state)
            raise RunnerError(
                "Dispatch outcome is uncertain; do not resend with this task_id. "
                "Check GitHub Actions before creating a new task."
            ) from exc
        state["status"] = "dispatched"
        self._save_state(state)
        return state

    def cancel_run(self, run_id: int) -> None:
        """Request cancellation of a GitHub Actions workflow run."""
        if isinstance(run_id, bool) or not isinstance(run_id, int) or run_id <= 0:
            raise RunnerError("Workflow run ID is invalid")
        self._request("POST", self._repo_path(f"/actions/runs/{run_id}/cancel"))

    def _list_runs(self) -> list[dict[str, Any]]:
        query = urllib.parse.urlencode({"event": "repository_dispatch", "per_page": 100})
        raw, _ = self._request("GET", self._repo_path("/actions/runs") + "?" + query)
        try:
            return json.loads(raw).get("workflow_runs", [])
        except (json.JSONDecodeError, AttributeError) as exc:
            raise RunnerError("GitHub returned an invalid workflow-runs response") from exc

    def wait_for_run(self, state: dict[str, Any], timeout: float = 180) -> dict[str, Any]:
        deadline = time.monotonic() + timeout
        task_id = state["task_id"]
        started = datetime.fromisoformat(state["dispatch_started_at"])
        while time.monotonic() < deadline:
            candidates = []
            for run in self._list_runs():
                created = datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))
                if run.get("event") == "repository_dispatch" and run.get("display_title") == f"Task {task_id}" and created >= started:
                    candidates.append(run)
            if len(candidates) > 1:
                raise RunnerError("Multiple workflow runs match this task_id; refusing ambiguous correlation")
            if candidates:
                run = candidates[0]
                state["workflow_run_id"] = run["id"]
                state["workflow_run_url"] = run.get("html_url")
                state["status"] = run.get("status", "queued")
                self._save_state(state)
                return run
            time.sleep(self.poll_interval)
        raise RunnerError(f"Timed out waiting for workflow run for task {task_id}")

    def wait_for_completion(self, run: dict[str, Any], timeout: float = 1000,
                            state: dict[str, Any] | None = None) -> dict[str, Any]:
        run_id = run.get("id")
        if isinstance(run_id, bool) or not isinstance(run_id, int) or run_id <= 0:
            raise RunnerError("Workflow run ID is invalid")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            raw, _ = self._request("GET", self._repo_path(f"/actions/runs/{run_id}"))
            try:
                current = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise RunnerError("GitHub returned invalid workflow run JSON") from exc
            if current.get("status") == "completed":
                completed_at = current.get("completed_at")
                if not completed_at:
                    jobs_raw, _ = self._request(
                        "GET", self._repo_path(f"/actions/runs/{run_id}/jobs?per_page=100")
                    )
                    try:
                        jobs = json.loads(jobs_raw).get("jobs", [])
                    except (json.JSONDecodeError, AttributeError) as exc:
                        raise RunnerError("GitHub returned invalid workflow jobs response") from exc
                    job_completion_times = [
                        job.get("completed_at") for job in jobs
                        if job.get("status") == "completed" and job.get("completed_at")
                    ]
                    if job_completion_times:
                        completed_at = max(job_completion_times)
                if state is not None:
                    state["status"] = "completed"
                    state["workflow_conclusion"] = current.get("conclusion")
                    state["completed_at"] = completed_at
                    self._save_state(state)
                if completed_at:
                    current["completed_at"] = completed_at
                return current
            time.sleep(self.poll_interval)
        raise RunnerError(f"Timed out waiting for workflow run {run_id}")

    def record_result(self, state: dict[str, Any], result: dict[str, Any]) -> None:
        """Persist the validated Result status against its dispatched Task."""
        if state.get("task_id") != result.get("task_id"):
            raise RunnerError("Result task_id does not match local Task state")
        state["result_status"] = result["status"]
        self._save_state(state)

    def retrieve_result(self, run: dict[str, Any], expected_task_id: str) -> dict[str, Any]:
        run_id = run.get("id")
        if isinstance(run_id, bool) or not isinstance(run_id, int) or run_id <= 0:
            raise RunnerError("Workflow run ID is invalid")
        if run.get("status") != "completed":
            raise RunnerError("Cannot retrieve result before workflow completion")
        raw, _ = self._request("GET", self._repo_path(f"/actions/runs/{run_id}/artifacts"))
        try:
            artifacts = json.loads(raw).get("artifacts", [])
        except (json.JSONDecodeError, AttributeError) as exc:
            raise RunnerError("GitHub returned invalid artifact metadata") from exc
        expected_name = f"task-result-{run_id}"
        matches = [a for a in artifacts if a.get("name") == expected_name and not a.get("expired")]
        if len(matches) != 1:
            raise RunnerError(f"Expected exactly one non-expired artifact named {expected_name}")
        archive, _ = self._request(
            "GET", self._repo_path(f"/actions/artifacts/{matches[0]['id']}/zip"),
            accept="application/vnd.github+json",
        )
        try:
            with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
                names = [n for n in bundle.namelist() if n == "runner-result.json" or n.endswith("/runner-result.json")]
                if len(names) != 1:
                    raise RunnerError("Artifact must contain exactly one runner-result.json")
                result = json.loads(bundle.read(names[0]))
        except (zipfile.BadZipFile, KeyError, json.JSONDecodeError) as exc:
            raise RunnerError(f"Artifact ZIP or runner-result.json is invalid: {exc}") from exc
        return validate_result(result, expected_task_id, run_id)
