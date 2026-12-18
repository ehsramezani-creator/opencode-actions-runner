"""Automated tests for Task/Result protocol validation and correlation."""
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from dispatcher.client import (
    GitHubActionsClient, RunnerError, generate_task_id, validate_result, validate_task
)


def task(**changes):
    value = {
        "task_id": "task-test-001",
        "source_repository": "octocat/example",
        "source_ref": "main",
        "profile": "python-unittest",
    }
    value.update(changes)
    return value


class ProtocolTests(unittest.TestCase):
    def test_valid_task(self):
        validate_task(task())

    def test_unknown_task_field_rejected(self):
        with self.assertRaises(RunnerError):
            validate_task(task(command="echo unsafe"))

    def test_missing_task_field_rejected(self):
        value = task()
        del value["source_ref"]
        with self.assertRaises(RunnerError):
            validate_task(value)

    def test_invalid_repository_rejected(self):
        with self.assertRaises(RunnerError):
            validate_task(task(source_repository="../outside"))

    def test_unsupported_profile_rejected(self):
        with self.assertRaises(RunnerError):
            validate_task(task(profile="shell"))

    def test_path_escape_rejected(self):
        for path in ("../outside", "a/../../b", "/tmp", "a\\b"):
            with self.subTest(path=path), self.assertRaises(RunnerError):
                validate_task(task(working_directory=path))

    def test_task_id_is_unique_format(self):
        first, second = generate_task_id(), generate_task_id()
        self.assertNotEqual(first, second)
        self.assertRegex(first, r"^task-[0-9a-f]{32}$")

    def test_valid_result(self):
        result = {"task_id": "task-test-001", "status": "succeeded", "duration_seconds": 1.2}
        self.assertEqual(validate_result(result, "task-test-001", 42), result)

    def test_non_finite_result_duration_rejected(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(RunnerError):
                validate_result({"task_id": "task-test-001", "status": "succeeded", "duration_seconds": value}, "task-test-001", 42)

    def test_result_task_mismatch_rejected(self):
        result = {"task_id": "another-task", "status": "succeeded", "duration_seconds": 1}
        with self.assertRaises(RunnerError):
            validate_result(result, "task-test-001", 42)

    def test_boolean_expected_run_id_rejected(self):
        result = {"task_id": "task-test-001", "status": "succeeded", "duration_seconds": 1}
        with self.assertRaises(RunnerError):
            validate_result(result, "task-test-001", True)

    def test_invalid_result_status_rejected(self):
        with self.assertRaises(RunnerError):
            validate_result({"task_id": "task-test-001", "status": "cancelled", "duration_seconds": 1}, "task-test-001", 42)

    def test_oversized_result_output_rejected(self):
        result = {"task_id": "task-test-001", "status": "failed", "duration_seconds": 1, "output": "x" * 30001}
        with self.assertRaises(RunnerError):
            validate_result(result, "task-test-001", 42)


class RetrievalTests(unittest.TestCase):
    def client(self, directory):
        return GitHubActionsClient("owner/runner", token="test-token",
                                   state_file=Path(directory) / "state.json")

    def test_dispatch_posts_protocol_event_and_persists_task_id(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            with patch.object(client, "_request", return_value=(b"", {})) as request:
                state = client.dispatch(task())
            self.assertEqual(state["status"], "dispatched")
            self.assertEqual(state["task_id"], "task-test-001")
            self.assertTrue(Path(directory, "state.json").exists())
            payload = request.call_args.args[2]
            self.assertEqual(payload["event_type"], "task.requested")
            self.assertEqual(payload["client_payload"]["task_id"], "task-test-001")

    def test_dispatch_generates_task_id_when_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            payload = task()
            del payload["task_id"]
            with patch.object(client, "_request", return_value=(b"", {})):
                state = client.dispatch(payload)
            self.assertRegex(state["task_id"], r"^task-[0-9a-f]{32}$")

    def test_duplicate_task_id_is_rejected_before_dispatch(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            client.state_file.write_text(json.dumps({"task_id": "task-test-001"}), encoding="utf-8")
            with patch.object(client, "_request") as request:
                with self.assertRaises(RunnerError):
                    client.dispatch(task())
            request.assert_not_called()

    def test_dispatch_post_is_not_retried_after_uncertain_network_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            import urllib.error
            with patch.object(client._opener, "open", side_effect=urllib.error.URLError("connection lost")) as request, patch("dispatcher.client.time.sleep"):
                with self.assertRaises(RunnerError):
                    client._request("POST", "/dispatches", {"event_type": "task.requested"})
            self.assertEqual(request.call_count, 1)

    def test_run_matching_requires_exact_name_and_event(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            state = {
                "task_id": "task-test-001",
                "dispatch_started_at": "2026-01-01T00:00:00+00:00",
            }
            run = {
                "id": 42, "event": "repository_dispatch", "display_title": "Task task-test-001",
                "created_at": "2026-01-01T00:00:01Z", "status": "queued",
            }
            with patch.object(client, "_list_runs", return_value=[run]), patch("dispatcher.client.time.sleep"):
                found = client.wait_for_run(state, timeout=1)
            self.assertEqual(found["id"], 42)
            self.assertEqual(state["workflow_run_id"], 42)

    def test_wait_for_run_timeout_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            state = {"task_id": "task-test-001", "dispatch_started_at": "2026-01-01T00:00:00+00:00"}
            with patch.object(client, "_list_runs", return_value=[]):
                with self.assertRaisesRegex(RunnerError, "Timed out waiting for workflow run"):
                    client.wait_for_run(state, timeout=0)

    def test_wait_for_completion_timeout_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            with self.assertRaisesRegex(RunnerError, "Timed out waiting for workflow run"):
                client.wait_for_completion({"id": 42}, timeout=0)

    def test_wait_for_completion_persists_final_workflow_state(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            state = {"task_id": "task-test-001", "status": "in_progress"}
            completed = {
                "id": 42, "status": "completed", "conclusion": "success",
                "completed_at": "2026-12-18T18:00:00Z",
            }
            with patch.object(client, "_request", return_value=(json.dumps(completed).encode(), {})):
                result = client.wait_for_completion({"id": 42}, timeout=1, state=state)
            self.assertEqual(result["conclusion"], "success")
            self.assertEqual(state["status"], "completed")
            self.assertEqual(state["workflow_conclusion"], "success")
            stored = json.loads(client.state_file.read_text(encoding="utf-8"))["tasks"]["task-test-001"]
            self.assertEqual(stored["status"], "completed")
            self.assertEqual(stored["workflow_conclusion"], "success")

    def test_wait_for_completion_uses_latest_job_timestamp_when_run_omits_it(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            state = {"task_id": "task-test-001", "status": "in_progress"}
            completed = {"id": 42, "status": "completed", "conclusion": "failure"}
            jobs = {"jobs": [
                {"status": "completed", "completed_at": "2026-12-18T18:00:02Z"},
                {"status": "completed", "completed_at": "2026-12-18T18:00:05Z"},
                {"status": "in_progress", "completed_at": None},
            ]}
            responses = [
                (json.dumps(completed).encode(), {}),
                (json.dumps(jobs).encode(), {}),
            ]
            with patch.object(client, "_request", side_effect=responses):
                result = client.wait_for_completion({"id": 42}, timeout=1, state=state)
            self.assertEqual(result["completed_at"], "2026-12-18T18:00:05Z")
            self.assertEqual(state["completed_at"], "2026-12-18T18:00:05Z")
            stored = json.loads(client.state_file.read_text(encoding="utf-8"))["tasks"]["task-test-001"]
            self.assertEqual(stored["completed_at"], "2026-12-18T18:00:05Z")

    def test_record_result_persists_result_status_and_checks_task_id(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            state = {"task_id": "task-test-001", "status": "completed"}
            result = {"task_id": "task-test-001", "status": "succeeded"}
            client.record_result(state, result)
            stored = json.loads(client.state_file.read_text(encoding="utf-8"))["tasks"]["task-test-001"]
            self.assertEqual(stored["result_status"], "succeeded")
            with self.assertRaisesRegex(RunnerError, "does not match"):
                client.record_result(state, {"task_id": "another-task", "status": "failed"})

    def test_boolean_run_id_rejected_before_completion_request(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            with patch.object(client, "_request") as request:
                with self.assertRaisesRegex(RunnerError, "Workflow run ID is invalid"):
                    client.wait_for_completion({"id": True}, timeout=1)
            request.assert_not_called()

    def test_duplicate_run_match_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            state = {"task_id": "task-test-001", "dispatch_started_at": "2026-01-01T00:00:00+00:00"}
            run = {"id": 42, "event": "repository_dispatch", "display_title": "Task task-test-001",
                   "created_at": "2026-01-01T00:00:01Z"}
            with patch.object(client, "_list_runs", return_value=[run, dict(run, id=43)]):
                with self.assertRaises(RunnerError):
                    client.wait_for_run(state, timeout=1)

    def test_artifact_json_is_parsed_and_bound_to_task(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            payload = io.BytesIO()
            with zipfile.ZipFile(payload, "w") as archive:
                archive.writestr("runner-result.json", json.dumps({
                    "task_id": "task-test-001", "status": "succeeded", "duration_seconds": 2
                }))
            responses = [
                (json.dumps({"artifacts": [{"id": 9, "name": "task-result-42", "expired": False}]}).encode(), {}),
                (payload.getvalue(), {}),
            ]
            with patch.object(client, "_request", side_effect=responses):
                result = client.retrieve_result({"id": 42, "status": "completed"}, "task-test-001")
            self.assertEqual(result["status"], "succeeded")

    def test_corrupt_artifact_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            responses = [
                (b'{"artifacts":[{"id":9,"name":"task-result-42","expired":false}]}', {}),
                (b"not-a-zip", {}),
            ]
            with patch.object(client, "_request", side_effect=responses):
                with self.assertRaises(RunnerError):
                    client.retrieve_result({"id":42,"status":"completed"}, "task-test-001")

    def test_cross_origin_redirect_strips_authorization_header(self):
        from dispatcher.client import _SafeRedirectHandler
        request = __import__("urllib.request", fromlist=["Request"]).Request(
            "https://api.github.com/repos/owner/repo/actions/artifacts/9/zip",
            headers={"Authorization": "Bearer secret-token"},
        )
        handler = _SafeRedirectHandler()
        redirected = handler.redirect_request(
            request, None, 302, "Found", {}, "https://storage.example.net/signed-artifact"
        )
        self.assertIsNotNone(redirected)
        self.assertIsNone(redirected.get_header("Authorization"))

    def test_cancel_run_posts_cancel_endpoint_and_rejects_boolean_id(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            with patch.object(client, "_request", return_value=(b"", {})) as request:
                client.cancel_run(50346157483)
            request.assert_called_once_with("POST", "/repos/owner/runner/actions/runs/50346157483/cancel")
            with self.assertRaisesRegex(RunnerError, "Workflow run ID is invalid"):
                client.cancel_run(True)

    def test_api_failure_is_reported_without_token(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            import urllib.error
            response_body = io.BytesIO(b"bad token")
            error = urllib.error.HTTPError("url", 401, "Unauthorized", {}, response_body)
            with patch.object(client._opener, "open", side_effect=error):
                with self.assertRaises(RunnerError) as caught:
                    client._request("GET", "/probe")
            self.assertNotIn("test-token", str(caught.exception))
            self.assertTrue(response_body.closed)

    def test_boolean_run_id_rejected_before_artifact_request(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            with patch.object(client, "_request") as request:
                with self.assertRaisesRegex(RunnerError, "Workflow run ID is invalid"):
                    client.retrieve_result({"id": True, "status": "completed"}, "task-test-001")
            request.assert_not_called()

    def test_missing_artifact_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            client = self.client(directory)
            with patch.object(client, "_request", return_value=(b'{"artifacts":[]}', {})):
                with self.assertRaises(RunnerError):
                    client.retrieve_result({"id": 42, "status": "completed"}, "task-test-001")


if __name__ == "__main__":
    unittest.main()
