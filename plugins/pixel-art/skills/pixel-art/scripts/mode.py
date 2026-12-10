#!/usr/bin/env python3
"""mode.py: which pipeline a request uses, and the config behind it.

    python scripts/mode.py resolve --tools yes|no [--request manual|pixellab] [--json]
    python scripts/mode.py show                       # merged config and the files it came from
    python scripts/mode.py where                      # the user and project scope folders
    python scripts/mode.py keys [--json]              # every key: value in force, where it comes from, meaning
    python scripts/mode.py get output.export_dir
    python scripts/mode.py set --scope user|project mode manual
    python scripts/mode.py set --scope project pixellab.max_calls_per_request 30
    python scripts/mode.py set --scope user output.formats png,gif,aseprite
    python scripts/mode.py set --scope user output.export_dir "~/Pictures/pixel-art"
    python scripts/mode.py unset --scope user output.formats      # back to the value of the scope below

The skill draws by hand (by code): that is the pipeline, and what `resolve` answers unless PixelLab
was asked for. PixelLab is an option: `--request pixellab` when the user said "with PixelLab" in this
request, or a saved `mode: pixellab` (or `ask`) written by /pixel-art:setup. PixelLab tools being
connected never selects PixelLab by itself.

`--tools` is what the caller sees in its own tool list: `yes` when tools named `mcp__pixellab__*`
are available in this session. The script cannot see the session's tools and never reads MCP
configuration (it holds the user's token). `--request` is what the user asked in this request
("by hand" -> manual, "with PixelLab" -> pixellab); it beats the config.

`resolve` prints the mode (manual | pixellab | ask), the reason, and the exact line the final report
prints. `ask` means: ask the user once, then report with the line for their answer. A run never
switches pipeline without saying so.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scopes  # noqa: E402

LINE_MANUAL = "Made by hand by the pixel-art skill."
LINE_FALLBACK = "Made by hand by the pixel-art skill: PixelLab unavailable."
LINE_PIXELLAB = "Made with PixelLab, refined by the pixel-art skill."


def resolve(tools: bool, request: str | None = None, env=None, cwd=None) -> dict:
    cfg, used = scopes.load_config(env, cwd)
    errs = scopes.validate_config(cfg)
    if errs:
        raise SystemExit("config error: " + "; ".join(errs) + f" (files: {[str(p) for _, p in used]})")
    src = f"{used[-1][0]} config {used[-1][1]}" if used else "no config file"
    cap = cfg["pixellab"]["max_calls_per_request"]
    out = {"config": [str(p) for _, p in used], "call_cap": cap, "defaults": cfg.get("defaults", {})}

    def done(mode, reason, line):
        return {**out, "mode": mode, "reason": reason, "report": line}

    def ask(reason, if_manual):
        return {**out, "mode": "ask", "reason": reason,
                "options": {"manual": if_manual, "pixellab": LINE_PIXELLAB}}

    if request == "manual":
        return done("manual", "the user asked for manual in this request", LINE_MANUAL)
    if request == "pixellab":
        if tools:
            return done("pixellab", "the user asked for PixelLab in this request", LINE_PIXELLAB)
        return ask("the user asked for PixelLab but no PixelLab tools are in this session: fix the "
                   "setup (/pixel-art:setup) or go on by hand", LINE_FALLBACK)
    mode = cfg["mode"]
    if not used:
        return done("manual", "no config file: by hand is the default (PixelLab only when the request "
                    "asks for it)", LINE_MANUAL)
    if mode == "manual":
        return done("manual", f"{src} says manual", LINE_MANUAL)
    if mode == "pixellab":
        if tools:
            return done("pixellab", f"{src} says pixellab", LINE_PIXELLAB)
        return ask(f"{src} says pixellab but no PixelLab tools are in this session: fix the setup "
                   "(/pixel-art:setup) or go on by hand", LINE_FALLBACK)
    if tools:
        return ask(f"{src} says ask", LINE_MANUAL)
    return done("manual", f"{src} says ask, and no PixelLab tools are in this session", LINE_MANUAL)


def _config_file(scope: str, env=None, cwd=None):
    if scope == "user":
        d = scopes.user_dir(env)[0]
    else:
        d = scopes.project_dir(env, cwd) or scopes.project_root(env, cwd) / scopes.PROJECT_FOLDER
    return d / "config.yaml"


def _coerce(key: str, value: str):
    """The text of a `set` as the key's type: lists also as `a,b,c`, paths always as text."""
    import yaml
    if value.strip().lower() in ("", "null", "none"):
        return None
    if key in scopes.PATH_KEYS or key == "output.background":      # text as typed: `#` starts a YAML comment
        return value.strip()
    v = yaml.safe_load(value)
    if key in scopes.LIST_KEYS:
        if isinstance(v, str):
            v = [yaml.safe_load(x) for x in v.replace(",", " ").split()]
        elif not isinstance(v, list):
            v = [v]
    return v


def set_value(scope: str, key: str, value: str, env=None, cwd=None):
    import yaml
    if key not in scopes.KEYS:
        raise SystemExit(f"refused: unknown key {key!r} (keys: {', '.join(scopes.KEYS)})")
    p = _config_file(scope, env, cwd)
    data = scopes.read_yaml(p)
    node = data
    parts = key.split(".")
    for k in parts[:-1]:
        node = node.setdefault(k, {})
    node[parts[-1]] = _coerce(key, value)
    data.setdefault("version", 1)
    errs = scopes.validate_config(scopes._merge(scopes.DEFAULTS, data))
    if errs:
        raise SystemExit("refused: " + "; ".join(errs))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(data, sort_keys=False))
    return p


def unset_value(scope: str, key: str, env=None, cwd=None):
    """Remove one key from a scope's config, so the scope below (or the default) is in force again.
    Returns the file, or None when the key was not set there."""
    import yaml
    p = _config_file(scope, env, cwd)
    data = scopes.read_yaml(p)
    parts = key.split(".")
    chain = [data]
    for k in parts[:-1]:
        if not isinstance(chain[-1].get(k), dict):
            return None
        chain.append(chain[-1][k])
    if parts[-1] not in chain[-1]:
        return None
    del chain[-1][parts[-1]]
    for i in range(len(parts) - 2, -1, -1):          # drop the groups this emptied
        if not chain[i + 1]:
            del chain[i][parts[i]]
    p.write_text(yaml.safe_dump(data, sort_keys=False))
    return p


def keys(env=None, cwd=None) -> list[dict]:
    cfg, _ = scopes.load_config(env, cwd)
    return [{"key": k, "value": scopes.get_key(cfg, k), "default": scopes.get_key(scopes.DEFAULTS, k),
             "from": scopes.origin(k, env, cwd), "meaning": m} for k, m in scopes.KEYS.items()]


def _text(v):
    if v is None:
        return "none"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    return str(v)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--tools", choices=("yes", "no"), required=True)
    r.add_argument("--request", choices=("manual", "pixellab"))
    r.add_argument("--json", action="store_true")
    sub.add_parser("show")
    sub.add_parser("where")
    k = sub.add_parser("keys")
    k.add_argument("--json", action="store_true")
    g = sub.add_parser("get")
    g.add_argument("key")
    s = sub.add_parser("set")
    s.add_argument("--scope", choices=("user", "project"), required=True)
    s.add_argument("key")
    s.add_argument("value")
    u = sub.add_parser("unset")
    u.add_argument("--scope", choices=("user", "project"), required=True)
    u.add_argument("key")
    a = ap.parse_args(argv)
    if a.cmd == "resolve":
        res = resolve(a.tools == "yes", a.request)
        if a.json:
            print(json.dumps(res, indent=1))
        else:
            print(f"mode: {res['mode']}\nreason: {res['reason']}")
            if "report" in res:
                print(f"report: {res['report']}")
            else:
                print(f"ask: by hand -> {res['options']['manual']}\n     PixelLab -> {res['options']['pixellab']}")
            print(f"pixellab call cap: {res['call_cap']}")
        return 0
    if a.cmd == "where":
        u, how = scopes.user_dir()
        print(f"user:    {u}  ({how})")
        print(f"project: {scopes.project_dir() or '(none; would be created at ' + str(scopes.project_root() / scopes.PROJECT_FOLDER) + ')'}")
        d = scopes.output_dirs()
        print(f"work folders:     {d['work']['path']}/<date>-<slug>/  (output.work_dir = {d['work']['value']}, {d['work']['from']})")
        ex = d["export"]
        print(f"finished pieces:  {ex['path'] if ex['path'] else 'not exported: they stay in the work folder, final/'}"
              f"  (output.export_dir = {_text(ex['value'])}, {ex['from']})")
        return 0
    if a.cmd == "keys":
        rows = keys()
        if a.json:
            print(json.dumps(rows, indent=1))
            return 0
        group = None
        for r in rows:
            g = r["key"].split(".")[0]
            if g != group:
                print(f"\n[{g}]" if group else f"[{g}]")
                group = g
            was = "" if r["from"] == "default" else f"; default {_text(r['default'])}"
            print(f"{r['key']} = {_text(r['value'])}   ({r['from']}{was})\n    {r['meaning']}")
        return 0
    if a.cmd == "get":
        if a.key not in scopes.KEYS:
            raise SystemExit(f"unknown key {a.key!r} (keys: {', '.join(scopes.KEYS)})")
        print(f"{_text(scopes.get_key(scopes.load_config()[0], a.key))}   ({scopes.origin(a.key)})")
        return 0
    if a.cmd == "unset":
        p = unset_value(a.scope, a.key)
        now = f"{_text(scopes.get_key(scopes.load_config()[0], a.key))} ({scopes.origin(a.key)})"
        print(f"removed {a.key} from {p}; in force now: {now}" if p else f"{a.key} is not set in the {a.scope} config; in force: {now}")
        return 0
    if a.cmd == "show":
        import yaml
        cfg, used = scopes.load_config()
        print(yaml.safe_dump(cfg, sort_keys=False).rstrip())
        print("# from: " + (", ".join(f"{s} {p}" for s, p in used) or "defaults only"))
        errs = scopes.validate_config(cfg)
        for e in errs:
            print("ERROR " + e)
        return 1 if errs else 0
    p = set_value(a.scope, a.key, a.value)
    now = scopes.origin(a.key)
    print(f"wrote {p}: {a.key} = {_text(scopes.get_key(scopes.read_yaml(p), a.key))}")
    if now != a.scope:
        print(f"note: the {now} config also sets {a.key} and wins here: {_text(scopes.get_key(scopes.load_config()[0], a.key))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
