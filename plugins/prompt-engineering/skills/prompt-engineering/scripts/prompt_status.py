#!/usr/bin/env python3
"""Track saved prompts: pending, executed or done; move finished ones; delete confirmed ones.

Usage: prompt_status.py [status] [--root PATH ...] [--all] [--projects-dir PATH]
       prompt_status.py move   FILE ... [--dry-run]   (to done/ beside the file, references first)
       prompt_status.py done   [--root PATH ...] [--all]   (cleanup candidates)
       prompt_status.py delete FILE ... [--yes]       (dated files in done/ only; dry run without --yes)

Folders read per root: .prompts/ and the legacy .claude/prompts/, each with its done/.
The default root is the git root of the current directory, or the home folder outside a repository.
--all adds every root with prompt folders among the working directories found in transcripts.
Transcripts are Claude Code's (~/.claude/projects); without them, only the hook's ledger gives run evidence.
move and delete change files: run them only for files the owner selected and confirmed.
"""
import argparse
import os
import shlex
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
import prompt_lib as lib

SKIP = {".git", "node_modules", "target", "dist", "build", ".venv", "venv", "__pycache__"}


def fail(reason):
    sys.exit(f"error: {reason}")


def roots_from(args, sessions):
    roots = []
    for r in args.root or []:
        if not Path(r).expanduser().is_dir():
            fail(f"not a folder: {r}")
        roots.append(lib.prompt_root(r))
    if args.all:
        roots += lib.discover_roots(sessions)
    return list(dict.fromkeys(roots or [lib.prompt_root(Path.cwd())]))


def short(path):
    h = str(lib.home())
    s = str(path)
    return "~" + s[len(h):] if s.startswith(h + os.sep) else s


def status(args):
    sessions = lib.load_sessions(args.projects_dir)
    roots = roots_from(args, sessions)
    prompts = lib.load_prompts(roots)
    lib.match_runs(prompts, sessions)
    lib.add_recorded_runs(prompts, sessions, lib.read_ledger())
    dates = [m[0]["date"] for _, m in sessions if m and m[0]["date"]]
    print(f"transcripts searched: {len(sessions)} under {short(args.projects_dir)}"
          + (f", oldest message {min(dates)}" if dates else ""))
    note = lib.no_transcripts_note(args.projects_dir)
    if note:
        print(note)
    print("pending = no evidence of a run found, which does not prove it was not run "
          "(deleted transcripts, pasted or run elsewhere).")
    for root in roots:
        mine = [p for p in prompts if p["root"] == root]
        print(f"\n== {short(root)}")
        if not mine:
            print("  no prompt folders or files")
        for name in ("pending", "executed", "done", "unmanaged"):
            group = [p for p in mine if lib.state(p) == name]
            if not group:
                continue
            print({"pending": "pending (no run evidence)", "unmanaged": "unmanaged (no dated .md name; never moved or deleted)"}
                  .get(name, name) + f": {len(group)}")
            for p in group:
                print(f"  {short(p['path'])}")
                for run in p["runs"][-args.runs:]:
                    print(f"    {run['how']} | {run['date']} | {short(run['transcript'])}")
                if len(p["runs"]) > args.runs:
                    print(f"    ({len(p['runs']) - args.runs} earlier runs not shown)")
                if name == "pending":
                    rel = os.path.relpath(p["path"], root)
                    print(f"    rerun: cd {shlex.quote(str(root))} && claude \"$(cat {shlex.quote(rel)})\"")


def checked(raw, want_done):
    """Resolve a file argument and refuse anything the modes may not touch."""
    given = Path(raw).expanduser()
    if given.is_symlink():
        fail(f"symlink: {raw}")
    f = given.resolve()
    if not f.is_file():
        fail(f"no such file: {raw}")
    if not lib.DATED.match(f.name):
        fail(f"not a dated prompt name (YYYY-MM-DD-<slug>.md): {raw}")
    folder = f.parent.parent if want_done else f.parent
    if (f.parent.name == "done") != want_done or not lib.is_prompt_dir(folder):
        fail(f"not {'in the done/ folder of' if want_done else 'directly in'} a prompts folder: {raw}")
    return f


def references(old, root):
    """file:line of mentions of the file name in the root and its prompt folders."""
    files = []
    if root != lib.home():  # walking the whole home folder is too broad
        for base, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            files += [Path(base) / n for n in names]
            if len(files) > 5000:
                break
    capped = len(files) > 5000
    files = files[:5000]
    for folder in lib.prompt_dirs(root):
        files += list(folder.glob("*")) + list(folder.glob("done/*"))
    files.append(lib.profile_path(root))
    found = []
    for f in dict.fromkeys(files):
        try:
            if f.resolve() == old or not f.is_file() or f.stat().st_size > 1_000_000:
                continue
            for n, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
                if old.name in line:
                    found.append(f"{short(f)}:{n}")
        except OSError:
            continue
    return found, capped


def move(args):
    files = [checked(f, want_done=False) for f in dict.fromkeys(args.files)]
    for f in files:
        root = f.parent.parent if f.parent.name == ".prompts" else f.parent.parent.parent
        found, capped = references(f, root)
        print(f"{short(f)}\n  references to the old name: {len(found)}"
              + (" (search stopped at 5000 files)" if capped else ""))
        for hit in found[:20]:
            print(f"    {hit}")
        if len(found) > 20:
            print(f"    ({len(found) - 20} more not shown)")
        done = f.parent / "done"
        if done.is_symlink():
            fail(f"done/ is a symlink: {done}")
        dest, n = done / f.name, 2
        while os.path.lexists(dest):
            dest, n = done / f"{f.stem}-{n}{f.suffix}", n + 1
        if args.dry_run:
            print(f"  would move to {short(dest)}")
            continue
        done.mkdir(exist_ok=True)
        os.link(f, dest)  # fails instead of overwriting
        f.unlink()
        if lib.read_ledger():  # recorded runs follow the file to its new name
            lib.update_ledger(lambda es: [{**e, "path": str(dest)} if e["path"] == str(f) else e for e in es])
        print(f"  moved to {short(dest)}")


def tracked(f):
    try:
        r = subprocess.run(["git", "-C", str(f.parent), "ls-files", "--error-unmatch", f.name],
                           capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0


def describe(f):
    st = f.stat()
    when = datetime.fromtimestamp(st.st_mtime).date()
    note = "tracked by git" if tracked(f) else "untracked: cannot be recovered"
    return f"{short(f)} | modified {when} | {st.st_size} bytes | {note}"


def done_list(args):
    sessions = lib.load_sessions(args.projects_dir) if args.all else []
    found = [p for p in lib.load_prompts(roots_from(args, sessions)) if p["done"] and p["managed"]]
    print(f"cleanup candidates (dated files in done/): {len(found)}")
    for p in found:
        print(f"  {describe(p['path'])}")


def delete(args):
    files = [checked(f, want_done=True) for f in dict.fromkeys(args.files)]  # all valid, or nothing happens
    for f in files:
        line = describe(f)
        if args.yes:
            f.unlink()
            if lib.read_ledger():  # a later prompt reusing the name must not inherit these runs
                gone = {str(f), str(f.parent.parent / f.name)}
                lib.update_ledger(lambda es: [e for e in es if e["path"] not in gone])
        print(("deleted " if args.yes else "would delete ") + line)
    if not args.yes:
        print("dry run: nothing deleted. Repeat with --yes after the owner confirms these files.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="status", choices=["status", "move", "done", "delete"])
    ap.add_argument("files", nargs="*", help="prompt files, for move and delete")
    ap.add_argument("--root", action="append", help="repository or folder; repeatable")
    ap.add_argument("--all", action="store_true", help="every root with prompts seen in transcripts, plus home")
    ap.add_argument("--projects-dir", default=lib.default_projects_dir(), type=Path)
    ap.add_argument("--runs", type=int, default=2, help="runs shown per prompt")
    ap.add_argument("--dry-run", action="store_true", help="move: report references and target only")
    ap.add_argument("--yes", action="store_true", help="delete: actually delete")
    args = ap.parse_intermixed_args()
    if args.command in ("move", "delete") and not args.files:
        fail(f"{args.command} needs at least one file")
    if args.command in ("status", "done") and args.files:
        fail(f"{args.command} takes no files; use --root")
    args.runs = max(args.runs, 1)
    try:
        {"status": status, "move": move, "done": done_list, "delete": delete}[args.command](args)
    except OSError as e:
        fail(str(e))


if __name__ == "__main__":
    main()
