"""Tests for the Saviynt MCP server."""

import asyncio
import unittest

from saviynt_mcp.server import SaviyntMCP


class TestSaviyntMCPServer(unittest.TestCase):
    def setUp(self):
        self.config = {
            "url": "https://test.saviyntcloud.com",
            "username": "svc_account",
            "password": "test_password",
        }
        self.server = SaviyntMCP(self.config)

    def test_server_creates_fastmcp_instance(self):
        self.assertEqual(self.server.mcp.name, "Saviynt")

    def test_server_registers_tools(self):
        tools = asyncio.run(self.server.mcp.list_tools())
        tool_names = [t.name for t in tools]
        self.assertIn("get_users", tool_names)
        self.assertIn("get_entitlements", tool_names)
        self.assertIn("get_roles", tool_names)
        self.assertIn("create_access_request", tool_names)
        self.assertIn("get_accounts", tool_names)
        self.assertIn("list_tool_packages", tool_names)

    def test_tool_count_matches_full_package(self):
        tools = asyncio.run(self.server.mcp.list_tools())
        # 22 tools in full package + 1 introspection tool
        self.assertEqual(len(tools), 23)


if __name__ == "__main__":
    unittest.main()
