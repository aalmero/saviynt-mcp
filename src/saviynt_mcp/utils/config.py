"""Configuration module for the Saviynt MCP server."""

from pydantic import BaseModel, Field


class ServerConfig(BaseModel):
    """Server configuration for Saviynt MCP."""

    url: str = Field(..., description="Saviynt EIC instance URL (e.g. https://tenant.saviyntcloud.com)")
    username: str = Field(..., description="Saviynt service account username")
    password: str = Field(..., description="Saviynt service account password")
    debug: bool = False
    timeout: int = 60
