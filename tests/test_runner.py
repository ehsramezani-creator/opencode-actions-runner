"""Tests for the existing runner's Task validation contract."""
import json
import re
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runner.execute import TaskError, load_task, main, validate_ref, REPOSITORY_RE


class RunnerTaskTests(unittest.TestCase):
    def load(self, payload):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False)
        try:
            json.dump({"client_payload": payload}, handle)
            handle.close()
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": handle.name,
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
            }):
                return load_task()
        finally:
            Path(handle.name).unlink(missing_ok=True)

    def test_valid_task(self):
        result = self.load({
            "task_id": "test-1", "source_repository": "octocat/example",
            "source_ref": "main", "profile": "python-unittest",
        })
        self.assertEqual(result["task_id"], "test-1")

    def test_invalid_source_repository_rejected(self):
        with self.assertRaises(TaskError):
            self.load({
                "task_id": "test-1", "source_repository": "../outside",
                "source_ref": "main", "profile": "python-unittest",
            })

    def test_unknown_field_rejected(self):
        with self.assertRaises(TaskError):
            self.load({
                "task_id": "test-1", "source_repository": "octocat/example",
                "source_ref": "main", "profile": "python-unittest", "command": "unsafe",
            })

    def test_empty_allowlist_fails_closed(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            json.dump({"client_payload": {
                "task_id": "test-1", "source_repository": "octocat/example",
                "source_ref": "main", "profile": "python-unittest",
            }}, handle)
            path = handle.name
        try:
            with patch.dict(os.environ, {"GITHUB_EVENT_PATH": path, "ALLOWED_SOURCE_REPOSITORIES": ""}):
                with self.assertRaises(TaskError):
                    load_task()
        finally:
            Path(path).unlink(missing_ok=True)

    def test_ref_traversal_and_invalid_components_rejected(self):
        for ref in ("../main", "feature//x", ".hidden", "main.lock", "a/../b"):
            with self.subTest(ref=ref):
                self.assertFalse(validate_ref(ref))

    def test_working_directory_escape_rejected(self):
        with self.assertRaises(TaskError):
            self.load({
                "task_id": "test-1", "source_repository": "octocat/example",
                "source_ref": "main", "profile": "python-unittest",
                "working_directory": "../outside",
            })

    def test_runner_timeout_produces_timed_out_result(self):
        with tempfile.TemporaryDirectory() as directory:
            event_path = Path(directory) / "event.json"
            event_path.write_text(json.dumps({"client_payload": {
                "task_id": "test-timeout", "source_repository": "octocat/example",
                "source_ref": "main", "profile": "python-unittest",
            }}), encoding="utf-8")
            captured = {}
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(event_path),
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
                "SOURCE_DIR": directory,
            }):
                with patch.object(sys, "argv", ["execute.py"]):
                    with patch("runner.execute.subprocess.run", side_effect=subprocess.TimeoutExpired("tests", 600, output="partial output")):
                        with patch("runner.execute.write_result", side_effect=lambda result: captured.update(result)):
                            self.assertEqual(main(), 124)
            self.assertEqual(captured["status"], "timed_out")
            self.assertEqual(captured["task_id"], "test-timeout")
            self.assertIn("partial output", captured["output"])

    def test_runner_caps_result_output(self):
        with tempfile.TemporaryDirectory() as directory:
            event_path = Path(directory) / "event.json"
            event_path.write_text(json.dumps({"client_payload": {
                "task_id": "test-output", "source_repository": "octocat/example",
                "source_ref": "main", "profile": "python-unittest",
            }}), encoding="utf-8")
            captured = {}
            completed = subprocess.CompletedProcess("tests", 0, stdout="x" * 30001)
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(event_path),
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
                "SOURCE_DIR": directory,
            }):
                with patch.object(sys, "argv", ["execute.py"]):
                    with patch("runner.execute.subprocess.run", return_value=completed):
                        with patch("runner.execute.write_result", side_effect=lambda result: captured.update(result)):
                            self.assertEqual(main(), 0)
            self.assertEqual(len(captured["output"]), 30000)

    def test_valid_ref_accepted(self):
        self.assertTrue(validate_ref("feature/test-branch"))


if __name__ == "__main__":
    unittest.main()


class RunnerAcceptanceTests(unittest.TestCase):
    def make_event(self, directory, payload):
        event_path = Path(directory) / "event.json"
        event_path.write_text(json.dumps({"client_payload": payload}), encoding="utf-8")
        return event_path

    def valid_payload(self, **overrides):
        payload = {
            "task_id": "acceptance-1",
            "source_repository": "octocat/example",
            "source_ref": "main",
            "profile": "python-unittest",
            "working_directory": ".",
        }
        payload.update(overrides)
        return payload

    def test_invalid_task_id_rejected(self):
        for task_id in ("", "has spaces", "x" * 101, "../bad"):
            with self.subTest(task_id=task_id):
                with self.assertRaises(TaskError):
                    RunnerTaskTests().load(self.valid_payload(task_id=task_id))

    def test_non_allowlisted_repository_rejected(self):
        with self.assertRaises(TaskError):
            RunnerTaskTests().load(self.valid_payload(source_repository="other/project"))

    def test_invalid_profile_rejected(self):
        with self.assertRaises(TaskError):
            RunnerTaskTests().load(self.valid_payload(profile="shell"))

    def test_invalid_refs_rejected(self):
        for ref in ("", "../main", "main/", "main.lock", "feature//x", "a/../b", "@{bad"):
            with self.subTest(ref=ref):
                with self.assertRaises(TaskError):
                    RunnerTaskTests().load(self.valid_payload(source_ref=ref))

    def test_invalid_working_directories_rejected(self):
        for path in ("", "/tmp", "../outside", "a/../../outside", r"a\\b"):
            with self.subTest(path=path):
                with self.assertRaises(TaskError):
                    RunnerTaskTests().load(self.valid_payload(working_directory=path))

    def test_non_object_client_payload_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            event_path = self.make_event(directory, [])
            event_path.write_text(json.dumps({"client_payload": []}), encoding="utf-8")
            with patch.dict(os.environ, {"GITHUB_EVENT_PATH": str(event_path)}):
                with self.assertRaises(TaskError):
                    load_task()

    def test_symlink_working_directory_cannot_escape_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "source"
            outside = Path(directory) / "outside"
            root.mkdir()
            outside.mkdir()
            try:
                (root / "escape").symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"symlink creation is unavailable: {exc}")
            event_path = self.make_event(directory, self.valid_payload(working_directory="escape"))
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(event_path),
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
                "SOURCE_DIR": str(root),
            }):
                with patch.object(sys, "argv", ["execute.py"]):
                    with patch("runner.execute.write_result"):
                        self.assertEqual(main(), 1)

    def test_success_result_has_required_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "source"
            root.mkdir()
            event_path = self.make_event(directory, self.valid_payload())
            completed = subprocess.CompletedProcess("tests", 0, stdout="all tests passed")
            captured = {}
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(event_path),
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
                "SOURCE_DIR": str(root),
            }):
                with patch.object(sys, "argv", ["execute.py"]):
                    with patch("runner.execute.subprocess.run", return_value=completed):
                        with patch("runner.execute.write_result", side_effect=lambda result: captured.update(result)):
                            self.assertEqual(main(), 0)
            self.assertEqual(captured["status"], "succeeded")
            self.assertEqual(captured["task_id"], "acceptance-1")
            self.assertEqual(captured["exit_code"], 0)
            self.assertGreaterEqual(captured["duration_seconds"], 0)
            self.assertEqual(captured["output"], "all tests passed")

    def test_failed_test_result_has_required_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "source"
            root.mkdir()
            event_path = self.make_event(directory, self.valid_payload())
            completed = subprocess.CompletedProcess("tests", 2, stdout="2 tests failed")
            captured = {}
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(event_path),
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
                "SOURCE_DIR": str(root),
            }):
                with patch.object(sys, "argv", ["execute.py"]):
                    with patch("runner.execute.subprocess.run", return_value=completed):
                        with patch("runner.execute.write_result", side_effect=lambda result: captured.update(result)):
                            self.assertEqual(main(), 2)
            self.assertEqual(captured["status"], "failed")
            self.assertEqual(captured["exit_code"], 2)
            self.assertEqual(captured["output"], "2 tests failed")

    def test_timeout_output_accepts_bytes_and_obeys_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            event_path = self.make_event(directory, self.valid_payload())
            captured = {}
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(event_path),
                "ALLOWED_SOURCE_REPOSITORIES": "octocat/example",
                "SOURCE_DIR": directory,
            }):
                with patch.object(sys, "argv", ["execute.py"]):
                    with patch("runner.execute.subprocess.run",
                               side_effect=subprocess.TimeoutExpired("tests", 600, output=b"x" * 30001)):
                        with patch("runner.execute.write_result", side_effect=lambda result: captured.update(result)):
                            self.assertEqual(main(), 124)
            self.assertEqual(captured["status"], "timed_out")
            self.assertEqual(len(captured["output"]), 30000)
            self.assertEqual(captured["task_id"], "acceptance-1")

    def test_source_repository_schema_matches_runner(self):
        schema = json.loads(
            Path("protocol/task-schema.json").read_text(encoding="utf-8")
        )
        pattern = schema["$defs"]["task"]["properties"]["source_repository"]["pattern"]
        self.assertEqual(pattern, REPOSITORY_RE.pattern)

        for repository in (
            "octocat/example",
            "../foo",
            "./foo",
            "owner/..",
            "owner/.",
        ):
            with self.subTest(repository=repository):
                self.assertEqual(
                    bool(re.fullmatch(pattern, repository)),
                    bool(REPOSITORY_RE.fullmatch(repository)),
                )

