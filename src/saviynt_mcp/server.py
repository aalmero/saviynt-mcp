"""
Saviynt MCP Server

Main implementation using FastMCP 2.0.
"""

import json
import logging
import os
from typing import Any, Dict, List, Union

import yaml
from fastmcp import FastMCP
from fastmcp.tools import FunctionTool
from pydantic import ValidationError

from saviynt_mcp.utils.api_client import SaviyntAPIClient
from saviynt_mcp.utils.config import ServerConfig
from saviynt_mcp.utils.tool_registry import get_tool_definitions

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOOL_PACKAGE_CONFIG_PATH = os.getenv("TOOL_PACKAGE_CONFIG_PATH", "config/tool_packages.yaml")


def serialize_tool_output(result: Any, tool_name: str) -> str:
    """Serialize tool output to a JSON string."""
    try:
        if isinstance(result, str):
            try:
                return json.dumps(json.loads(result), indent=2)
            except json.JSONDecodeError:
                return result
        elif isinstance(result, dict):
            return json.dumps(result, indent=2)
        elif hasattr(result, "model_dump"):
            return json.dumps(result.model_dump(), indent=2)
        else:
            return str(result)
    except Exception as e:
        logger.error(f"Serialization error for '{tool_name}': {e}", exc_info=True)
        return json.dumps({"error": f"Serialization failed for {tool_name}", "details": str(e)})


class SaviyntMCP:
    """
    Saviynt MCP Server implementation using FastMCP 2.0.

    Provides MCP tools for managing identities, entitlements, roles,
    accounts, and access requests via the Saviynt EIC REST API.
    """

    def __init__(self, config: Union[Dict, ServerConfig]):
        if isinstance(config, dict):
            self.config = ServerConfig(**config)
        else:
            self.config = config

        self.client = SaviyntAPIClient(self.config)
        self.mcp = FastMCP("Saviynt")

        self.package_definitions: Dict[str, List[str]] = {}
        self.enabled_tool_names: List[str] = []
        self.current_package_name: str = "none"
        self._load_package_config()
        self._determine_enabled_tools()

        self.tool_definitions = get_tool_definitions()
        self._register_tools()

    def _load_package_config(self):
        config_path = TOOL_PACKAGE_CONFIG_PATH
        if not os.path.isabs(config_path):
            config_path = os.path.join(os.path.dirname(__file__), "..", "..", config_path)
            config_path = os.path.abspath(config_path)
        try:
            with open(config_path, "r") as f:
                loaded = yaml.safe_load(f)
                if isinstance(loaded, dict):
                    self.package_definitions = loaded
                    logger.info(f"Loaded tool package config from {config_path}")
                else:
                    self.package_definitions = {}
        except Exception as e:
            logger.error(f"Error loading tool package config: {e}")
            self.package_definitions = {}

    def _determine_enabled_tools(self):
        requested = os.getenv("MCP_TOOL_PACKAGE", "full").strip()
        if not requested:
            self.current_package_name = "full"
        elif requested in self.package_definitions:
            self.current_package_name = requested
        else:
            self.current_package_name = "none"
            logger.warning(
                f"MCP_TOOL_PACKAGE '{requested}' not found. "
                f"Valid: {list(self.package_definitions.keys())}. Using 'none'."
            )
        self.enabled_tool_names = self.package_definitions.get(self.current_package_name, [])
        logger.info(
            f"Package '{self.current_package_name}' with {len(self.enabled_tool_names)} tools."
        )

    def _register_tools(self):
        if self.current_package_name != "none":
            @self.mcp.tool(
                name="list_tool_packages",
                description="Lists available tool packages and the currently loaded one.",
            )
            def list_tool_packages(random_string: str) -> str:
                return json.dumps({
                    "current_package": self.current_package_name,
                    "available_packages": list(self.package_definitions.keys()),
                }, indent=2)

        for tool_name in self.enabled_tool_names:
            if tool_name not in self.tool_definitions:
                logger.warning(f"Tool '{tool_name}' in package but not in definitions, skipping.")
                continue
            impl_func, params_model, description = self.tool_definitions[tool_name]
            self._register_single_tool(tool_name, description, impl_func, params_model)

        logger.info(f"Registered {len(self.enabled_tool_names)} tools with FastMCP.")

    def _register_single_tool(self, tool_name, description, impl_func, params_model):
        client = self.client

        async def tool_wrapper(**kwargs) -> str:
            try:
                params = params_model(**kwargs)
            except ValidationError as e:
                raise ValueError(f"Invalid arguments for '{tool_name}': {e}") from e
            try:
                result = impl_func(client, params)
            except Exception as e:
                raise RuntimeError(f"Error executing '{tool_name}': {e}") from e
            return serialize_tool_output(result, tool_name)

        tool_wrapper.__name__ = tool_name
        tool_wrapper.__doc__ = description

        tool_obj = FunctionTool(
            fn=tool_wrapper,
            name=tool_name,
            description=description,
            parameters=params_model.model_json_schema(),
        )
        self.mcp.add_tool(tool_obj)

    def run(self, transport: str = "stdio", host: str = "0.0.0.0", port: int = 8080):
        logger.info(f"Starting Saviynt MCP server with {transport} transport")
        if transport == "stdio":
            self.mcp.run(transport="stdio")
        else:
            self.mcp.run(transport=transport, host=host, port=port)
