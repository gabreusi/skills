#!/usr/bin/env python3
"""work.py: make a piece's work folder where the config says, and find one again.

    python scripts/work.py new "potion icon"                 # <output.work_dir>/<date>-potion-icon/, with the templates
    python scripts/work.py new "potion icon" --dir art-src/potion    # the folder the user named, as it is
    python scripts/work.py list                              # the work folders and what each one exported
    python scripts/work.py find potion.png                   # the work folder an exported file (or a name) came from

`new` prints the folder's absolute path on its first line. It copies `templates/make.py`,
`art-direction.md` and `state.md` (never over a file that is there) and writes `work.json`: the slug
(the name the finished piece is exported under) and the folder the session was working in, from
which `export.py` later resolves a relative export folder, whatever the shell's directory is by then.

The first time the configured work root is made it gets a `.gitignore` holding `*`, so sources and
renders inside a repository stay out of git without a line in the project's own ignore file. Delete
that file to commit the work folders. A folder given with `--dir` is the user's and gets none.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scopes  # noqa: E402

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
COPIED = ("make.py", "art-direction.md", "state.md")
META, EXPORTS = "work.json", "exports.json"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40].rstrip("-") or "piece"


def read_json(path: Path) -> dict:
    try:
        data = json.loads(Path(path).read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def new(name: str, folder: str | None = None, templates: bool = True, env=None, cwd=None, today=None) -> Path:
    cwd = Path(cwd or os.getcwd()).resolve()
    slug = slugify(name)
    if folder:
        work = Path(folder).expanduser()
        work = work if work.is_absolute() else cwd / work
    else:
        root = scopes.output_dirs(env, cwd)["work"]["path"]
        if not root.exists():
            root.mkdir(parents=True)
            (root / ".gitignore").write_text("# pixel-art work folders: sources, renders and rounds (work.py). "
                                             "Delete this file to commit them.\n*\n")
        day = today or datetime.date.today().isoformat()
        work, k = root / f"{day}-{slug}", 2
        while work.exists():
            work, k = root / f"{day}-{slug}-{k}", k + 1
    work.mkdir(parents=True, exist_ok=True)
    if templates:
        for f in COPIED:
            if not (work / f).exists():
                shutil.copy2(TEMPLATES / f, work / f)
    meta = work / META
    if not meta.exists():
        meta.write_text(json.dumps({"version": 1, "slug": slug, "created": today or datetime.date.today().isoformat(),
                                    "base": str(cwd)}, indent=1) + "\n")
    return work


def folders(env=None, cwd=None) -> list[Path]:
    root = scopes.output_dirs(env, cwd)["work"]["path"]
    if not root.is_dir():
        return []
    return sorted(d for d in root.iterdir() if d.is_dir() and ((d / META).exists() or (d / "rounds").is_dir()
                                                              or (d / "make.py").exists()))


def find(what: str, env=None, cwd=None) -> list[Path]:
    """Work folders whose exported files, slug or folder name match `what` (a path or a name)."""
    target = Path(what).expanduser()
    full = str(target.resolve()) if target.exists() else None
    stem = slugify(target.stem if target.suffix else target.name)
    hits = []
    for d in folders(env, cwd):
        ex = read_json(d / EXPORTS)
        files = ex.get("files", [])
        if full and full in files:
            return [d]
        names = {slugify(Path(f).stem) for f in files} | {slugify(str(ex.get("base", ""))),
                                                         slugify(str(read_json(d / META).get("slug", ""))), slugify(d.name)}
        if stem in names or any(n.startswith(stem) or n.endswith("-" + stem) for n in names if n != "piece"):
            hits.append(d)
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("name", help="a few words that name the piece; they become the slug and the exported file name")
    n.add_argument("--dir", help="the folder the user named for this piece (used as it is, no date and no slug)")
    n.add_argument("--no-templates", action="store_true", help="an image-only folder (refining an image, a PixelLab unit)")
    sub.add_parser("list")
    f = sub.add_parser("find")
    f.add_argument("what")
    a = ap.parse_args(argv)
    if a.cmd == "new":
        w = new(a.name, a.dir, not a.no_templates)
        d = scopes.output_dirs()["export"]
        print(w)
        print(f"slug: {read_json(w / META).get('slug')}  (the finished piece is exported under this name)")
        print(f"finished piece goes to: {d['path'] if d['path'] else 'final/ in this folder (output.export_dir is none)'}")
        return 0
    if a.cmd == "list":
        rows = folders()
        root = scopes.output_dirs()["work"]["path"]
        print(f"{len(rows)} work folder(s) in {root}")
        for d in rows:
            ex = read_json(d / EXPORTS)
            files = ", ".join(Path(p).name for p in ex.get("files", [])) or "nothing exported"
            print(f"  {d.name}: {files}" + (f"  -> {ex['dir']}" if ex.get("dir") else ""))
        return 0
    hits = find(a.what)
    for d in hits:
        print(d)
    if not hits:
        print(f"no work folder matches {a.what!r} in {scopes.output_dirs()['work']['path']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
