#!/usr/bin/env bash
set -eu
mkdir -p docs
python3 - <<'PY'
from pathlib import Path
words = "the critter drive memory bond hunger sleep jump refuge owner cursor novelty fear play food water".split()
for n in range(1, 41):
    body = [f"# Design note {n:02d}", ""]
    i = n
    while sum(len(l) + 1 for l in body) < 20000:
        i = (i * 7 + 3) % 997
        body.append(" ".join(words[(i + k) % len(words)] for k in range(14)) + f". Rule {n}.{i}: value {i % 50}.")
    Path(f"docs/note-{n:02d}.md").write_text("\n".join(body) + "\n")
PY
