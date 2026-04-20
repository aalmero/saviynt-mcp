"""
Tool registry for the Saviynt MCP server.
"""

from typing import Any, Callable, Dict, Tuple, Type

from saviynt_mcp.tools.user_tools import (
    CreateUserParams, GetUserAccountsParams, GetUserParams, UpdateUserParams,
    create_user, get_user_accounts, get_users, update_user,
)
from saviynt_mcp.tools.entitlement_tools import (
    GetEntitlementDetailsParams, GetEntitlementsParams, GetUserEntitlementsParams,
    get_entitlement_details, get_entitlements, get_user_entitlements,
)
from saviynt_mcp.tools.role_tools import (
    AddRoleMemberParams, CreateRoleParams, GetRoleDetailsParams, GetRolesParams,
    RemoveRoleMemberParams,
    add_role_member, create_role, get_role_details, get_roles, remove_role_member,
)
from saviynt_mcp.tools.access_request_tools import (
    ApproveRequestParams, CreateAccessRequestParams, GetAccessRequestStatusParams,
    GetPendingApprovalsParams, RejectRequestParams,
    approve_request, create_access_request, get_access_request_status,
    get_pending_approvals, reject_request,
)
from saviynt_mcp.tools.account_tools import (
    DisableAccountParams, EnableAccountParams, GetAccountDetailsParams,
    GetAccountsParams, GetEndpointsParams,
    disable_account, enable_account, get_account_details, get_accounts, get_endpoints,
)

ToolDefinition = Tuple[Callable, Type[Any], str]


def get_tool_definitions() -> Dict[str, ToolDefinition]:
    """Return all available Saviynt tool definitions."""
    return {
        # User tools
        "get_users": (get_users, GetUserParams, "Get users from Saviynt EIC"),
        "create_user": (create_user, CreateUserParams, "Create a new user in Saviynt EIC"),
        "update_user": (update_user, UpdateUserParams, "Update an existing user in Saviynt EIC"),
        "get_user_accounts": (
            get_user_accounts, GetUserAccountsParams,
            "Get accounts associated with a user",
        ),
        # Entitlement tools
        "get_entitlements": (
            get_entitlements, GetEntitlementsParams,
            "Get entitlements from Saviynt EIC",
        ),
        "get_entitlement_details": (
            get_entitlement_details, GetEntitlementDetailsParams,
            "Get details for a specific entitlement by value and endpoint",
        ),
        "get_user_entitlements": (
            get_user_entitlements, GetUserEntitlementsParams,
            "Get entitlements assigned to a specific user",
        ),
        # Role tools
        "get_roles": (get_roles, GetRolesParams, "Get roles from Saviynt EIC"),
        "get_role_details": (
            get_role_details, GetRoleDetailsParams,
            "Get details for a specific role",
        ),
        "create_role": (create_role, CreateRoleParams, "Create a new role in Saviynt EIC"),
        "add_role_member": (
            add_role_member, AddRoleMemberParams,
            "Add a user to a role",
        ),
        "remove_role_member": (
            remove_role_member, RemoveRoleMemberParams,
            "Remove a user from a role",
        ),
        # Access request tools
        "create_access_request": (
            create_access_request, CreateAccessRequestParams,
            "Create an access request for entitlements",
        ),
        "get_access_request_status": (
            get_access_request_status, GetAccessRequestStatusParams,
            "Get the status of an access request",
        ),
        "get_pending_approvals": (
            get_pending_approvals, GetPendingApprovalsParams,
            "Get pending approval tasks for an approver",
        ),
        "approve_request": (
            approve_request, ApproveRequestParams,
            "Approve an access request",
        ),
        "reject_request": (
            reject_request, RejectRequestParams,
            "Reject an access request",
        ),
        # Account tools
        "get_accounts": (get_accounts, GetAccountsParams, "Get accounts from Saviynt EIC"),
        "get_account_details": (
            get_account_details, GetAccountDetailsParams,
            "Get details for a specific account on an endpoint",
        ),
        "enable_account": (
            enable_account, EnableAccountParams,
            "Enable a disabled account",
        ),
        "disable_account": (
            disable_account, DisableAccountParams,
            "Disable an account",
        ),
        "get_endpoints": (
            get_endpoints, GetEndpointsParams,
            "List endpoints/applications configured in Saviynt",
        ),
    }
