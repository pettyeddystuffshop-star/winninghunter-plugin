---
description: Find winning Meta (Facebook/Instagram) ads for a keyword
argument-hint: <keyword> [country]
---
Use the winninghunter-research skill. Find winning Meta ads for: $ARGUMENTS (optional trailing 2-letter country, default US).
Prefer MCP `search_facebook_ads` or `find_winning_products`; otherwise run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/wh.py" meta-ads --keyword "<keyword>" --countries <CC> --sorting reach --limit 20`.
Table: page name, ad copy (first 80 chars), days running, active ads on page, adscore, est. ad spend, store URL. If you get a 403, explain that ads require the WinningHunter Standard plan.
