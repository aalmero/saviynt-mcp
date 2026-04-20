"""
User management tools for the Saviynt MCP server.
"""

import logging
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from saviynt_mcp.utils.api_client import SaviyntAPIClient

logger = logging.getLogger(__name__)


# --- Parameter Models ---

class GetUserParams(BaseModel):
    """Parameters for getting users."""
    username: Optional[str] = Field(default=None, description="Filter by username")
    max: int = Field(default=50, description="Maximum number of users to return (max 500)")
    offset: int = Field(default=0, description="Offset for pagination")


class CreateUserParams(BaseModel):
    """Parameters for creating a user."""
    username: str = Field(..., description="Username for the new user")
    firstname: str = Field(..., description="First name")
    lastname: str = Field(..., description="Last name")
    email: Optional[str] = Field(default=None, description="Email address")
    displayname: Optional[str] = Field(default=None, description="Display name")
    manager: Optional[str] = Field(default=None, description="Manager username")
    department: Optional[str] = Field(default=None, description="Department name")
    title: Optional[str] = Field(default=None, description="Job title")
    user_type: Optional[str] = Field(default=None, description="User type (Employee, Contractor, etc.)")
    status: Optional[str] = Field(default=None, description="User status")


class UpdateUserParams(BaseModel):
    """Parameters for updating a user."""
    username: str = Field(..., description="Username of the user to update")
    firstname: Optional[str] = Field(default=None, description="First name")
    lastname: Optional[str] = Field(default=None, description="Last name")
    email: Optional[str] = Field(default=None, description="Email address")
    displayname: Optional[str] = Field(default=None, description="Display name")
    manager: Optional[str] = Field(default=None, description="Manager username")
    department: Optional[str] = Field(default=None, description="Department name")
    title: Optional[str] = Field(default=None, description="Job title")
    status: Optional[str] = Field(default=None, description="User status")


class GetUserAccountsParams(BaseModel):
    """Parameters for getting a user's accounts."""
    username: str = Field(..., description="Username to get accounts for")
    endpoint: Optional[str] = Field(default=None, description="Filter by endpoint/application name")
    max: int = Field(default=50, description="Maximum results")


# --- Tool Functions ---

def get_users(client: SaviyntAPIClient, params: GetUserParams) -> dict:
    """Get users from Saviynt EIC."""
    payload: Dict[str, Any] = {"max": params.max, "offset": params.offset}
    if params.username:
        payload["username"] = params.username
    resp = client.post("/getUser", json=payload)
    data = resp.json()
    users = data.get("userdetails", data.get("users", []))
    return {"success": True, "count": len(users), "users": users}


def create_user(client: SaviyntAPIClient, params: CreateUserParams) -> dict:
    """Create a new user in Saviynt EIC."""
    payload: Dict[str, Any] = {
        "username": params.username,
        "firstname": params.firstname,
        "lastname": params.lastname,
    }
    for field in ["email", "displayname", "manager", "department", "title", "user_type", "status"]:
        val = getattr(params, field)
        if val is not None:
            key = "usertype" if field == "user_type" else field
            payload[key] = val

    resp = client.post("/createUser", json=payload)
    return {"success": True, "message": f"User '{params.username}' created", "result": resp.json()}


def update_user(client: SaviyntAPIClient, params: UpdateUserParams) -> dict:
    """Update an existing user in Saviynt EIC."""
    payload: Dict[str, Any] = {"username": params.username}
    for field in ["firstname", "lastname", "email", "displayname", "manager", "department", "title", "status"]:
        val = getattr(params, field)
        if val is not None:
            payload[field] = val

    resp = client.post("/updateUser", json=payload)
    return {"success": True, "message": f"User '{params.username}' updated", "result": resp.json()}


def get_user_accounts(client: SaviyntAPIClient, params: GetUserAccountsParams) -> dict:
    """Get accounts associated with a user."""
    payload: Dict[str, Any] = {"username": params.username, "max": params.max}
    if params.endpoint:
        payload["endpoint"] = params.endpoint
    resp = client.post("/getAccounts", json=payload)
    data = resp.json()
    accounts = data.get("accountdetails", data.get("accounts", []))
    return {"success": True, "count": len(accounts), "accounts": accounts}
