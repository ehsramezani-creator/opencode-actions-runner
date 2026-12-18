"""Unit tests for the bounded OpenCode MCP bridge."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from dispatcher import mcp_server


class MCPProtocolTests(unittest.TestCase):
    def test_initialize_advertises_tools_capability(self):
        response = mcp_server._handle({
            "jsonrpc": "2.0",
            "id": 7,
            "method": "initialize",
            "params": {"protocolVersion": mcp_server.PROTOCOL_VERSION},
        })
        self.assertEqual(response["id"], 7)
        self.assertEqual(
            response["result"]["protocolVersion"], mcp_server.PROTOCOL_VERSION
        )
        self.assertIn("tools", response["result"]["capabilities"])

    def test_tools_list_contains_only_two_bounded_tools(self):
        response = mcp_server._handle({
            "jsonrpc": "2.0", "id": 8, "method": "tools/list"
        })
        names = [tool["name"] for tool in response["result"]["tools"]]
        self.assertEqual(
            names, ["dispatch_python_task", "get_python_task_result"]
        )
        self.assertNotIn("cancel_run", names)
        self.assertNotIn("execute_command", names)

    def test_initialized_notification_has_no_response(self):
        self.assertIsNone(mcp_server._handle({
            "jsonrpc": "2.0", "method": "notifications/initialized"
        }))

    def test_unknown_method_returns_method_not_found(self):
        response = mcp_server._handle({
            "jsonrpc": "2.0", "id": 9, "method": "not/a/method"
        })
        self.assertEqual(response["error"]["code"], -32601)

    def test_dispatch_tool_returns_task_identity(self):
        class FakeClient:
            def dispatch(self, task):
                return {
                    "task_id": task["task_id"],
                    "status": "dispatched",
                    "runner_repository": "owner/runner",
                    "source_repository": task["source_repository"],
                    "source_ref": task["source_ref"],
                    "profile": task["profile"],
                }

        with patch.object(mcp_server, "_client", return_value=FakeClient()):
            response = mcp_server._handle({
                "jsonrpc": "2.0",
                "id": 10,
                "method": "tools/call",
                "params": {
                    "name": "dispatch_python_task",
                    "arguments": {
                        "task_id": "mcp-test-1",
                        "source_repository": "owner/source",
                        "source_ref": "dev",
                        "profile": "python-unittest",
                    },
                },
            })
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(payload["task_id"], "mcp-test-1")
        self.assertEqual(payload["status"], "dispatched")

    def test_dispatch_tool_rejects_unsupported_profile(self):
        response = mcp_server._handle({
            "jsonrpc": "2.0",
            "id": 11,
            "method": "tools/call",
            "params": {
                "name": "dispatch_python_task",
                "arguments": {
                    "source_repository": "owner/source",
                    "source_ref": "dev",
                    "profile": "arbitrary-shell",
                },
            },
        })
        self.assertTrue(response["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
