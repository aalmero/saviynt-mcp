"""
Entitlement tools for the Saviynt MCP server.
"""

import logging
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from saviynt_mcp.utils.api_client import SaviyntAPIClient

logger = logging.getLogger(__name__)


# --- Parameter Models ---

class GetEntitlementsParams(BaseModel):
    """Parameters for getting entitlements."""
    endpoint: Optional[str] = Field(default=None, description="Filter by endpoint/application name")
    entitlement_type: Optional[str] = Field(default=None, description="Filter by entitlement type")
    max: int = Field(default=50, description="Maximum results")
    offset: int = Field(default=0, description="Offset for pagination")


class GetEntitlementDetailsParams(BaseModel):
    """Parameters for getting entitlement details."""
    entitlement_value: str = Field(..., description="Entitlement value (e.g. group CN)")
    endpoint: str = Field(..., description="Endpoint/application name")


class GetUserEntitlementsParams(BaseModel):
    """Parameters for getting a user's entitlements."""
    username: str = Field(..., description="Username")
    endpoint: Optional[str] = Field(default=None, description="Filter by endpoint/application")
    max: int = Field(default=50, description="Maximum results")


# --- Tool Functions ---

def get_entitlements(client: SaviyntAPIClient, params: GetEntitlementsParams) -> dict:
    """Get entitlements from Saviynt EIC."""
    payload: Dict[str, Any] = {"max": params.max, "offset": params.offset}
    if params.endpoint:
        payload["endpoint"] = params.endpoint
    if params.entitlement_type:
        payload["entitlementtype"] = params.entitlement_type
    resp = client.post("/getEntitlements", json=payload)
    data = resp.json()
    entitlements = data.get("entitlementdetails", data.get("entitlements", []))
    return {"success": True, "count": len(entitlements), "entitlements": entitlements}


def get_entitlement_details(client: SaviyntAPIClient, params: GetEntitlementDetailsParams) -> dict:
    """Get details for a specific entitlement."""
    payload = {
        "endpoint": params.endpoint,
        "entQuery": f"ent.entitlement_value = '{params.entitlement_value}'",
    }
    resp = client.post("/getEntitlements", json=payload)
    data = resp.json()
    entitlements = data.get("entitlementdetails", data.get("entitlements", []))
    return {"success": True, "entitlements": entitlements}


def get_user_entitlements(client: SaviyntAPIClient, params: GetUserEntitlementsParams) -> dict:
    """Get entitlements assigned to a specific user."""
    payload: Dict[str, Any] = {"username": params.username, "max": params.max}
    if params.endpoint:
        payload["endpoint"] = params.endpoint
    resp = client.post("/getEntitlements", json=payload)
    data = resp.json()
    entitlements = data.get("entitlementdetails", data.get("entitlements", []))
    return {"success": True, "count": len(entitlements), "entitlements": entitlements}
