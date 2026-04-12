"""FastMCP server exposing MailSlurp tools."""

import os
import sys
import logging
from typing import Any

from fastmcp import FastMCP

from mailslurp_mcp.client import MailSlurpClient

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s", stream=sys.stderr)

mcp = FastMCP(
    "MailSlurp MCP Server",
    instructions="Create and manage disposable email inboxes, send and read emails via MailSlurp",
)

_client: MailSlurpClient | None = None


def get_client() -> MailSlurpClient:
    global _client
    if _client is None:
        api_key = os.environ.get("MAILSLURP_API_KEY")
        if not api_key:
            raise RuntimeError(
                "MAILSLURP_API_KEY is not set. "
                "Get your key at https://app.mailslurp.com/developers/api-keys"
            )
        _client = MailSlurpClient(api_key=api_key)
    return _client


@mcp.tool(description="Create a new email inbox. Returns inbox ID and email address.")
async def create_inbox(
    name: str | None = None,
    description: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Create a new disposable email inbox.

    Args:
        name: Optional inbox name for identification.
        description: Optional description.
        tags: Optional tags for categorization (e.g., ["role:admin", "e2e-test"]).
    """
    try:
        client = get_client()
        return await client.create_inbox(name=name, description=description, tags=tags)
    except Exception as e:
        log.exception("create_inbox failed")
        return {"error": str(e)}


@mcp.tool(description="Find an existing inbox by its email address.")
async def find_inbox(email_address: str) -> dict[str, Any] | None:
    """Find an inbox by email address.

    Args:
        email_address: The full email address to search for.
    """
    try:
        client = get_client()
        return await client.find_inbox(email_address=email_address)
    except Exception as e:
        log.exception("find_inbox failed")
        return {"error": str(e)}


@mcp.tool(description="Find an existing inbox by name, or create a new one if not found.")
async def get_or_create_inbox(
    name: str,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Find or create an inbox by name.

    Args:
        name: Inbox name to search for or create.
        tags: Tags to apply if creating a new inbox.
    """
    try:
        client = get_client()
        return await client.get_or_create_inbox(name=name, tags=tags)
    except Exception as e:
        log.exception("get_or_create_inbox failed")
        return {"error": str(e)}


@mcp.tool(description="Wait for and read the latest unread email in an inbox.")
async def read_email(
    inbox_id: str,
    timeout_ms: int = 30000,
) -> dict[str, Any]:
    """Wait for and read the latest email.

    Args:
        inbox_id: The inbox ID to read from.
        timeout_ms: Max time to wait for an email in milliseconds (default: 30000).
    """
    try:
        client = get_client()
        return await client.read_email(inbox_id=inbox_id, timeout_ms=timeout_ms)
    except Exception as e:
        log.exception("read_email failed")
        return {"error": str(e)}


@mcp.tool(description="List emails in an inbox with pagination.")
async def list_emails(
    inbox_id: str,
    page: int = 0,
    size: int = 20,
) -> dict[str, Any]:
    """List emails in an inbox.

    Args:
        inbox_id: The inbox ID.
        page: Page number (0-indexed).
        size: Number of emails per page.
    """
    try:
        client = get_client()
        return await client.list_emails(inbox_id=inbox_id, page=page, size=size)
    except Exception as e:
        log.exception("list_emails failed")
        return {"error": str(e)}


@mcp.tool(description="Delete all emails in an inbox.")
async def clear_inbox(inbox_id: str) -> dict[str, Any]:
    """Clear all emails from an inbox.

    Args:
        inbox_id: The inbox ID to clear.
    """
    try:
        client = get_client()
        return await client.clear_inbox(inbox_id=inbox_id)
    except Exception as e:
        log.exception("clear_inbox failed")
        return {"error": str(e)}


def start_server(mode: str = "stdio", host: str = "0.0.0.0", port: int = 8000):
    import asyncio

    if mode == "stdio":
        log.info("Starting stdio mode")
        asyncio.run(mcp.run_stdio_async())
    else:
        log.info("Starting HTTP mode on %s:%d", host, port)
        asyncio.run(mcp.run_http_async(host=host, port=port))
