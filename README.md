# MailSlurp MCP Server

An [MCP](https://modelcontextprotocol.io/) server that gives AI assistants access to disposable email inboxes via [MailSlurp](https://www.mailslurp.com/).

Create inboxes, read emails, and manage email workflows programmatically through Claude Code or any MCP client.

## Quick Start

### 1. Get your API key

1. Go to [https://app.mailslurp.com/developers/api-keys](https://app.mailslurp.com/developers/api-keys)
2. Create a free account (100 inboxes/month on free tier)
3. Create a new API key

### 2. Configure Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mailslurp": {
      "command": "mailslurp-mcp",
      "env": {
        "MAILSLURP_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

### 3. Install

```bash
# From source
git clone https://github.com/DimmKirr/mailslurp-mcp.git && cd mailslurp-mcp
uv sync
export MAILSLURP_API_KEY=your-api-key-here
uv run mailslurp-mcp

# Docker (HTTP mode)
docker compose up -d  # set MAILSLURP_API_KEY in .env
```

### Nix (home-manager)

See [`nix/mailslurp-mcp.nix`](nix/mailslurp-mcp.nix) for a home-manager module using `devcell.managedMcp`.

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `MAILSLURP_API_KEY` | Your MailSlurp API key ([get one here](https://app.mailslurp.com/developers/api-keys)) | Yes |

## Tools

| Tool | Description |
|------|-------------|
| `create_inbox` | Create a new email inbox with optional name, description, and tags |
| `find_inbox` | Find an existing inbox by email address |
| `get_or_create_inbox` | Find an inbox by name, or create one if it doesn't exist |
| `read_email` | Wait for and read the latest unread email in an inbox (param: `timeout_ms`, default 30000) |
| `list_emails` | List emails in an inbox with pagination |
| `clear_inbox` | Delete all emails in an inbox |

## Development

```bash
uv sync --dev
uv run --dev pytest tests/ -v        # 11 unit tests
python scripts/smoke_test.py         # real API smoke test (needs MAILSLURP_API_KEY)
uv run --dev ruff check .
uv run --dev black .
```

## License

MIT
