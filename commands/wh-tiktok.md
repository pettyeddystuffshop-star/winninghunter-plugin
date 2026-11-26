---
description: Find top TikTok Shop products for a keyword (e.g. /wh-tiktok magnesium US 30)
argument-hint: <keyword> [country] [period-days]
---
Use the winninghunter-research skill. Search TikTok Shop products for: $ARGUMENTS
(first word(s) = keyword; optional 2-letter country, default US; optional period in days, default 30).
Prefer the MCP tool `search_tiktok_products`; otherwise run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/wh.py" tiktok-products --name "<keyword>" --country <CC> --period <days> --limit 20`.
Show the top 10 as a table: title, price, revenue, units sold, growth, creators, WinningHunter link. Finish with 2–3 observations on which look like winners and why.
