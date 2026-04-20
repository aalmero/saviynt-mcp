"""
Role management tools for the Saviynt MCP server.
"""

import logging
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from saviynt_mcp.utils.api_client import SaviyntAPIClient

logger = logging.getLogger(__name__)


# --- Parameter Models ---

class GetRolesParams(BaseModel):
    """Parameters for getting roles."""
    rolename: Optional[str] = Field(default=None, description="Filter by role name")
    max: int = Field(default=50, description="Maximum results")
    offset: int = Field(default=0, description="Offset for pagination")


class GetRoleDetailsParams(BaseModel):
    """Parameters for getting role details."""
    rolename: str = Field(..., description="Role name")


class CreateRoleParams(BaseModel):
    """Parameters for creating a role."""
    rolename: str = Field(..., description="Role name")
    description: Optional[str] = Field(default=None, description="Role description")
    role_type: Optional[str] = Field(default=None, description="Role type")
    owner: Optional[str] = Field(default=None, description="Role owner username")


class AddRoleMemberParams(BaseModel):
    """Parameters for adding a user to a role."""
    rolename: str = Field(..., description="Role name")
    username: str = Field(..., description="Username to add to the role")


class RemoveRoleMemberParams(BaseModel):
    """Parameters for removing a user from a role."""
    rolename: str = Field(..., description="Role name")
    username: str = Field(..., description="Username to remove from the role")


# --- Tool Functions ---

def get_roles(client: SaviyntAPIClient, params: GetRolesParams) -> dict:
    """Get roles from Saviynt EIC."""
    payload: Dict[str, Any] = {"max": params.max, "offset": params.offset}
    if params.rolename:
        payload["rolename"] = params.rolename
    resp = client.post("/getRoles", json=payload)
    data = resp.json()
    roles = data.get("roledetails", data.get("roles", []))
    return {"success": True, "count": len(roles), "roles": roles}


def get_role_details(client: SaviyntAPIClient, params: GetRoleDetailsParams) -> dict:
    """Get details for a specific role."""
    payload = {"rolename": params.rolename}
    resp = client.post("/getRoles", json=payload)
    data = resp.json()
    roles = data.get("roledetails", data.get("roles", []))
    return {"success": True, "roles": roles}


def create_role(client: SaviyntAPIClient, params: CreateRoleParams) -> dict:
    """Create a new role in Saviynt EIC."""
    payload: Dict[str, Any] = {"rolename": params.rolename}
    if params.description:
        payload["description"] = params.description
    if params.role_type:
        payload["roletype"] = params.role_type
    if params.owner:
        payload["owner"] = params.owner
    resp = client.post("/createRole", json=payload)
    return {"success": True, "message": f"Role '{params.rolename}' created", "result": resp.json()}


def add_role_member(client: SaviyntAPIClient, params: AddRoleMemberParams) -> dict:
    """Add a user to a role."""
    payload = {"rolename": params.rolename, "username": params.username}
    resp = client.post("/addRoleMember", json=payload)
    return {
        "success": True,
        "message": f"User '{params.username}' added to role '{params.rolename}'",
        "result": resp.json(),
    }


def remove_role_member(client: SaviyntAPIClient, params: RemoveRoleMemberParams) -> dict:
    """Remove a user from a role."""
    payload = {"rolename": params.rolename, "username": params.username}
    resp = client.post("/removeRoleMember", json=payload)
    return {
        "success": True,
        "message": f"User '{params.username}' removed from role '{params.rolename}'",
        "result": resp.json(),
    }
