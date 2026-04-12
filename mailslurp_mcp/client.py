"""MailSlurp API client wrapping the official SDK."""

from typing import Any

import mailslurp_client


class MailSlurpClient:
    """Thin async-friendly wrapper around the mailslurp-client SDK."""

    def __init__(self, api_key: str):
        self._configuration = mailslurp_client.Configuration()
        self._configuration.api_key["x-api-key"] = api_key

    def _api_client(self) -> mailslurp_client.ApiClient:
        return mailslurp_client.ApiClient(self._configuration)

    async def create_inbox(
        self, name: str | None = None, description: str | None = None, tags: list[str] | None = None,
    ) -> dict[str, Any]:
        with self._api_client() as api_client:
            inbox_api = mailslurp_client.InboxControllerApi(api_client)
            opts = mailslurp_client.CreateInboxDto(
                name=name,
                description=description,
                tags=tags or [],
            )
            inbox = inbox_api.create_inbox_with_options(opts)
            return {
                "id": inbox.id,
                "email_address": inbox.email_address,
                "name": inbox.name,
                "tags": inbox.tags or [],
            }

    async def find_inbox(self, email_address: str) -> dict[str, Any] | None:
        with self._api_client() as api_client:
            inbox_api = mailslurp_client.InboxControllerApi(api_client)
            try:
                result = inbox_api.get_inbox_by_email_address(email_address)
                if not result or not result.inbox_id:
                    return None
                inbox = inbox_api.get_inbox(result.inbox_id)
                return {
                    "id": inbox.id,
                    "email_address": inbox.email_address,
                    "name": inbox.name,
                    "tags": inbox.tags or [],
                }
            except mailslurp_client.ApiException:
                return None

    async def get_or_create_inbox(
        self, name: str, tags: list[str] | None = None,
    ) -> dict[str, Any]:
        with self._api_client() as api_client:
            inbox_api = mailslurp_client.InboxControllerApi(api_client)
            # Search existing inboxes by name
            all_inboxes = inbox_api.get_all_inboxes(page=0, size=100, search=name)
            for inbox in (all_inboxes.content or []):
                if inbox.name == name:
                    return {
                        "id": inbox.id,
                        "email_address": inbox.email_address,
                        "name": inbox.name,
                        "tags": inbox.tags or [],
                    }
            # Not found — create new
            opts = mailslurp_client.CreateInboxDto(name=name, tags=tags or [])
            inbox = inbox_api.create_inbox_with_options(opts)
            return {
                "id": inbox.id,
                "email_address": inbox.email_address,
                "name": inbox.name,
                "tags": inbox.tags or [],
            }

    async def read_email(self, inbox_id: str, timeout_ms: int = 30000) -> dict[str, Any]:
        with self._api_client() as api_client:
            wait_api = mailslurp_client.WaitForControllerApi(api_client)
            email = wait_api.wait_for_latest_email(
                inbox_id=inbox_id, timeout=timeout_ms, unread_only=True,
            )
            return {
                "id": email.id,
                "inbox_id": inbox_id,
                "subject": email.subject,
                "body": email.body,
                "from": email._from,
                "to": email.to,
                "created_at": str(email.created_at) if email.created_at else None,
            }

    async def list_emails(
        self, inbox_id: str, page: int = 0, size: int = 20,
    ) -> dict[str, Any]:
        with self._api_client() as api_client:
            email_api = mailslurp_client.EmailControllerApi(api_client)
            result = email_api.get_emails_paginated(
                inbox_id=[inbox_id], page=page, size=size,
            )
            emails = []
            for e in (result.content or []):
                emails.append({
                    "id": e.id,
                    "subject": e.subject,
                    "from": e._from if hasattr(e, "_from") else getattr(e, "from", None),
                    "to": e.to,
                    "created_at": str(e.created_at) if e.created_at else None,
                })
            return {
                "emails": emails,
                "total": result.total_elements,
                "page": result.number,
                "size": result.size,
            }

    async def clear_inbox(self, inbox_id: str) -> dict[str, Any]:
        with self._api_client() as api_client:
            inbox_api = mailslurp_client.InboxControllerApi(api_client)
            inbox_api.delete_all_inbox_emails(inbox_id)
            return {"status": "ok", "inbox_id": inbox_id}
