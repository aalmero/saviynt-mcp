"""
Account management tools for the Saviynt MCP server.
"""

import logging
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from saviynt_mcp.utils.api_client import SaviyntAPIClient

logger = logging.getLogger(__name__)


# --- Parameter Models ---

class GetAccountsParams(BaseModel):
    """Parameters for getting accounts."""
    endpoint: Optional[str] = Field(default=None, description="Filter by endpoint/application name")
    accountname: Optional[str] = Field(default=None, description="Filter by account name")
    max: int = Field(default=50, description="Maximum results")
    offset: int = Field(default=0, description="Offset for pagination")


class GetAccountDetailsParams(BaseModel):
    """Parameters for getting account details."""
    accountname: str = Field(..., description="Account name")
    endpoint: str = Field(..., description="Endpoint/application name")


class EnableAccountParams(BaseModel):
    """Parameters for enabling an account."""
    accountname: str = Field(..., description="Account name")
    endpoint: str = Field(..., description="Endpoint/application name")


class DisableAccountParams(BaseModel):
    """Parameters for disabling an account."""
    accountname: str = Field(..., description="Account name")
    endpoint: str = Field(..., description="Endpoint/application name")


class GetEndpointsParams(BaseModel):
    """Parameters for listing endpoints/applications."""
    max: int = Field(default=50, description="Maximum results")
    offset: int = Field(default=0, description="Offset for pagination")


# --- Tool Functions ---

def get_accounts(client: SaviyntAPIClient, params: GetAccountsParams) -> dict:
    """Get accounts from Saviynt EIC."""
    payload: Dict[str, Any] = {"max": params.max, "offset": params.offset}
    if params.endpoint:
        payload["endpoint"] = params.endpoint
    if params.accountname:
        payload["accountname"] = params.accountname
    resp = client.post("/getAccounts", json=payload)
    data = resp.json()
    accounts = data.get("accountdetails", data.get("accounts", []))
    return {"success": True, "count": len(accounts), "accounts": accounts}


def get_account_details(client: SaviyntAPIClient, params: GetAccountDetailsParams) -> dict:
    """Get details for a specific account."""
    payload = {"accountname": params.accountname, "endpoint": params.endpoint}
    resp = client.post("/getAccounts", json=payload)
    data = resp.json()
    accounts = data.get("accountdetails", data.get("accounts", []))
    return {"success": True, "accounts": accounts}


def enable_account(client: SaviyntAPIClient, params: EnableAccountParams) -> dict:
    """Enable a disabled account."""
    payload = {
        "accountname": params.accountname,
        "endpoint": params.endpoint,
        "action": "enable",
    }
    resp = client.post("/updateAccount", json=payload)
    return {
        "success": True,
        "message": f"Account '{params.accountname}' enabled on {params.endpoint}",
        "result": resp.json(),
    }


def disable_account(client: SaviyntAPIClient, params: DisableAccountParams) -> dict:
    """Disable an account."""
    payload = {
        "accountname": params.accountname,
        "endpoint": params.endpoint,
        "action": "disable",
    }
    resp = client.post("/updateAccount", json=payload)
    return {
        "success": True,
        "message": f"Account '{params.accountname}' disabled on {params.endpoint}",
        "result": resp.json(),
    }


def get_endpoints(client: SaviyntAPIClient, params: GetEndpointsParams) -> dict:
    """List endpoints/applications configured in Saviynt."""
    payload: Dict[str, Any] = {"max": params.max, "offset": params.offset}
    resp = client.post("/getEndpoints", json=payload)
    data = resp.json()
    endpoints = data.get("endpointdetails", data.get("endpoints", []))
    return {"success": True, "count": len(endpoints), "endpoints": endpoints}
