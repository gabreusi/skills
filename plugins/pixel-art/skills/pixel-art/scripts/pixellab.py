#!/usr/bin/env python3
"""pixellab.py: the local side of every PixelLab call (DESIGN.md section 12).

The session calls PixelLab's MCP tools itself; this script builds each call from a template, keeps
the call cap, logs each call, and imports what comes back. It never reads, stores or prints a token
and never calls PixelLab.

    # 1. build the call (prints JSON: tool, arguments, template, version, hash, warnings)
    python scripts/pixellab.py fill character --direction WORK/art-direction.md --asset knight \\
        --tool create_image_pixen --set seed=7 --out WORK/calls/01-knight-south.json
    python scripts/pixellab.py plain character "old tired knight" --direction ... --asset knight ...
    # 2. before a batch: plan and cap; before each call: budget (exit 3 = over the cap: ask the user)
    python scripts/pixellab.py plan WORK plan.yaml
    python scripts/pixellab.py budget WORK --next 8
    python scripts/pixellab.py approve WORK --cap 30 --note "owner said yes to 30"
    python scripts/pixellab.py cached WORK WORK/calls/01-knight-south.json   # reuse instead of paying again
    # 3. after each call: log it, then import what it returned
    python scripts/pixellab.py log WORK WORK/calls/01-knight-south.json --job JOB --out out/knight-south-1x.png
    python scripts/pixellab.py balance WORK --usd 4.20 --generations 1880 --when before
    python scripts/pixellab.py import WORK download.png --as knight-south-1x.png --call WORK/calls/01.json --job JOB
    python scripts/pixellab.py import-zip WORK character.zip --name knight --call WORK/calls/02.json
    python scripts/pixellab.py stage WORK --name knight-south --rotation WORK/out/knight-south-1x.png \\
        --frames WORK/out/knight-walking-south-f*-1x.png
    python scripts/pixellab.py count WORK            # calls logged, with a template, jobs, generations
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402

from plab import calls as C  # noqa: E402
from plab import ingest as I  # noqa: E402
from plab import prompts as P  # noqa: E402


def _cfg_cap():
    import scopes
    cfg, _ = scopes.load_config()
    return int(cfg["pixellab"]["max_calls_per_request"])


def _inputs(a):
    inputs = P.read_direction(a.direction, a.asset) if a.direction else {}
    for kv in a.set or []:
        k, _, v = kv.partition("=")
        inputs[k.strip()] = yaml.safe_load(v) if v.strip() else None
    return inputs


def _emit(call, out):
    js = json.dumps(call, indent=1)
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(js + "\n")
    print(js)
    for w in call["warnings"]:
        print("warning: " + w, file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("fill", "plain"):
        p = sub.add_parser(c)
        p.add_argument("family", choices=P.FAMILIES)
        if c == "plain":
            p.add_argument("line", help="the one plain line that replaces the template's text")
        p.add_argument("--direction", help="art-direction.md with a ```pixellab``` block")
        p.add_argument("--asset", help="sub-block of the pixellab block (merged over its common:)")
        p.add_argument("--tool")
        p.add_argument("--set", action="append", help="key=value override (a field or a parameter)")
        p.add_argument("--out", help="write the call JSON here (WORK/calls/NN-<name>.json)")
    p = sub.add_parser("plan"); p.add_argument("work"); p.add_argument("plan")
    p = sub.add_parser("budget"); p.add_argument("work"); p.add_argument("--next", type=int, default=1)
    p = sub.add_parser("approve"); p.add_argument("work"); p.add_argument("--cap", type=int, required=True); p.add_argument("--note", required=True)
    p = sub.add_parser("cached"); p.add_argument("work"); p.add_argument("call")
    p = sub.add_parser("log"); p.add_argument("work"); p.add_argument("call")
    p.add_argument("--job"); p.add_argument("--out", nargs="*"); p.add_argument("--status", default="ok", choices=("ok", "failed", "cancelled"))
    p.add_argument("--canvas", type=int, help="subject canvas when the arguments do not carry it (animations)"); p.add_argument("--note")
    p = sub.add_parser("balance"); p.add_argument("work"); p.add_argument("--usd"); p.add_argument("--generations")
    p.add_argument("--when", default="before")
    p = sub.add_parser("import"); p.add_argument("work"); p.add_argument("src"); p.add_argument("--as", dest="rel", required=True)
    p.add_argument("--call"); p.add_argument("--job")
    p = sub.add_parser("import-zip"); p.add_argument("work"); p.add_argument("zip"); p.add_argument("--name", required=True)
    p.add_argument("--call"); p.add_argument("--job"); p.add_argument("--state")
    p = sub.add_parser("stage"); p.add_argument("work"); p.add_argument("--name", required=True)
    p.add_argument("--rotation"); p.add_argument("--frames", nargs="*")
    p = sub.add_parser("count"); p.add_argument("work")
    a = ap.parse_args(argv)

    if a.cmd in ("fill", "plain"):
        try:
            inputs = _inputs(a)
            call = P.fill(a.family, inputs, a.tool) if a.cmd == "fill" else P.plain(a.family, a.line, inputs, a.tool)
        except P.FillError as e:
            print("refused:", file=sys.stderr)
            for pr in e.problems:
                print("  - " + pr, file=sys.stderr)
            return 2
        _emit(call, a.out)
        return 0
    if a.cmd == "plan":
        entries = yaml.safe_load(Path(a.plan).read_text())
        entries = entries.get("calls", entries) if isinstance(entries, dict) else entries
        cap, _ = C.cap_of(a.work, _cfg_cap())
        rows, tot = C.plan_table(entries, cap, C.calls_used(a.work))
        lines = ["| tool | count | jobs (calls) | generations est. | why | price rule |", "|---|---|---|---|---|---|"]
        for r in rows:
            g = r["gen"][0] if r["gen"][0] == r["gen"][1] else f"{r['gen'][0]}-{r['gen'][1]}"
            lines.append(f"| {r['tool']} | {r['count']} | {r['jobs']} | {g} | {r['why']} | {r['price']} |")
        g = tot["gen"][0] if tot["gen"][0] == tot["gen"][1] else f"{tot['gen'][0]}-{tot['gen'][1]}"
        lines.append(f"\ntotal: {tot['jobs']} calls, {g} generations; already used {tot['used']}; cap {tot['cap']}")
        lines.append("OVER THE CAP: ask the user before the first call" if tot["over"] else "under the cap")
        text = "\n".join(lines)
        Path(a.work, "plan.md").write_text(text + "\n")
        print(text)
        return 3 if tot["over"] else 0
    if a.cmd == "budget":
        ok, msg = C.budget(a.work, _cfg_cap(), a.next)
        print(("ok: " if ok else "STOP: ") + msg)
        return 0 if ok else 3
    if a.cmd == "approve":
        print(C.approve(a.work, a.cap, a.note))
        return 0
    if a.cmd == "cached":
        call = json.loads(Path(a.call).read_text())
        r = C.cached(a.work, call.get("hash"))
        print(json.dumps(r) if r else "not cached")
        return 0 if r else 1
    if a.cmd == "log":
        call = json.loads(Path(a.call).read_text())
        out = a.out[0] if a.out and len(a.out) == 1 else a.out
        try:
            r = C.log_call(a.work, call, a.job, out, a.status, a.canvas, a.note)
        except ValueError as e:
            print(str(e), file=sys.stderr)
            return 2
        print(f"logged call {r['n']:02d}: {r['tool']} ({r['template']}@v{r['template_version']}), {r['jobs']} job(s), "
              f"est {r['generations_est']} generations")
        return 0
    if a.cmd == "balance":
        print(C.log_balance(a.work, a.usd, a.generations, a.when).strip())
        return 0
    if a.cmd == "import":
        call = json.loads(Path(a.call).read_text()) if a.call else None
        path, rep = I.import_image(a.work, a.src, a.rel, call, a.job)
        print(f"{path}: {json.dumps(rep)}")
        if rep.get("halo_px"):
            print(f"warning: {rep['halo_px']} edge px close to the keyed colour at {rep['halo_box']}: look at the edge at 32x")
        return 0
    if a.cmd == "import-zip":
        call = json.loads(Path(a.call).read_text()) if a.call else None
        s = I.import_zip(a.work, a.zip, a.name, call, a.job, a.state)
        print(f"rotations: {sorted(s['rotations'])}")
        for (anim, d), fr in sorted(s["clips"].items()):
            print(f"clip {anim}/{d}: {len(fr)} frames")
        if s["missing"]:
            print(f"warning: MISSING_FRAMES.txt in {s['missing']}")
        for rel, rep in s["reports"].items():
            if rep.get("keyed") or rep.get("halo_px") or rep.get("semi_alpha_snapped"):
                print(f"  {rel}: {json.dumps(rep)}")
        return 0
    if a.cmd == "stage":
        frames = sorted((f for pat in (a.frames or []) for f in glob.glob(pat)),
                        key=lambda p: int(Path(p).stem.rsplit("-f", 1)[1].split("-")[0]) if "-f" in Path(p).stem else 0)
        u = I.stage_unit(a.work, a.name, a.rotation, frames or None)
        print(f"{u}: out/{a.name}-1x.png" + (f" + {len(frames)} frames and a contact sheet" if frames else "")
              + f"; next: rounds.py snapshot {u} 1 --name {a.name} --base")
        return 0
    if a.cmd == "count":
        rows = C.read_log(a.work)
        templ = sum(1 for r in rows if r.get("template") and r.get("template_version"))
        jobs = sum(r.get("jobs", 1) for r in rows)
        lo = sum(r["generations_est"][0] for r in rows)
        hi = sum(r["generations_est"][1] for r in rows)
        src = Path(a.work, "sources.md")
        text = src.read_text() if src.exists() else ""
        n_lines = sum(1 for l in text.splitlines() if l.startswith("- pixellab call "))
        n_tpl = sum(1 for l in text.splitlines() if l.startswith("- pixellab call ") and " | template " in l)
        print(f"calls logged {len(rows)}, with a template {templ}; jobs {jobs}; generations est {round(lo, 2)}-{round(hi, 2)}")
        print(f"sources.md: {n_lines} call lines, {n_tpl} name a template")
        return 0 if templ == len(rows) and n_lines == n_tpl else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
