#!/usr/bin/env python3
"""Report recent subagents of this project and the cheapest way to continue each.

Usage: agents_status.py [--hours N] [--project-dir PATH]

Claude Code only: reads Claude Code's subagent transcripts (~/.claude/projects/<slug>/<session>/subagents/)
and prints, per agent: state, idle time, context size, and a recommendation. With no transcripts
(another host, or no workers yet) it says so and exits 0; resume from git status and progress files.
The decision rule lives in SKILL.md ("Resuming after a break"); this only measures.
"""
import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path

def cache_ttl_min():
    # subagent prompt cache TTL: 5 min by default, 1h if the user set subagentPromptCacheTtl
    try:
        s = json.loads((Path.home() / ".claude" / "settings.json").read_text())
        return 60 if s.get("subagentPromptCacheTtl") == "1h" else 5
    except (OSError, ValueError):
        return 5


CACHE_TTL_MIN = cache_ttl_min()
FRESH_THRESHOLD = 40_000   # above this, a cold resume costs more than a fresh brief


def assistants(rows):
    return [r for r in rows if r.get("type") == "assistant" and isinstance(r.get("message"), dict)]


def is_synthetic(r):
    # Claude Code writes harness notices (e.g. "You've hit your session limit") as model "<synthetic>"
    return r["message"].get("model") == "<synthetic>"


def text_of(msg):
    parts = [c.get("text", "") for c in msg.get("content", []) if isinstance(c, dict) and c.get("type") == "text"]
    return " ".join(p.strip() for p in parts if p.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--project-dir", default=str(Path.cwd()))
    args = ap.parse_args()

    slug = re.sub(r"[^A-Za-z0-9]", "-", str(Path(args.project_dir).resolve()))
    root = Path.home() / ".claude" / "projects" / slug
    cutoff = time.time() - args.hours * 3600
    if not root.is_dir():
        print(f"no Claude Code transcripts for this project ({root}). This script reads Claude Code's files only; "
              "on other hosts, resume from git status, the plan file and the progress files.")
        return
    files = [f for f in root.glob("*/subagents/agent-*.jsonl") if f.stat().st_mtime >= cutoff]
    if not files:
        print(f"no subagent transcripts in the last {args.hours:g}h under {root}")
        return

    # current session = the main transcript written most recently
    mains = sorted(root.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    current = mains[-1].stem if mains else None
    print(f"current session: {current} | subagent cache TTL: {CACHE_TTL_MIN} min")

    for f in sorted(files, key=lambda p: p.stat().st_mtime):
        session = f.parent.parent.name
        rows = []
        for line in f.open():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # transcript may be mid-write
        msgs = assistants(rows)
        real = [r for r in msgs if not is_synthetic(r)]
        if not real:
            continue
        a = real[-1]
        notice = text_of(msgs[-1]["message"]) if is_synthetic(msgs[-1]) else ""
        meta_path = f.with_suffix(".meta.json")
        meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
        u = a["message"].get("usage") or {}
        ctx = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        ts = datetime.fromisoformat(a["timestamp"].replace("Z", "+00:00")).timestamp()
        idle = (time.time() - ts) / 60
        pending_tool = any(c.get("type") == "tool_use" for c in a["message"].get("content", []) if isinstance(c, dict))
        if "limit" in notice.lower():
            state = "stopped-by-usage-limit"
        elif pending_tool or notice:
            state = "interrupted"
        else:
            state = "finished"

        if state == "finished":
            rec = "finished: use its final report; do not resume"
        elif session != current:
            rec = f"from another session: SendMessage may not reach it; use a continuation brief (context was ~{ctx // 1000}k)"
        elif idle <= CACHE_TTL_MIN:
            rec = "cache warm: SendMessage resume is cheap"
        elif ctx > FRESH_THRESHOLD:
            rec = f"cache cold: resume re-reads ~{ctx // 1000}k tokens; prefer a fresh worker with a continuation brief"
        else:
            rec = "cache cold but small context: SendMessage resume is fine"

        agent_id = f.stem.removeprefix("agent-")
        print(f"- {agent_id} | {meta.get('description', '?')} | {a['message'].get('model', '?')}")
        print(f"  state={state} idle={idle:.0f}min context={ctx // 1000}k session={session[:8]}{' (current)' if session == current else ''} worktree={meta.get('worktreePath', '-')}")
        print(f"  -> {rec}")
        last = text_of(a["message"])
        if last:
            print(f"  last words: {last[:300]}")
        if notice:
            print(f"  harness notice: {notice[:150]}")


if __name__ == "__main__":
    main()
