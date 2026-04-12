"""Tests for MCP server tools using FastMCP in-memory client."""

from unittest.mock import patch

from fastmcp import Client

from mailslurp_mcp.server import mcp


MOCK_INBOX = {
    "id": "inbox-abc-123",
    "email_address": "test-abc123@mailslurp.net",
    "name": "test-inbox",
    "tags": ["e2e-test"],
}

MOCK_EMAIL = {
    "id": "email-xyz-789",
    "inbox_id": "inbox-abc-123",
    "subject": "Welcome to the platform",
    "body": "<h1>Hello</h1><p>Your account is ready.</p>",
    "from": "noreply@example.com",
    "to": ["test-abc123@mailslurp.net"],
    "created_at": "2026-03-28T10:00:00Z",
}

MOCK_EMAIL_LIST = {
    "emails": [MOCK_EMAIL],
    "total": 1,
    "page": 0,
    "size": 20,
}


class TestCreateInbox:
    async def test_create_inbox_returns_inbox(self, mock_mailslurp_client):
        mock_mailslurp_client.create_inbox.return_value = MOCK_INBOX
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("create_inbox", {"name": "test-inbox", "tags": ["e2e-test"]})
                data = result.data
                assert data["id"] == "inbox-abc-123"
                assert data["email_address"] == "test-abc123@mailslurp.net"

    async def test_create_inbox_passes_params(self, mock_mailslurp_client):
        mock_mailslurp_client.create_inbox.return_value = MOCK_INBOX
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                await c.call_tool("create_inbox", {
                    "name": "my-inbox",
                    "description": "Test inbox",
                    "tags": ["role:admin"],
                })
                mock_mailslurp_client.create_inbox.assert_called_once_with(
                    name="my-inbox", description="Test inbox", tags=["role:admin"],
                )


class TestFindInbox:
    async def test_find_inbox_returns_inbox(self, mock_mailslurp_client):
        mock_mailslurp_client.find_inbox.return_value = MOCK_INBOX
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("find_inbox", {"email_address": "test-abc123@mailslurp.net"})
                data = result.data
                assert data["id"] == "inbox-abc-123"

    async def test_find_inbox_not_found(self, mock_mailslurp_client):
        mock_mailslurp_client.find_inbox.return_value = None
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("find_inbox", {"email_address": "nonexistent@mailslurp.net"})
                assert result.data is None


class TestGetOrCreateInbox:
    async def test_get_or_create_returns_inbox(self, mock_mailslurp_client):
        mock_mailslurp_client.get_or_create_inbox.return_value = MOCK_INBOX
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("get_or_create_inbox", {"name": "test-inbox", "tags": ["e2e-test"]})
                data = result.data
                assert data["email_address"] == "test-abc123@mailslurp.net"


class TestReadEmail:
    async def test_read_email_returns_email(self, mock_mailslurp_client):
        mock_mailslurp_client.read_email.return_value = MOCK_EMAIL
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("read_email", {"inbox_id": "inbox-abc-123"})
                data = result.data
                assert data["subject"] == "Welcome to the platform"
                assert data["from"] == "noreply@example.com"

    async def test_read_email_with_timeout(self, mock_mailslurp_client):
        mock_mailslurp_client.read_email.return_value = MOCK_EMAIL
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                await c.call_tool("read_email", {"inbox_id": "inbox-abc-123", "timeout_ms": 60000})
                mock_mailslurp_client.read_email.assert_called_once_with(
                    inbox_id="inbox-abc-123", timeout_ms=60000,
                )


class TestListEmails:
    async def test_list_emails_returns_paginated(self, mock_mailslurp_client):
        mock_mailslurp_client.list_emails.return_value = MOCK_EMAIL_LIST
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("list_emails", {"inbox_id": "inbox-abc-123"})
                data = result.data
                assert data["total"] == 1
                assert len(data["emails"]) == 1

    async def test_list_emails_passes_pagination(self, mock_mailslurp_client):
        mock_mailslurp_client.list_emails.return_value = MOCK_EMAIL_LIST
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                await c.call_tool("list_emails", {"inbox_id": "inbox-abc-123", "page": 1, "size": 10})
                mock_mailslurp_client.list_emails.assert_called_once_with(
                    inbox_id="inbox-abc-123", page=1, size=10,
                )


class TestClearInbox:
    async def test_clear_inbox_succeeds(self, mock_mailslurp_client):
        mock_mailslurp_client.clear_inbox.return_value = {"status": "ok", "inbox_id": "inbox-abc-123"}
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("clear_inbox", {"inbox_id": "inbox-abc-123"})
                data = result.data
                assert data["status"] == "ok"

    async def test_clear_inbox_error_handling(self, mock_mailslurp_client):
        mock_mailslurp_client.clear_inbox.side_effect = RuntimeError("Inbox not found")
        with patch("mailslurp_mcp.server.get_client", return_value=mock_mailslurp_client):
            async with Client(mcp) as c:
                result = await c.call_tool("clear_inbox", {"inbox_id": "bad-id"})
                assert "error" in result.data
