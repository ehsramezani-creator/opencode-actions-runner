"""Tests for the existing runner's Task validation contract."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runner.execute import TaskError, load_task, validate_ref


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

    def test_valid_ref_accepted(self):
        self.assertTrue(validate_ref("feature/test-branch"))


if __name__ == "__main__":
    unittest.main()
