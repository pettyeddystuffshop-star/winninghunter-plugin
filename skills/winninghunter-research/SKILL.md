---
name: winninghunter-research
description: Research winning e-commerce products, ads, TikTok Shop products/shops/creators, Shopify stores, tracked brands and Exploding Topics with the WinningHunter API. Use when the user asks to find winning or trending products, spy on competitor ads, look up TikTok Shop sales, find Shopify stores in a niche, or check WinningHunter credits.
---

# WinningHunter research

Two ways to reach WinningHunter. Prefer the MCP tools; fall back to the REST CLI.

## 1. MCP tools (preferred)

The plugin registers the `winninghunter` MCP server (`https://app.winninghunter.com/mcp`, header `X-API-Key: $WH_API_KEY`). Its tools appear as `mcp__winninghunter__<tool>` (the exact prefix depends on how the plugin's server is namespaced — list tools if unsure). Main tools:

| Goal | Tool |
|---|---|
| Winning products from ads | `find_winning_products` |
| Meta / TikTok / Pinterest / Google ads | `search_facebook_ads`, `search_tiktok_ads`, `search_pinterest_ads`, `search_google_ads` |
| TikTok Shop | `search_tiktok_products`, `search_tiktok_shops`, `search_tiktok_creators`, `search_tiktok_videos`, `get_tiktok_product`, `get_tiktok_trending_products`, `count_tiktok_entities` |
| Shopify stores | `search_shopify_stores`, `get_store_details`, `get_store_top_ads`, `find_similar_stores_by_image`, `list_shopify_store_filter_options` |
| Brands | `list_tracked_brands`, `analyze_tracked_brand`, `track_brand` (write) |
| Trends | `search_exploding_topics`, `get_exploding_topic_detail` |
| Landers / transcripts | `search_landers`, `get_ad_transcript` |

`track_brand` and `track_store` change the user's WinningHunter trackers — only call them when the user asked.

## 2. REST CLI (fallback / scripting)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/wh.py" <command> [options]
```

| Command | Endpoint |
|---|---|
| `credits` | `GET /api/v1/credits` |
| `tiktok-products --name "magnesium" --period 30` | `GET /api/v1/tiktok-shop/products/explore` |
| `tiktok-shops` / `tiktok-creators` / `tiktok-videos` | `.../{entity}/explore` |
| `meta-ads --keyword skincare --countries US --sorting reach` | `GET /api/v1/adlibrary` (Standard plan) |
| `pinterest-ads --keyword ...` | `GET /api/v1/pinterest-ads` |
| `stores --search skincare --country US` | `POST /api/v1/store-explorer` |
| `stores-by-image --image-url URL` | `POST /api/v1/store-explorer/visual-search` |
| `brands` | `GET /api/v1/brands` |
| `raw GET /api/v1/... --param k=v` / `raw POST ... --json '{}'` | any documented `/api/v1` route |

Extra filters: `--param min_revenue=10000 --param category_ids=...` (TikTok Shop), `--param min_days_running=14` (Meta ads).

## Rules that matter

- **Every call costs 1 credit**, including `credits` itself. Don't probe the balance before every call; prefer one well-filtered search over many narrow ones. Basic plan = 100 credits/month, Standard+ = 20,000.
- **Pagination**: TikTok Shop uses `meta.next_cursor` → pass as `--after`. Ads use an opaque `scroll` token → pass back with *identical* filters; stop when it's null. Store explorer uses `page`/`pageSize`.
- **429 handling**: rate limit (60/min REST, 300/min MCP) is retried by the CLI with backoff. A 429 whose body contains `credits` means the monthly pool is exhausted — stop and tell the user (it includes a purchase URL).
- **403** = plan too low (ads need Standard). **401** = key missing/invalid/regenerated.
- Meta ad `countries` only accepts ad-targeting markets; for stores based in MX/CO/CL/AR/PE use `--param store_based_in=MX`.
- Field names are as returned: `productid`, `pageName`, `daysrunning`, `urlStore`, `adscore`; store rows use `30d_rev_estimated_min/max` and `monthly_visits_historical`. Don't invent fields.
- `credits_remaining` in TikTok Shop responses is the TikTok search quota, not the API credit pool.

## Presenting results

Summarize as a compact table (name, price, revenue/sales or ad spend, days running, link). Include `winninghunter_product_url` / `urlStore` links. Call out signals: growing active-ad counts (`total_active_ads_on_page_growth_*`), rising `monthly_visits_historical`, positive `sales_growth_rate`.
