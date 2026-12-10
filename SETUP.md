# Setup

Canonical workspace orientation, execution phases, and task acceptance criteria live in `../README.md`, `../PLAN.md`, and `../TODO.md`.

## What runs where

- `orchestra.skill` is instructions. Upload it to claude.ai (Settings, Capabilities, Skills). It calls nothing.
- `orchestra_mcp_server.py` does all the calling, and imports `orchestra_swarm.py`, which must sit in the same folder (copy both). `orchestra_swarm.py` also runs on its own to start the fleet agents of a swarm: `python orchestra_swarm.py run --plan <plan.json> --repo . --out <dir>`; it needs `claude` on the PATH and `OPENROUTER_API_KEY`. It is a local MCP server: it runs on your machine under Claude Desktop (or a local Claude Code), not inside claude.ai and not inside a cloud session.

## Install

```
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_orchestra.py
```

On Linux/macOS use `python3 -m venv .venv` and `.venv/bin/python` instead. `requirements.txt` pins `mcp` below 2. mcp 2.x renamed `FastMCP`, so an unpinned `pip install mcp` makes the server fail at import; if that happens the error says so. The test suite is offline and needs no API keys; it ignores the keys in `.env`. Its one live check runs only when `ORCHESTRA_LIVE_TESTS=1` is set in the shell.

## Keys

The server reads its keys from **its own process environment or from a `.env` file next to the script**, and from nowhere else. Claude Desktop's sign-in and its Developer Mode gateway settings are separate things and do not reach the server. A missing key shows up as `[SKIPPED] OPENROUTER_API_KEY not set` (or the `ZHIPU_` / `DEEPSEEK_` equivalent).

1. If `.env` does not already exist, copy `.env.example` to `.env` in this folder and fill it in. Never overwrite an existing credential file with the example.
2. Hosts the server calls: `openrouter.ai`, `api.deepseek.com`, `open.bigmodel.cn`. A firewall, VPN or DNS filter that blocks them blocks the models behind them.

## Register the server in Claude Desktop

In `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "orchestra": {
      "command": "python",
      "args": ["/absolute/path/to/orchestra_mcp_server.py"]
    }
  }
}
```

Keys may instead go in an `"env": { "OPENROUTER_API_KEY": "..." }` block next to `args`. Restart Claude Desktop.

## Verify

```
python orchestra_mcp_server.py --check
```

It looks up each model's real limits and makes one small real call per configured model. The expanded registry has 21 generators plus two deciders, so cost and rate-limit behavior depend on the configured providers; set a provider-side key cap first and do not rely on the retired pre-expansion cost estimate. Exit 0: something was tested and nothing failed. Exit 1: a problem, with the fix printed. Exit 2: nothing could be tested because no keys are set; that is not a pass.

## Saved results

Every generator reply is saved to `results/<task_id>/` the moment it returns, and a `started` row is logged before each call, so a run that is killed keeps what finished. Read it back with the `recover_results` tool; called with no task id it lists calls that started and never finished.

## Cloud sessions (Claude Code on the web)

A cloud session is a separate machine with its own network policy. To let it reach the models: in the environment's settings (the cloud environment menu in the session's title bar, then Edit), allow the three hosts above under Network access, and add the three keys as environment variables there. A new session picks them up. Do not paste keys into the chat.
