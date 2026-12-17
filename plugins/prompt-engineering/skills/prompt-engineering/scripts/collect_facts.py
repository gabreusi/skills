#!/usr/bin/env python3
"""Print the facts about a repository or folder that a prompt usually needs, in one capped call.

Usage: collect_facts.py [ROOT] [--projects-dir PATH] [--max-chars N]

Reports git root, branch, uncommitted files, recent commits, CLAUDE.md and AGENTS.md files, build and
test commands from the manifests present, saved prompts with their state, and the prompt profile. Reads
only manifests and prompt files; env and credential files are never opened.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import prompt_lib as lib
from prompt_status import SKIP, fail, short

MANIFESTS = ("package.json", "Cargo.toml", "pyproject.toml", "Makefile", "makefile", "justfile", "go.mod")


def git(root, *cmd):
    try:
        r = subprocess.run(["git", "-C", str(root), *cmd], capture_output=True, text=True,
                           errors="replace", timeout=15)
    except (OSError, subprocess.SubprocessError):
        return ""
    return r.stdout.rstrip("\n") if r.returncode == 0 else ""


def walk(root, depth):
    for base, dirs, files in os.walk(root):
        level = len(Path(base).relative_to(root).parts)
        dirs[:] = sorted(d for d in dirs if d not in SKIP and (d == ".claude" or not d.startswith(".")))
        if level >= depth:
            dirs[:] = []
        for name in sorted(files):
            yield Path(base) / name


def commands(f):
    """Build and test commands a manifest declares or implies."""
    if f.is_symlink() or f.stat().st_size > 500_000:
        return []
    text = f.read_text(errors="replace")
    if f.name == "package.json":
        try:
            scripts = json.loads(text).get("scripts") or {}
            tool = next((t for lock, t in (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"),
                                           ("bun.lockb", "bun")) if (f.parent / lock).exists()), "npm")
            return [f"{tool} run {k}: {v}" for k, v in scripts.items()]
        except (ValueError, AttributeError):
            return ["(unreadable JSON)"]
    if f.name == "Cargo.toml":
        extra = " --workspace" if "[workspace]" in text else ""
        return [f"cargo build{extra}", f"cargo test{extra}"]
    if f.name == "pyproject.toml":
        out = [f"uses {t}" for t in ("pytest", "ruff", "mypy", "tox", "hatch", "poetry", "uv")
               if re.search(rf"^\[tool\.{t}[\].]", text, re.M)]
        section = re.search(r"^\[project\.scripts\]\n(.*?)(?=^\[|\Z)", text, re.M | re.S)
        if section:
            out += [f"script {line.strip()}" for line in section.group(1).splitlines() if "=" in line]
        return out or ["(no tool or script section)"]
    if f.name == "go.mod":
        return ["go build ./...", "go test ./..."]
    tool = "just" if f.name == "justfile" else "make"
    targets = re.findall(r"^([A-Za-z0-9][A-Za-z0-9_.\-]*)(?:\s[^:=\n]*)?:(?!=)", text, re.M)
    return [f"{tool} {t}" for t in dict.fromkeys(targets)]


def capped(title, lines, limit, width=140):
    out = [title] + [f"  {line[:width] + ('…' if len(line) > width else '')}" for line in lines[:limit]]
    if len(lines) > limit:
        out.append(f"  (truncated: {len(lines) - limit} more)")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--projects-dir", default=lib.default_projects_dir(), type=Path)
    ap.add_argument("--max-chars", type=int, default=4000)
    args = ap.parse_args()
    given = Path(args.root).expanduser().resolve()
    if not given.is_dir():
        fail(f"not a folder: {args.root}")
    repo = lib.git_root(given)
    base = repo or given
    proot = lib.prompt_root(given)
    out = [f"root: {short(base)}", f"git root: {short(repo) if repo else 'none (not a repository)'}"]
    if repo:
        branch = git(repo, "branch", "--show-current") or "(detached or unborn)"
        dirty = git(repo, "status", "--porcelain").splitlines()
        out += [f"branch: {branch}", f"uncommitted files: {len(dirty)}"]
        log = [lib.redact(s) for s in git(repo, "log", "-8", "--format=%h %s").splitlines()]
        out += capped("recent commits:", log or ["none"], 8, 100)

    # Prompts and profile come early so the final cap cuts the less useful lists first.
    prompts = lib.load_prompts([proot])
    if any(p["managed"] and not p["done"] for p in prompts):
        sessions = lib.load_sessions(args.projects_dir)
        lib.match_runs(prompts, sessions)
        lib.add_recorded_runs(prompts, sessions, lib.read_ledger())
    profile = lib.profile_path(proot)
    out.append(f"profile: {short(profile)} "
               + (f"(exists, {len(profile.read_text(errors='replace').splitlines())} lines: read it)"
                  if profile.is_file() else "(none)"))
    out.append(f"new prompts go to: {short(proot / '.prompts')}")
    order = {"pending": 0, "executed": 1, "unmanaged": 2, "done": 3}
    prompts.sort(key=lambda p: p["path"].name, reverse=True)
    prompts.sort(key=lambda p: order[lib.state(p)])
    counts = ", ".join(f"{n} {s}" for s in order if (n := sum(lib.state(p) == s for p in prompts)))
    out += capped(f"prompts ({counts or 'none'}; pending = no run evidence):",
                  [f"{lib.state(p)}: {short(p['path'])}" for p in prompts], 10)

    # A home folder is too large to search, so only its top level is read.
    depth = 0 if given == lib.home() and not repo else 3
    files = []
    for f in walk(base, depth):
        files.append(f)
        if len(files) >= 20000:
            out.append("(file search stopped at 20000 files)")
            break
    mds = [f for f in files if f.name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md")]
    for extra in (base / ".claude" / "CLAUDE.md", lib.home() / ".claude" / "CLAUDE.md"):
        if extra.is_file() and extra not in mds:
            mds.append(extra)
    out += capped("CLAUDE.md and AGENTS.md files:", [f"{short(f)} ({f.stat().st_size} bytes)" for f in mds if f.is_file()]
                  or ["none"], 8)
    manifests = sorted((f for f in files if f.name in MANIFESTS), key=lambda f: len(f.parts))
    out.append("build and test commands:" + ("" if manifests else " no manifest found"))
    for f in manifests[:6]:
        try:
            found = [lib.redact(c) for c in commands(f)]
        except OSError:
            continue
        out += capped(f"  [{f.relative_to(base)}]", found or ["(none declared)"], 8, 100)
    if len(manifests) > 6:
        out.append(f"  (truncated: {len(manifests) - 6} more manifests)")

    text = "\n".join(out) + "\n"
    if len(text) > args.max_chars:
        note = f"\n(truncated: {{}} characters over the {args.max_chars} cap were cut)\n"
        keep = max(args.max_chars - len(note) - 8, 0)
        text = text[:keep] + note.format(len(text) - keep)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
