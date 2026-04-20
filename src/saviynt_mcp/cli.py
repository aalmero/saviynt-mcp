"""
Command-line interface for the Saviynt MCP server.
"""

import argparse
import logging
import os
import sys

from dotenv import load_dotenv

from saviynt_mcp.server import SaviyntMCP
from saviynt_mcp.utils.config import ServerConfig

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="Saviynt MCP Server")
    parser.add_argument(
        "--url", help="Saviynt EIC instance URL",
        default=os.environ.get("SAVIYNT_URL"),
    )
    parser.add_argument(
        "--username", help="Saviynt service account username",
        default=os.environ.get("SAVIYNT_USERNAME"),
    )
    parser.add_argument(
        "--password", help="Saviynt service account password",
        default=os.environ.get("SAVIYNT_PASSWORD"),
    )
    parser.add_argument(
        "--transport", choices=["stdio", "sse", "streamable-http"],
        default=os.environ.get("MCP_TRANSPORT", "stdio"),
    )
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--debug", action="store_true")
    return parser.parse_args()


def main():
    load_dotenv()

    try:
        args = parse_args()
        if args.debug:
            logging.getLogger().setLevel(logging.DEBUG)

        if not args.url:
            logger.error("Saviynt URL is required (--url or SAVIYNT_URL)")
            sys.exit(1)
        if not args.username or not args.password:
            logger.error("Saviynt credentials required (--username/--password or env vars)")
            sys.exit(1)

        config = ServerConfig(
            url=args.url,
            username=args.username,
            password=args.password,
            debug=args.debug,
        )

        logger.info(f"Starting Saviynt MCP server for {config.url}")
        server = SaviyntMCP(config)
        server.run(transport=args.transport, host=args.host, port=args.port)

    except Exception as e:
        logger.exception(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
