#!/usr/bin/env python3
"""install.py: install this repository's skills into any agent that reads skill folders.

Claude Code installs the plugins from the marketplace (README.md). Other agents (Codex, Gemini CLI,
Cursor, OpenCode, ...) read a folder of skills, each a folder with a SKILL.md: this script links each
skill of the chosen plugins into that folder, under its own name.

    python3 install.py                       # every plugin, into ~/.agents/skills (read by Codex)
    python3 install.py --target ~/.gemini/skills --plugins pixel-art
    python3 install.py --check               # only validate the skills' front matter
    python3 install.py --uninstall           # remove the links this script made

Links, not copies: a skill reaches files outside its own folder (a plugin's DESIGN.md, its agents/,
sibling skills), so the checkout must stay where it is; `git pull` updates every agent at once.
An existing entry of the same name that is not a link into this checkout is never touched.
Standard library only.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLUGINS = ROOT / "plugins"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def skills(plugins: list[str] | None) -> list[tuple[str, Path]]:
    """(plugin, skill folder) for every skill of the chosen plugins."""
    found = []
    for plugin in sorted(p for p in PLUGINS.iterdir() if (p / "skills").is_dir()):
        if plugins and plugin.name not in plugins:
            continue
        for skill in sorted((plugin / "skills").iterdir()):
            if (skill / "SKILL.md").is_file():
                found.append((plugin.name, skill))
    return found


def front_matter(skill_md: Path) -> dict[str, str]:
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep and not line.startswith((" ", "\t")):
            out[k.strip()] = v.strip().strip('"')
    return out


def problems(skill: Path) -> list[str]:
    """What the open Agent Skills format would reject in this skill's front matter."""
    fm = front_matter(skill / "SKILL.md")
    errs = []
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not name:
        errs.append("no name")
    elif name != skill.name:
        errs.append(f"name {name!r} differs from its folder {skill.name!r}")
    elif not NAME_RE.match(name) or len(name) > 64:
        errs.append(f"name {name!r}: lowercase letters, digits and single hyphens, at most 64")
    if not desc:
        errs.append("no description")
    elif len(desc) > 1024:
        errs.append(f"description has {len(desc)} characters (at most 1024)")
    return errs


def ours(link: Path) -> bool:
    """A link that points into this checkout."""
    if not link.is_symlink():
        return False
    target = Path(os.path.realpath(link))
    return target == ROOT or ROOT in target.parents


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", default="~/.agents/skills",
                    help="the agent's skills folder (default ~/.agents/skills)")
    ap.add_argument("--plugins", help="comma list of plugins (default: all): "
                    + ", ".join(sorted({p for p, _ in skills(None)})))
    ap.add_argument("--check", action="store_true", help="validate front matter only; install nothing")
    ap.add_argument("--uninstall", action="store_true", help="remove links into this checkout")
    ap.add_argument("--dry-run", action="store_true", help="say what would change; change nothing")
    a = ap.parse_args()

    chosen = [p.strip() for p in a.plugins.split(",")] if a.plugins else None
    found = skills(chosen)
    if chosen and {p for p, _ in found} != set(chosen):
        print(f"unknown plugin in --plugins: {', '.join(sorted(set(chosen) - {p for p, _ in found}))}")
        return 2

    bad = 0
    for plugin, skill in found:
        for err in problems(skill):
            bad += 1
            print(f"FAIL {plugin}/{skill.name}: {err}")
    if a.check:
        print(f"{len(found)} skills checked, {bad} problems")
        return 1 if bad else 0

    target = Path(a.target).expanduser()
    if not a.dry_run:
        target.mkdir(parents=True, exist_ok=True)
    changed = kept = refused = 0
    for plugin, skill in found:
        dest = target / skill.name
        if a.uninstall:
            if ours(dest):
                print(f"remove  {dest}")
                if not a.dry_run:
                    dest.unlink()
                changed += 1
            continue
        if dest.is_symlink() and Path(os.path.realpath(dest)) == skill.resolve():
            kept += 1
            continue
        if dest.exists() or dest.is_symlink():
            if ours(dest):  # a link into this checkout, to an old place: repoint it
                print(f"relink  {dest} -> {skill}")
                if not a.dry_run:
                    dest.unlink()
                    dest.symlink_to(skill, target_is_directory=True)
                changed += 1
            else:
                print(f"skip    {dest}: exists and is not a link into this checkout; move it away to install")
                refused += 1
            continue
        print(f"link    {dest} -> {skill}")
        if not a.dry_run:
            dest.symlink_to(skill, target_is_directory=True)
        changed += 1

    verb = "would change" if a.dry_run else "changed"
    print(f"{target}: {changed} {verb}, {kept} already linked, {refused} skipped")
    if not a.uninstall and changed and not a.dry_run:
        print("Start a new agent session to load them. Skills marked user-invoked only stay out of "
              "automatic use (Claude Code: front matter; Codex: agents/openai.yaml).")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
