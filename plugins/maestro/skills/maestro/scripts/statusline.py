#!/usr/bin/env python3
"""Status line that also saves plan-usage numbers where maestro can read them. Claude Code only.

Enable in ~/.claude/settings.json (<skill-dir>: absolute path of this skill's folder):
  "statusLine": {"type": "command", "command": "python3 <skill-dir>/scripts/statusline.py"}
Writes ~/.claude/maestro-usage.json and appends changes to maestro-usage-history.jsonl. rate_limits exists only for Pro/Max subscribers,
after the session's first response. Run without Claude Code's status-line JSON on stdin, it prints
this help and exits 0.
"""
import json
import os
import sys
import time
from pathlib import Path

try:
    d = json.loads(sys.stdin.read()) if not sys.stdin.isatty() else None
except ValueError:
    d = None
if not isinstance(d, dict):
    print(__doc__.strip())
    sys.exit(0)
rl = d.get("rate_limits") or {}
ctx = (d.get("context_window") or {}).get("used_percentage")
snap = {"at": int(time.time()), "session": d.get("session_id"), "five_hour": rl.get("five_hour"), "seven_day": rl.get("seven_day"),
        "context_pct": ctx, "model": (d.get("model") or {}).get("display_name")}
out = Path.home() / ".claude" / "maestro-usage.json"
out.parent.mkdir(exist_ok=True)
tmp = out.with_suffix(".tmp")
tmp.write_text(json.dumps(snap))
os.replace(tmp, out)

# history: one line per change of either window, so usage_report.py can diff a worker's start and end.
# Rows carry the session, because sessions on other models report different windows into the same files.
hist = out.with_name("maestro-usage-history.jsonl")
lines = hist.read_text().splitlines()[-999:] if hist.exists() else []
row = {k: snap[k] for k in ("at", "session", "five_hour", "seven_day")}
last = next((r for r in map(json.loads, reversed(lines)) if r.get("session") == snap["session"]), {})
if rl and (last.get("five_hour"), last.get("seven_day")) != (row["five_hour"], row["seven_day"]):
    lines.append(json.dumps(row))
    htmp = hist.with_suffix(".tmp")
    htmp.write_text("\n".join(lines) + "\n")
    os.replace(htmp, hist)

parts = [snap["model"] or "?", f"ctx {int(ctx or 0)}%"]
for key, label in (("five_hour", "5h"), ("seven_day", "7d")):
    w = rl.get(key)
    if w:
        parts.append(f"{label} {int(w['used_percentage'])}% (reset {time.strftime('%H:%M', time.localtime(w['resets_at']))})")
print(" · ".join(parts))
