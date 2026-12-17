#!/usr/bin/env python3
"""SessionEnd hook: record which saved prompts a session ran, so the evidence outlives the transcript.

Usage: record_run.py [--ledger FILE] < hook-input.json

Reads the hook's JSON from stdin (transcript_path, cwd), matches that one transcript against the prompt
folders of the home folder, of every folder the session worked in, of every prompt it was asked to
execute and of every root already in the ledger, then appends path, match kind, date and transcript to
~/.claude/prompt-runs.jsonl. Stores no message text. Never moves a prompt: executed is not done.
Claude Code only: other agents have no such hook or transcript. By hand, for one Claude Code transcript:
  echo '{"transcript_path": "<file>.jsonl"}' | record_run.py
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import prompt_lib as lib


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", type=Path, help="default ~/.claude/prompt-runs.jsonl")
    args = ap.parse_args()
    ledger = args.ledger or lib.ledger_path()
    if sys.stdin.isatty():
        sys.exit("error: expected Claude Code's SessionEnd hook JSON on stdin; see --help")
    try:
        data = json.load(sys.stdin)
        transcript = Path(data["transcript_path"]).expanduser()
    except (ValueError, KeyError, TypeError):
        sys.exit("error: expected hook JSON with transcript_path on stdin")
    if not transcript.is_file():
        print(f"no transcript at {transcript}: nothing recorded", file=sys.stderr)
        return
    messages = lib.read_session(transcript)
    if not messages:
        return
    folders = {m["cwd"] for m in messages} | {str(data.get("cwd") or "")}
    roots = {lib.home()} | {lib.prompt_root(c) for c in folders if c and Path(c).is_dir()}
    for message in messages:
        roots.update(r for p in lib.requested_paths(message) if (r := lib.root_of_prompt(p)))
    entries = lib.read_ledger(ledger)
    roots.update(Path(e["root"]) for e in entries)
    prompts = lib.load_prompts(sorted(roots))
    lib.match_runs(prompts, [(transcript, messages)])
    known = {(e["path"], e["transcript"]) for e in entries}
    new = [{"path": str(p["path"]), "root": str(p["root"]), "transcript": str(transcript),
            "how": r["how"], "date": r["date"], "index": r["index"]}
           for p in prompts for r in p["runs"] if (str(p["path"]), str(transcript)) not in known]
    if new:
        lib.update_ledger(lambda old: old + new, ledger)


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        sys.exit(f"error: {e}")
