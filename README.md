# WinningHunter plugin for Claude Code

Adds WinningHunter product research to Claude Code:

- **MCP server** `winninghunter` → `https://app.winninghunter.com/mcp` (40-ish tools: TikTok Shop, Meta/TikTok/Pinterest/Google ads, Shopify stores, brands, Exploding Topics).
- **REST CLI** `scripts/wh.py` (Python 3 stdlib, no deps) for `/api/v1/*` with retry/backoff on rate limits.
- **Skill** `winninghunter-research` — tells Claude which tool/endpoint to use, pagination, credit and error rules.
- **Commands** `/wh-credits`, `/wh-tiktok`, `/wh-ads`, `/wh-stores`.

## Requirements

- WinningHunter **Basic** plan or higher (ads endpoints need **Standard**).
- An API key from https://app.winninghunter.com/api (shown once; regenerating invalidates the old key).

## Install

```bash
claude plugin marketplace add /path/to/winninghunter-plugin
```

```bash
claude plugin install winninghunter@winninghunter-marketplace
```

Claude Code asks for your **WinningHunter API key** when the plugin is enabled and stores it securely (system keychain). It is used for both the MCP server and the CLI. As an alternative you can set `export WH_API_KEY="wh_..."`, which the CLI also reads.

Or for a one-off session: `claude --plugin-dir /path/to/winninghunter-plugin`.

Check: run `/mcp` (should list `winninghunter` as connected) and `/wh-credits`.

## CLI examples

```bash
python3 scripts/wh.py credits
python3 scripts/wh.py tiktok-products --name "magnesium" --period 30 --limit 10
python3 scripts/wh.py meta-ads --keyword skincare --countries US --sorting reach
python3 scripts/wh.py stores --search "pet supplies" --country US
python3 scripts/wh.py raw GET /api/v1/tiktok-shop/trending --param limit=10
```

## Costs & limits

1 credit per call (the `credits` probe included). Basic: 100/month, Standard+: 20,000/month. 60 REST req/min, 300 MCP calls/min. A 429 containing a `credits` object means the monthly pool is exhausted — the CLI stops instead of retrying.
