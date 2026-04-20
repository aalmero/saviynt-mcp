"""
Access request tools for the Saviynt MCP server.
"""

import logging
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from saviynt_mcp.utils.api_client import SaviyntAPIClient

logger = logging.getLogger(__name__)


# --- Parameter Models ---

class CreateAccessRequestParams(BaseModel):
    """Parameters for creating an access request."""
    requestor: str = Field(..., description="Username of the requestor")
    requestee: str = Field(..., description="Username of the user to grant access to")
    endpoint: str = Field(..., description="Endpoint/application name")
    entitlements: List[str] = Field(..., description="List of entitlement values to request")
    comments: Optional[str] = Field(default=None, description="Request comments/justification")
    request_type: Optional[str] = Field(default=None, description="Request type (e.g. Add, Remove)")


class GetAccessRequestStatusParams(BaseModel):
    """Parameters for getting access request status."""
    request_id: str = Field(..., description="Access request ID")


class GetPendingApprovalsParams(BaseModel):
    """Parameters for getting pending approvals."""
    approver: str = Field(..., description="Approver username")
    max: int = Field(default=50, description="Maximum results")
    offset: int = Field(default=0, description="Offset for pagination")


class ApproveRequestParams(BaseModel):
    """Parameters for approving an access request."""
    request_id: str = Field(..., description="Access request ID")
    approver: str = Field(..., description="Approver username")
    comments: Optional[str] = Field(default=None, description="Approval comments")


class RejectRequestParams(BaseModel):
    """Parameters for rejecting an access request."""
    request_id: str = Field(..., description="Access request ID")
    approver: str = Field(..., description="Approver/rejector username")
    comments: Optional[str] = Field(default=None, description="Rejection reason")


# --- Tool Functions ---

def create_access_request(client: SaviyntAPIClient, params: CreateAccessRequestParams) -> dict:
    """Create an access request in Saviynt EIC."""
    entitlement_list = [{"entitlementvalue": e} for e in params.entitlements]
    payload: Dict[str, Any] = {
        "requestor": params.requestor,
        "requestee": params.requestee,
        "endpoint": params.endpoint,
        "entitlements": entitlement_list,
    }
    if params.comments:
        payload["comments"] = params.comments
    if params.request_type:
        payload["requesttype"] = params.request_type

    resp = client.post("/createRequest", json=payload)
    return {"success": True, "message": "Access request created", "result": resp.json()}


def get_access_request_status(
    client: SaviyntAPIClient, params: GetAccessRequestStatusParams
) -> dict:
    """Get the status of an access request."""
    payload = {"requestid": params.request_id}
    resp = client.post("/getRequestStatus", json=payload)
    return {"success": True, "request_status": resp.json()}


def get_pending_approvals(client: SaviyntAPIClient, params: GetPendingApprovalsParams) -> dict:
    """Get pending approval tasks for an approver."""
    payload: Dict[str, Any] = {
        "approver": params.approver,
        "max": params.max,
        "offset": params.offset,
    }
    resp = client.post("/getPendingApprovals", json=payload)
    data = resp.json()
    approvals = data.get("approvaldetails", data.get("approvals", []))
    return {"success": True, "count": len(approvals), "approvals": approvals}


def approve_request(client: SaviyntAPIClient, params: ApproveRequestParams) -> dict:
    """Approve an access request."""
    payload: Dict[str, Any] = {
        "requestid": params.request_id,
        "approver": params.approver,
        "action": "approve",
    }
    if params.comments:
        payload["comments"] = params.comments
    resp = client.post("/approveRequest", json=payload)
    return {
        "success": True,
        "message": f"Request {params.request_id} approved",
        "result": resp.json(),
    }


def reject_request(client: SaviyntAPIClient, params: RejectRequestParams) -> dict:
    """Reject an access request."""
    payload: Dict[str, Any] = {
        "requestid": params.request_id,
        "approver": params.approver,
        "action": "reject",
    }
    if params.comments:
        payload["comments"] = params.comments
    resp = client.post("/approveRequest", json=payload)
    return {
        "success": True,
        "message": f"Request {params.request_id} rejected",
        "result": resp.json(),
    }
