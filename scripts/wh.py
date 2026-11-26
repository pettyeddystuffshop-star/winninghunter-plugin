#!/usr/bin/env python3
"""WinningHunter REST CLI (stdlib only).

Usage:
  wh.py credits
  wh.py tiktok-products  [--name Q] [--country US] [--period 30] [--limit 20] [--sort revenue] [--after CURSOR] [--param k=v ...]
  wh.py tiktok-shops     [--name Q] [...same...]
  wh.py tiktok-creators  [--name Q] [...same...]
  wh.py tiktok-videos    [--name Q] [...same...]
  wh.py meta-ads         [--keyword Q] [--countries US] [--sorting reach] [--limit 20] [--scroll TOKEN] [--param k=v ...]
  wh.py pinterest-ads    [--keyword Q] [--param k=v ...]
  wh.py stores           [--search Q] [--country US] [--sort revenue_30d] [--page-size 20] [--page 1]
  wh.py stores-by-image  --image-url URL [--country US]
  wh.py brands
  wh.py raw METHOD /api/v1/PATH [--param k=v ...] [--json '{...}']

Auth: uses the key saved in the plugin settings (CLAUDE_PLUGIN_OPTION_API_KEY),
or WH_API_KEY, and sends it as X-API-Key.
Every call costs 1 programmatic credit (including `credits`). 60 req/min.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("WH_BASE_URL", "https://app.winninghunter.com").rstrip("/")
MAX_RETRIES = 4


def die(msg, code=1):
    print(json.dumps({"success": False, "error": msg}), file=sys.stderr)
    sys.exit(code)


def request(method, path, params=None, body=None):
    # Key saved when the plugin was enabled (Claude Code exposes it as
    # CLAUDE_PLUGIN_OPTION_API_KEY), else the WH_API_KEY environment variable.
    key = (os.environ.get("CLAUDE_PLUGIN_OPTION_API_KEY") or os.environ.get("WH_API_KEY") or "").strip()
    if not key:
        die("No WinningHunter API key. Enter it when enabling the plugin, or set WH_API_KEY. Get a key at https://app.winninghunter.com/api")
    if not path.startswith("/api/"):
        die("Path must start with /api/ (use /api/v1/...)")

    params = {k: v for k, v in (params or {}).items() if v not in (None, "")}
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = None
    headers = {"X-API-Key": key, "Accept": "application/json", "User-Agent": "winninghunter-claude-plugin/1.0"}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"

    delay = 2.0
    for attempt in range(MAX_RETRIES + 1):
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                payload = json.loads(raw)
            except ValueError:
                payload = {"success": False, "error": raw[:500]}
            # 429 with a `credits` object = monthly pool exhausted: retrying won't help.
            if e.code == 429 and "credits" not in payload and attempt < MAX_RETRIES:
                time.sleep(delay)
                delay = min(delay * 2, 30)
                continue
            payload.setdefault("http_status", e.code)
            print(json.dumps(payload, indent=2), file=sys.stderr)
            sys.exit(2)
        except urllib.error.URLError as e:
            if attempt < MAX_RETRIES:
                time.sleep(delay)
                delay = min(delay * 2, 30)
                continue
            die(f"Network error: {e.reason}")


def kv(pairs):
    out = {}
    for p in pairs or []:
        if "=" not in p:
            die(f"--param expects key=value, got {p!r}")
        k, v = p.split("=", 1)
        out[k] = v
    return out


def main():
    ap = argparse.ArgumentParser(description="WinningHunter REST CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("credits")
    sub.add_parser("brands")

    for name in ("tiktok-products", "tiktok-shops", "tiktok-creators", "tiktok-videos"):
        s = sub.add_parser(name)
        s.add_argument("--name")
        s.add_argument("--country", default="US")
        s.add_argument("--period", default="30")
        s.add_argument("--limit", type=int, default=20)
        s.add_argument("--page", type=int, default=1)
        s.add_argument("--sort")
        s.add_argument("--order", default="desc")
        s.add_argument("--after")
        s.add_argument("--param", action="append")

    for name in ("meta-ads", "pinterest-ads"):
        s = sub.add_parser(name)
        s.add_argument("--keyword")
        s.add_argument("--countries")
        s.add_argument("--sorting")
        s.add_argument("--limit", type=int, default=20)
        s.add_argument("--scroll")
        s.add_argument("--param", action="append")

    s = sub.add_parser("stores")
    s.add_argument("--search")
    s.add_argument("--country")
    s.add_argument("--sort", default="revenue_30d")
    s.add_argument("--direction", default="desc")
    s.add_argument("--page", type=int, default=1)
    s.add_argument("--page-size", type=int, default=20)

    s = sub.add_parser("stores-by-image")
    s.add_argument("--image-url", required=True)
    s.add_argument("--country")

    s = sub.add_parser("raw")
    s.add_argument("method", choices=["GET", "POST"])
    s.add_argument("path")
    s.add_argument("--param", action="append")
    s.add_argument("--json")

    a = ap.parse_args()

    if a.cmd == "credits":
        res = request("GET", "/api/v1/credits")
    elif a.cmd == "brands":
        res = request("GET", "/api/v1/brands")
    elif a.cmd.startswith("tiktok-"):
        entity = a.cmd.split("-", 1)[1]
        p = {"name": a.name, "country": a.country, "period": a.period, "limit": a.limit,
             "page": a.page, "sort": a.sort, "order": a.order, "after": a.after}
        p.update(kv(a.param))
        res = request("GET", f"/api/v1/tiktok-shop/{entity}/explore", p)
    elif a.cmd in ("meta-ads", "pinterest-ads"):
        path = "/api/v1/adlibrary" if a.cmd == "meta-ads" else "/api/v1/pinterest-ads"
        p = {"keyword": a.keyword, "countries": a.countries, "sorting": a.sorting,
             "limit": a.limit, "scroll": a.scroll}
        p.update(kv(a.param))
        res = request("GET", path, p)
    elif a.cmd == "stores":
        body = {"search": a.search, "country": a.country, "sortingKey": a.sort,
                "sortingDirection": a.direction, "page": a.page, "pageSize": a.page_size}
        res = request("POST", "/api/v1/store-explorer", body={k: v for k, v in body.items() if v not in (None, "")})
    elif a.cmd == "stores-by-image":
        body = {"image_url": a.image_url}
        if a.country:
            body["country"] = a.country
        res = request("POST", "/api/v1/store-explorer/visual-search", body=body)
    elif a.cmd == "raw":
        body = json.loads(a.json) if a.json else None
        res = request(a.method, a.path, kv(a.param), body)

    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
