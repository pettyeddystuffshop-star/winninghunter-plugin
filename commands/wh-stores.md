---
description: Find top Shopify stores in a niche via WinningHunter store explorer
argument-hint: <keyword> [country]
---
Use the winninghunter-research skill. Find Shopify stores for: $ARGUMENTS (optional trailing 2-letter country).
Prefer MCP `search_shopify_stores`; otherwise run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/wh.py" stores --search "<keyword>" [--country <CC>] --page-size 20`.
Table: store name, domain, est. 30-day revenue range (30d_rev_estimated_min–max), monthly visits and its trend from monthly_visits_historical.
