#!/usr/bin/env bash
set -eu
git init -q .
mkdir -p .prompts/done .claude/prompts fixtures/projects/demo
body="<context>The orders listing in this demo service returns every row at once and times out for large customers.</context> <objective>Add keyset pagination.</objective>"
printf '%s\n' "$body" > .prompts/2026-01-05-paginate-orders.md
printf '%s\n' "<objective>Add a CSV export to the orders listing, with a test for an empty result set and unicode names.</objective>" > .claude/prompts/2026-01-06-export-csv.md
printf '%s\n' "<objective>Rename the legacy invoice column everywhere it is read and prove the old name is gone.</objective>" > .prompts/done/2026-01-02-rename-column.md
printf 'hand-written note\n' > .prompts/done/notes.md
user() { printf '{"type":"user","cwd":"%s","timestamp":"2026-01-07T10:0%s:00Z","origin":{"kind":"human"},"message":{"content":"%s"}}\n' "$PWD" "$1" "$2"; }
{ user 0 "$body"; user 1 "The page size must be capped at 100, you left it unbounded."; } > fixtures/projects/demo/run.jsonl
