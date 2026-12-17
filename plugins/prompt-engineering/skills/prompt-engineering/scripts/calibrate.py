#!/usr/bin/env python3
"""Measure the token constants a brief's budget needs, from this project's Claude Code transcripts.

Usage: calibrate.py [--project-dir PATH] [--last N] [--record]

Prints:
- floor: context before the first tool call (system prompt, tools, skill listing, CLAUDE.md, memory)
- per call: context growth of a tool call whose result is tiny (hooks, reminders, thinking, envelope)
- chars/token: tool-result characters per token of growth, after the per-call part
- briefs: token caps written in subagent briefs against the context the agent reached
--record appends the numbers, dated and tagged with the project, to calibration-log.jsonl next to
this skill, so estimates can draw on more than one project and drift shows over time.
Context = input + cache read + cache creation tokens of an API call. Defaults when nothing is found:
floor ~70k subagent / ~100k main, ~0.7k per call, 2.3 chars/token.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path
from statistics import median


def calls(path):
    """Yield (context, result_chars, user_chars) per API call; result/user = what arrived since the previous call."""
    seen, res, user = set(), 0, 0
    for line in open(path, errors="replace"):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        msg = o.get("message") if isinstance(o.get("message"), dict) else {}
        if o.get("type") == "assistant":
            if msg.get("id") in seen or msg.get("model") == "<synthetic>":
                continue
            seen.add(msg.get("id"))
            u = msg.get("usage") or {}
            ctx = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            if ctx:
                yield ctx, res, user
            res = user = 0
        elif o.get("type") == "user":
            c = msg.get("content")
            if isinstance(c, str):
                user += len(c)
                continue
            for x in c or []:
                if not isinstance(x, dict):
                    continue
                if x.get("type") == "tool_result":
                    r = x.get("content")
                    res += len(r) if isinstance(r, str) else sum(len(y.get("text", "")) for y in r or [] if isinstance(y, dict))
                elif x.get("type") == "text":
                    user += len(x["text"])


def first_prompt(path):
    for line in open(path, errors="replace"):
        o = json.loads(line)
        if o.get("type") == "user":
            c = o["message"]["content"]
            return c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-dir", default=str(Path.cwd()))
    ap.add_argument("--last", type=int, default=60, help="most recent transcripts to read")
    ap.add_argument("--record", action="store_true", help="append the results to calibration-log.jsonl")
    args = ap.parse_args()
    root = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(Path(args.project_dir).resolve()))
    files = sorted(list(root.glob("*.jsonl")) + list(root.glob("*/subagents/*.jsonl")), key=lambda p: p.stat().st_mtime)[-args.last:]
    if not files:
        print(f"no Claude Code transcripts under {root} (other agents keep none there); "
              "use calibration-log.jsonl or the defaults in this script's docstring")
        return

    floor = {"subagent": [], "main": []}
    tax, ratio, briefs = [], [], []
    for f in files:
        kind = "subagent" if "subagents" in f.parts else "main"
        cs = list(calls(f))
        if not cs:
            continue
        floor[kind].append(cs[0][0])
        steps = [(b[0] - a[0], b[1]) for a, b in zip(cs, cs[1:]) if b[2] == 0 and b[0] > a[0]]
        tax += [d for d, r in steps if r < 500]
        ratio += [(d, r) for d, r in steps if r >= 4000]
        if kind == "subagent":
            m = re.search(r"(\d+)\s?k tokens", first_prompt(f))
            if m:
                briefs.append((int(m.group(1)), max(c for c, _, _ in cs) // 1000))

    per_call = median(tax) if tax else 600
    rec = {"date": date.today().isoformat(), "project": Path(args.project_dir).resolve().name,
           "transcripts": len(files), "per_call": round(per_call), "per_call_n": len(tax)}
    cpt = [r / (d - per_call) for d, r in ratio if d > per_call]
    for kind, v in floor.items():
        if v:
            v.sort()
            rec[f"floor_{kind}"], rec[f"floor_{kind}_n"] = round(median(v)), len(v)
            print(f"floor {kind:8}: median {median(v) / 1000:.0f}k (range {v[0] // 1000}-{v[-1] // 1000}k, n={len(v)})")
    print(f"per call      : ~{per_call / 1000:.2f}k tokens on top of the result (n={len(tax)})")
    if cpt:
        rec["chars_per_token"] = round(median(cpt), 2)
        print(f"chars/token   : {median(cpt):.2f} (n={len(cpt)})")
    if briefs:
        over = [peak / cap for cap, peak in briefs]
        rec["cap_overshoot_median"], rec["caps_n"] = round(median(over), 2), len(briefs)
        print(f"briefs        : {len(briefs)} token caps, reached {min(over):.0%}-{max(over):.0%} of the cap (median {median(over):.0%})")
    if args.record:
        log = Path(__file__).resolve().parent.parent / "calibration-log.jsonl"
        with open(log, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(f"recorded      : {log}")


if __name__ == "__main__":
    main()
