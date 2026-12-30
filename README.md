# Vendor Due Diligence MCP

 MCP server (`vendor_due_diligence_mcp.py`) for looking up company filings and contract records in one place.

## What It Does
- Pulls public company filings with built-in request limits so it does not overload the source
- Pauses failing data sources automatically until they recover
- Keeps a ready-to-use local database of sample contracts
- Blocks access by default unless a user has permission

## Setup
Install the required tools:

```bash
uv pip install "mcp[cli]" httpx pydantic