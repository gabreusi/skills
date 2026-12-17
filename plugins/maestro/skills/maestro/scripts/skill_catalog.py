#!/usr/bin/env python3
"""List the skills a prompt can tell its reader to load, with what each costs in tokens.

Usage: skill_catalog.py [NAME ...] [--project-dir PATH] [--skills-dir DIR ...]

No names: one line per skill (name, body tokens, on-demand reference tokens, description).
With names: full description plus each reference file and its size, so a prompt can point
its reader at one reference instead of letting it load all of them.

Costs are estimates at ~2.3 characters per token (measured, see scripts/calibrate.py). "desc" is the
description, listed in every session and agent unless the skill is user-only; "body" is what invoking it adds
to the reader's context; "refs" is the most the skill can pull in on demand (its other .md/.txt
files). Scripts, assets and data files are not counted: they run or get queried, not read.
Built-in skills (code-review, simplify, loop...) have no files and don't appear here.

Scans Claude Code's skill folders and plugins first, then the other agents' skill folders that exist
(.agents, .codex, .gemini, .opencode, .cursor; project, then user), then each --skills-dir.
"""
import argparse
import json
import re
from pathlib import Path

CHARS_PER_TOKEN = 2.3
TEXT_EXT = {".md", ".txt"}  # data files (csv/json) are queried by scripts, not read whole
HOME = Path.home() / ".claude"
# other agents' skill folders, relative to the project and to ~; scanned only when they exist
OTHER_ROOTS = [".agents/skills", ".codex/skills", ".gemini/skills", ".opencode/skills", ".opencode/skill",
               ".config/opencode/skills", ".cursor/skills"]


def tokens(n_chars):
    return round(n_chars / CHARS_PER_TOKEN)


def skill_dirs(project_dir, extra=()):
    """Yield (display_name, source, dir): Claude Code's order first, then other agents' folders."""
    roots = [(project_dir / ".claude" / "skills", "project"), (HOME / "skills", "user")]
    if roots[0][0].resolve() == roots[1][0].resolve():
        roots = roots[1:]  # running from ~: project and user skills are the same folder
    for root, src in roots:
        for d in sorted(root.glob("*/")):
            if (d / "SKILL.md").exists():
                yield d.name, src, d

    # enabled plugins: installed_plugins.json gives the path, settings.json says which are on
    try:
        enabled = json.loads((HOME / "settings.json").read_text()).get("enabledPlugins", {})
        installed = json.loads((HOME / "plugins" / "installed_plugins.json").read_text())["plugins"]
    except (OSError, ValueError, KeyError):
        enabled, installed = {}, {}
    for key, entries in installed.items():
        if not enabled.get(key) or not entries:
            continue
        plugin = key.split("@")[0]
        for d in sorted(Path(entries[-1]["installPath"]).glob("skills/*/")):
            if (d / "SKILL.md").exists():
                yield f"{plugin}:{d.name}", "plugin", d

    # claude.ai-synced skills: the bucket whose manifest was written last is the live one
    buckets = sorted((HOME / "skills" / "synced").glob("*/manifest.json"), key=lambda p: p.stat().st_mtime)
    if buckets:
        for d in sorted(buckets[-1].parent.glob("*/")):
            if (d / "SKILL.md").exists():
                yield f"anthropic-skills:{d.name}", "synced", d

    seen_roots = set()
    for base, src in [(project_dir, "project"), (Path.home(), "user")]:
        for rel in OTHER_ROOTS:
            root = base / rel
            if root.is_dir() and root.resolve() not in seen_roots:
                seen_roots.add(root.resolve())
                for d in sorted(root.glob("*/")):
                    if (d / "SKILL.md").exists():
                        yield d.name, src, d
    for root in extra:
        for d in sorted(Path(root).expanduser().glob("*/")):
            if (d / "SKILL.md").exists():
                yield d.name, "dir", d


def parse(skill_md):
    text = skill_md.read_text(errors="replace")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    front, body = (m.group(1), m.group(2)) if m else ("", text)
    desc = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", front, re.S | re.M)
    desc = " ".join(desc.group(1).split()).strip("\"'|> ") if desc else ""
    user_only = bool(re.search(r"^disable-model-invocation:\s*true", front, re.M))
    oa = skill_md.parent / "agents" / "openai.yaml"  # Codex's equivalent
    if oa.exists() and re.search(r"allow_implicit_invocation:\s*false", oa.read_text(errors="replace")):
        user_only = True
    return desc, body, user_only


def refs(d):
    out = []
    for f in sorted(d.rglob("*")):
        rel = f.relative_to(d)
        if (f.is_file() and f.suffix in TEXT_EXT and f.name != "SKILL.md"
                and not rel.parts[0].startswith(".") and rel.parts[0] not in {"scripts", "assets", "node_modules"}):
            out.append((str(rel), tokens(len(f.read_text(errors="replace")))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--skills-dir", action="append", default=[], help="extra folder of skill folders")
    args = ap.parse_args()

    seen = {}
    for name, src, d in skill_dirs(Path(args.project_dir).resolve(), args.skills_dir):
        seen.setdefault(name, (src, d))  # project shadows user

    wanted = set(args.names)
    if wanted - seen.keys():
        print(f"not found on disk (built-in or not installed): {', '.join(sorted(wanted - seen.keys()))}")

    rows = []
    for name, (src, d) in sorted(seen.items()):
        if wanted and name not in wanted:
            continue
        desc, body, user_only = parse(d / "SKILL.md")
        if user_only:
            src += "*"
        rows.append((name, src, d, desc, tokens(len(body)), refs(d), 0 if user_only else tokens(len(name) + len(desc) + 4)))

    if not wanted:
        print(f"{'skill':34} {'src':7} {'desc':>5} {'body':>6} {'refs':>7}  description")
        for name, src, _, desc, b, r, lt in rows:
            ref_t = f"{sum(t for _, t in r) / 1000:.1f}k" if r else "-"
            print(f"{name:34} {src:7} {lt:5} {b / 1000:5.1f}k {ref_t:>7}  {desc[:100]}")
        print(f"\n{len(rows)} skills on disk; their descriptions cost ~{sum(row[6] for row in rows) / 1000:.1f}k tokens "
              "in every session and agent (built-in skills come on top).\n"
              f"desc = listing cost; body = added when the reader invokes the skill; "
              f"refs = most it can load on demand. ~{CHARS_PER_TOKEN} chars/token.\n"
              "* = disable-model-invocation or Codex allow_implicit_invocation: false: only the user can run it, "
              "no model can invoke it.")
        return

    for name, src, d, desc, b, r, lt in rows:
        note = "  USER-ONLY: a model reader can't invoke it" if src.endswith("*") else ""
        print(f"## {name}  ({src}, {d}){note}\nlisting: ~{lt} tokens; body: ~{b} tokens\n{desc}")
        for rel, t in r:
            print(f"  {rel}: ~{t}")
        print()


if __name__ == "__main__":
    main()
