"""Tests for user tools."""

import unittest
from unittest.mock import MagicMock

from saviynt_mcp.tools.user_tools import (
    CreateUserParams, GetUserParams, UpdateUserParams,
    create_user, get_users, update_user,
)


class TestUserTools(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()

    def test_get_users(self):
        self.client.post.return_value.json.return_value = {
            "userdetails": [{"username": "jdoe", "firstname": "John"}]
        }
        result = get_users(self.client, GetUserParams(max=10))
        self.assertTrue(result["success"])
        self.assertEqual(result["count"], 1)
        self.client.post.assert_called_once_with(
            "/getUser", json={"max": 10, "offset": 0}
        )

    def test_get_users_with_filter(self):
        self.client.post.return_value.json.return_value = {
            "userdetails": [{"username": "jdoe"}]
        }
        result = get_users(self.client, GetUserParams(username="jdoe"))
        self.assertTrue(result["success"])
        self.client.post.assert_called_once_with(
            "/getUser", json={"max": 50, "offset": 0, "username": "jdoe"}
        )

    def test_create_user(self):
        self.client.post.return_value.json.return_value = {"msg": "success"}
        params = CreateUserParams(username="jdoe", firstname="John", lastname="Doe")
        result = create_user(self.client, params)
        self.assertTrue(result["success"])
        self.assertIn("jdoe", result["message"])

    def test_update_user(self):
        self.client.post.return_value.json.return_value = {"msg": "success"}
        params = UpdateUserParams(username="jdoe", title="Engineer")
        result = update_user(self.client, params)
        self.assertTrue(result["success"])
        self.client.post.assert_called_once_with(
            "/updateUser", json={"username": "jdoe", "title": "Engineer"}
        )


if __name__ == "__main__":
    unittest.main()
