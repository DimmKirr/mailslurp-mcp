"""Shared test fixtures for mailslurp-mcp tests."""

import pytest
from unittest.mock import AsyncMock


@pytest.fixture
def mock_mailslurp_client():
    """Pre-configured mock MailSlurpClient for server tests."""
    mock = AsyncMock()
    mock.create_inbox = AsyncMock()
    mock.find_inbox = AsyncMock()
    mock.get_or_create_inbox = AsyncMock()
    mock.read_email = AsyncMock()
    mock.list_emails = AsyncMock()
    mock.clear_inbox = AsyncMock()
    return mock
