#!/usr/bin/env python3
"""One line per finished worker: its real size and spend, and the usage window before and after.

Claude Code only: it reads Claude Code's transcripts and the files statusline.py writes. Without them
(another host, or not enabled) it prints why on one line and exits 0.

Runs as a UserPromptSubmit hook: when the prompt is a task notification in a session that
loaded maestro, the line is printed and Claude Code adds it to the orchestrator's context,
so no tool call is spent on it. Enable in ~/.claude/settings.json (<skill-dir>: absolute path of this skill's folder) under hooks.UserPromptSubmit:
  {"hooks": [{"type": "command", "command": "python3 <skill-dir>/scripts/usage_report.py", "timeout": 10}]}
By hand: usage_report.py [--project-dir PATH] [TASK_ID ...] reports those workers of the
project's newest session; with no ids it prints the window line alone.
"""
import argparse
import json
import re
import select
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

HOME = Path.home() / ".claude"
# any install location: personal skill, symlink or plugin cache
MARKER = re.compile(r'Base directory for this skill: [^"\\\n]*/maestro(?![\w/-])')


def window_line(since=None, session=None):
    try:
        now = json.loads((HOME / "maestro-usage.json").read_text())
    except (OSError, ValueError):
        return "usage window unknown (Claude Code status line statusline.py not enabled, or not Claude Code)"
    # other sessions write the same files and may report other windows, so keep to this session's rows
    rows = []
    try:
        rows = [r for r in map(json.loads, (HOME / "maestro-usage-history.jsonl").read_text().splitlines())
                if r.get("session") == session]
    except (OSError, ValueError):
        pass
    if session and now.get("session") != session:
        if not rows:
            return "usage window unknown (no snapshot from this session yet)"
        now = rows[-1]
    before = next((r for r in reversed(rows) if since and r["at"] <= since), None)
    parts = []
    for key, label in (("five_hour", "5h"), ("seven_day", "7d")):
        w = now.get(key)
        if not w:
            continue
        b = (before or {}).get(key)
        # a different resets_at means the window rolled over, so the two values don't subtract
        pct = f"{int(b['used_percentage'])}->{int(w['used_percentage'])}%" if b and b.get("resets_at") == w.get("resets_at") else f"{int(w['used_percentage'])}%"
        reset = time.strftime("%a %H:%M" if key == "seven_day" else "%H:%M", time.localtime(w["resets_at"]))
        parts.append(f"{label} {pct} (reset {reset})")
    age = (time.time() - now.get("at", 0)) / 60 if "context_pct" in now else 0  # history rows date the change, not the render
    if age > 2:  # only as fresh as the last status-line render, so the change may be understated
        parts.append(f"snapshot {age:.0f} min old")
    return " | ".join(parts) or "usage window unknown (no rate_limits yet)"


def worker(path):
    usage, first = {}, None
    for line in path.open():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        first = first or r.get("timestamp")
        m = r.get("message")
        if r.get("type") == "assistant" and isinstance(m, dict) and m.get("usage") and m.get("model") != "<synthetic>":
            usage[m.get("id")] = m["usage"]  # one API call spans several rows; the last carries the totals
    if not usage:
        return None
    us = list(usage.values())
    g = lambda u, k: u.get(k) or 0
    ctx = g(us[-1], "input_tokens") + g(us[-1], "cache_read_input_tokens") + g(us[-1], "cache_creation_input_tokens")
    # price-weighted: cache read 0.1x, cache write 1.25x, output 5x of an input token
    spent = sum(g(u, "input_tokens") + 0.1 * g(u, "cache_read_input_tokens") + 1.25 * g(u, "cache_creation_input_tokens") + 5 * g(u, "output_tokens") for u in us)
    start = datetime.fromisoformat(first.replace("Z", "+00:00")).timestamp() if first else None
    return ctx, spent, len(us), start


def main():
    if len(sys.argv) > 1 or sys.stdin.isatty():
        ap = argparse.ArgumentParser()
        ap.add_argument("--project-dir", default=str(Path.cwd()))
        ap.add_argument("ids", nargs="*")
        args = ap.parse_args()
        slug = re.sub(r"[^A-Za-z0-9]", "-", str(Path(args.project_dir).resolve()))
        mains = sorted((HOME / "projects" / slug).glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
        if args.ids and not mains:
            print(f"no Claude Code transcripts for this project ({HOME / 'projects' / slug}): worker sizes need Claude Code")
        if not args.ids or not mains:
            print(window_line())
            return
        ids, transcript = args.ids, mains[-1]
    else:
        # a hook's stdin arrives at once; a shell with an open, silent stdin must not hang
        raw = sys.stdin.read() if select.select([sys.stdin], [], [], 1)[0] else ""
        if not raw.strip():
            print(window_line())
            return
        d = json.loads(raw)
        ids = re.findall(r"<task-id>(\w+)</task-id>", d.get("prompt") or "")
        transcript = Path(d.get("transcript_path") or "")
        if not ids or not transcript.is_file() or not MARKER.search(transcript.read_text(errors="ignore")):
            return
    out, since = [], None
    for i in dict.fromkeys(ids):
        f = transcript.with_suffix("") / "subagents" / f"agent-{i}.jsonl"
        w = worker(f) if f.is_file() else None
        if not w:
            continue
        ctx, spent, calls, start = w
        meta = f.with_suffix(".meta.json")
        desc = json.loads(meta.read_text()).get("description", i) if meta.exists() else i
        since = min(filter(None, (since, start)), default=None)
        out.append(f'"{desc}" actual {ctx // 1000}k context, {calls} calls, ~{spent / 1000:.0f}k weighted spend')
    if out:
        print("[maestro] " + "; ".join(out) + " | " + window_line(since, transcript.stem)
              + " | Log est vs actual and the window in the plan file; correct the remaining estimates.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()  # stderr with exit 0 is not injected, so a failure never reaches the prompt
