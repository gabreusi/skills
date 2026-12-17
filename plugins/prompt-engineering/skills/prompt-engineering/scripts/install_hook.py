#!/usr/bin/env python3
"""Register or remove the SessionEnd hook that records prompt runs, for installs without the plugin.

Usage: install_hook.py [--uninstall] [--dry-run] [--settings FILE]

Edits only the SessionEnd entry for record_run.py in ~/.claude/settings.json, after saving a copy as
settings.json.before-prompt-hook. Running it again changes nothing. Plugin installs do not need this:
the plugin's hooks/hooks.json registers the same hook. Claude Code only: other agents do not read
that file, so on them runs are not recorded (see the plugin README).
"""
import argparse
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

MARK = "record_run.py"


def hook_command():
    # abspath, not realpath: a path through a skill symlink keeps working if the repository moves
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), MARK)
    home = os.path.expanduser("~")
    if script.startswith(home + os.sep) and shlex.quote(script) == script:
        script = "~" + script[len(home):]
    else:
        script = shlex.quote(script)
    return f"python3 {script}"


def is_ours(hook):
    command = str(hook.get("command", ""))
    return MARK in command and "prompt-engineering" in command


def without_ours(groups):
    out = []
    for group in groups:
        kept = [h for h in group.get("hooks", []) if not is_ours(h)]
        if kept or not group.get("hooks"):
            out.append({**group, "hooks": kept})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uninstall", action="store_true", help="remove the hook")
    ap.add_argument("--dry-run", action="store_true", help="say what would change")
    ap.add_argument("--settings", type=Path, default=Path.home() / ".claude" / "settings.json")
    args = ap.parse_args()
    claude_home = Path.home() / ".claude"
    if args.settings == claude_home / "settings.json" and not claude_home.is_dir():
        sys.exit(f"error: no {claude_home}: this hook is for Claude Code only; "
                 "install Claude Code first or pass --settings")
    path = Path(os.path.realpath(args.settings.expanduser()))  # keep a symlinked settings file a symlink
    try:
        raw = path.read_text() if path.exists() else ""
        data = json.loads(raw) if raw.strip() else {}
        hooks = data.get("hooks", {})
        groups = hooks.get("SessionEnd", [])
        found = [h["command"] for g in groups for h in g.get("hooks", []) if is_ours(h)]
        if args.uninstall:
            if not found:
                print("not installed: nothing to remove")
                return
            groups = without_ours(groups)
        else:
            command = hook_command()
            if found == [command]:
                print(f"already installed in {path}")
                return
            groups = without_ours(groups) + [{"hooks": [{"type": "command", "command": command, "timeout": 10}]}]
        if groups:
            hooks["SessionEnd"] = groups
        else:
            hooks.pop("SessionEnd", None)
        if hooks:
            data["hooks"] = hooks
        else:
            data.pop("hooks", None)
        action = "remove the hook from" if args.uninstall else "add the hook to"
        if args.dry_run:
            print(f"would {action} {path}")
            return
        indented = [line for line in raw.splitlines() if line[:1] in (" ", "\t")]
        indent = indented[0][:len(indented[0]) - len(indented[0].lstrip())] if indented else "  "
        path.parent.mkdir(parents=True, exist_ok=True)
        mode = 0o600
        if path.exists():
            mode = path.stat().st_mode & 0o777
            shutil.copy2(path, f"{path}.before-prompt-hook")
        tmp = Path(f"{path}.tmp")
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode), "w") as fh:
            os.fchmod(fh.fileno(), mode)
            fh.write(json.dumps(data, indent=indent, ensure_ascii=False) + "\n")
        os.replace(tmp, path)
        print(("removed the hook from " if args.uninstall else "added the hook to ") + str(path)
              + "; it applies to new sessions")
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as e:
        sys.exit(f"error: {path} left unchanged: {e}")


if __name__ == "__main__":
    main()
