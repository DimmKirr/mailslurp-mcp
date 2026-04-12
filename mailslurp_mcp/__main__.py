#!/usr/bin/env python3
"""Entry point for the MailSlurp MCP server."""

import argparse
import os
import sys


def parse_args():
    parser = argparse.ArgumentParser(description="MailSlurp MCP Server")
    parser.add_argument("--mode", choices=["stdio", "http"], default="stdio", help="Server mode (default: stdio)")
    parser.add_argument("--host", default="0.0.0.0", help="HTTP host (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="HTTP port (default: 8000)")
    return parser.parse_args()


def main():
    args = parse_args()

    required = ["MAILSLURP_API_KEY"]
    missing = [v for v in required if not os.environ.get(v)]
    if missing:
        sys.stderr.write(
            "\nMISSING: MAILSLURP_API_KEY environment variable is not set.\n\n"
            "To get your API key:\n"
            "  1. Go to https://app.mailslurp.com/developers/api-keys\n"
            "  2. Create a new API key (free tier: 100 inboxes/month)\n"
            "  3. Export it:  export MAILSLURP_API_KEY=your-key-here\n\n"
        )
        sys.exit(1)

    from mailslurp_mcp.server import start_server

    sys.stderr.write(f"Starting MailSlurp MCP server in {args.mode} mode\n")
    start_server(mode=args.mode, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
