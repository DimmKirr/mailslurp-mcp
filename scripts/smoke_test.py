#!/usr/bin/env python3
"""
MailSlurp MCP Smoke Test

Tests real API operations: create inbox, send email, read email, list emails, clear inbox.
Requires MAILSLURP_API_KEY env var.
"""

import os
import sys
from datetime import datetime

import mailslurp_client


def env_or_die(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        print(f"FATAL: {name} is not set.")
        print(f"Get your key at https://app.mailslurp.com/developers/api-keys")
        sys.exit(1)
    return val


def print_header(title: str) -> None:
    print(f"\n{'=' * 72}")
    print(f"  {title}")
    print(f"{'=' * 72}")


def print_result(label: str, success: bool, detail: str = "") -> None:
    icon = "PASS" if success else "FAIL"
    print(f"  [{icon}] {label}")
    if detail:
        print(f"         {detail}")


def main() -> None:
    print("=" * 72)
    print("  MailSlurp MCP Smoke Test")
    print(f"  {datetime.now().isoformat()}")
    print("=" * 72)

    api_key = env_or_die("MAILSLURP_API_KEY")

    configuration = mailslurp_client.Configuration()
    configuration.api_key["x-api-key"] = api_key

    with mailslurp_client.ApiClient(configuration) as api_client:
        inbox_api = mailslurp_client.InboxControllerApi(api_client)
        wait_api = mailslurp_client.WaitForControllerApi(api_client)
        email_api = mailslurp_client.EmailControllerApi(api_client)

        inbox = None
        try:
            # Step 1: Create inbox
            print_header("Step 1: Create Inbox")
            inbox = inbox_api.create_inbox_with_options(
                mailslurp_client.CreateInboxDto(
                    name="smoke-test",
                    tags=["smoke-test"],
                )
            )
            print_result("create_inbox", True, f"id={inbox.id}, email={inbox.email_address}")

            # Step 2: Send a test email to ourselves
            print_header("Step 2: Send Test Email")
            can_send = True
            try:
                inbox_api.send_email(
                    inbox.id,
                    mailslurp_client.SendEmailOptions(
                        to=[inbox.email_address],
                        subject="Smoke test email",
                        body="This is a smoke test.",
                    ),
                )
                print_result("send_email", True, f"to={inbox.email_address}")
            except mailslurp_client.ApiException as e:
                can_send = False
                if e.status == 426:
                    print_result("send_email", False, "free tier cannot send emails (HTTP 426) -- upgrade at https://app.mailslurp.com")
                else:
                    raise

            if can_send:
                # Step 3: Wait for and read email
                print_header("Step 3: Read Email (wait_for_latest)")
                email = wait_api.wait_for_latest_email(
                    inbox_id=inbox.id, timeout=30000, unread_only=True
                )
                success = email.subject == "Smoke test email"
                print_result("read_email", success, f"subject={email.subject}")
            else:
                print_header("Step 3: Read Email (SKIPPED -- no send)")
                print_result("read_email", False, "skipped, send_email unavailable on free tier")

            # Step 4: List emails
            print_header("Step 4: List Emails")
            page = email_api.get_emails_paginated(inbox_id=[inbox.id], page=0, size=20)
            print_result("list_emails", True, f"total={page.total_elements}")

            # Step 5: Clear inbox
            print_header("Step 5: Clear Inbox")
            inbox_api.delete_all_inbox_emails(inbox.id)
            page_after = email_api.get_emails_paginated(inbox_id=[inbox.id], page=0, size=20)
            success = page_after.total_elements <= 0
            print_result("clear_inbox", success, f"total_after_clear={page_after.total_elements}")

        finally:
            # Cleanup: delete test inbox
            if inbox:
                print_header("Cleanup")
                try:
                    inbox_api.delete_inbox(inbox.id)
                    print_result("delete_inbox", True, f"id={inbox.id}")
                except Exception as e:
                    print_result("delete_inbox", False, str(e))

    print(f"\n{'=' * 72}")
    print("  Smoke test complete")
    print(f"{'=' * 72}\n")


if __name__ == "__main__":
    main()
