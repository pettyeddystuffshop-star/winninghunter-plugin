---
description: Show remaining WinningHunter API credits (costs 1 credit)
allowed-tools: Bash(python3:*)
---
Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/wh.py" credits` and report used / limit / remaining / add-on / total remaining in one short line. If it fails with 401, tell the user to set `WH_API_KEY` (key from https://app.winninghunter.com/api).
