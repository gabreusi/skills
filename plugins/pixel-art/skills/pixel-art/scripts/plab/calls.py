"""Cost estimates, the call cap and the call log of the PixelLab pipeline.

A *call* is one billed PixelLab job: a creation, edit or animation tool invocation counts once per
job it queues (an animation over 8 directions is 8 calls). Getters, lists and waits are free and are
not calls. The cap is `pixellab.max_calls_per_request` from config.yaml (DESIGN.md section 5);
a run asks the user before it goes over, and a yes is recorded with `approve`.

Generation prices come from the PixelLab MCP tool guide (https://api.pixellab.ai/mcp/docs,
generated 2026-12-04 13:11) and are estimates: the receipt of each call is the real price.

Log: one line per call in WORK/sources.md (human) and one JSON object in WORK/calls.jsonl.
Arguments are scrubbed: keys that look like credentials are dropped, inline images are replaced by
their sha256 and length.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import re
from pathlib import Path

FREE_PREFIXES = ("get_", "list_", "wait_for_jobs", "search_", "cancel_job", "get_balance")
SECRET_KEY = re.compile(r"token|secret|authori[sz]ation|api[_-]?key|bearer|password", re.I)
DIRECTIONS8 = ["south", "south-east", "east", "north-east", "north", "north-west", "west", "south-west"]
TEMPLATE_FRAMES = {"walking": 8, "running": 8, "full sprinting": 8, "idle breathing": 8, "punch": 8,
                   "left punch": 8, "high kick": 8, "swoop kick": 8, "two punch combo": 16, "uppercut": 8}


def _ladder(side, steps):
    for limit, g in steps:
        if side <= limit:
            return g
    return steps[-1][1]


PRO_FLASH_8 = [(88, 6), (96, 7), (128, 8), (156, 9), (180, 10), (200, 11), (208, 12), (220, 15), (236, 16), (256, 17)]
PRO_FLASH_1 = [(96, 5), (208, 6), (256, 9)]
V3_TEXT = [(90, 2), (128, 3), (156, 4), (181, 5), (202, 6), (221, 7), (239, 8), (256, 9)]
PRO_TIER = [(85, 10), (113, 15), (128, 25)]
EDIT_TIER = [(256, 10), (341, 15), (100000, 25)]


def _side(a, canvas=None):
    vals = [a.get(k) for k in ("width", "height", "size") if isinstance(a.get(k), (int, float))]
    ts = a.get("tile_size")
    if isinstance(ts, dict):
        vals += [ts.get("width", 0), ts.get("height", 0)]
    elif isinstance(ts, (int, float)):
        vals.append(ts)
    if canvas:
        vals.append(canvas)
    return max(vals) if vals else None


def jobs_of(tool, a):
    """Billed jobs one invocation queues."""
    if tool.startswith(FREE_PREFIXES):
        return 0
    if tool in ("animate_character", "animate_object"):
        d = a.get("directions")
        if d:
            return len(d)
        if tool == "animate_character" and (a.get("template_animation_id") and a.get("mode") in (None, "template")):
            return int(a.get("n_directions", 8))
        return 1 if tool == "animate_character" else int(a.get("n_directions", 1))
    return 1


def estimate(tool, a, canvas=None):
    """(low, high) generations for one invocation, and a note. `canvas`: the subject's canvas when
    the arguments do not carry it (an animation of a 128 px character: canvas=128)."""
    s = _side(a, canvas) or 64
    n = jobs_of(tool, a)
    if n == 0:
        return (0, 0), "free"
    if tool in ("create_image_pixen", "create_image_pixflux", "edit_image_pixen", "create_isometric_tile",
                "image_to_pixelart", "create_topdown_tileset", "create_sidescroller_tileset") and a.get("mode", "standard") == "standard":
        return (1, 1), "1 generation"
    if tool in ("create_topdown_tileset", "create_sidescroller_tileset"):
        g = 15 if s <= 32 else 25
        return (g, g), "pro tileset"
    if tool in ("reduce_colors", "correct_pixelart", "unzoom_image"):
        return (0.1, 0.1), "0.1 generation"
    if tool == "remove_background":
        return (0.1, 0.5), "lite or pro"
    if tool == "create_character":
        mode = a.get("mode", "v3")
        if mode == "standard":
            return (1, 1), "standard"
        if mode == "pro":
            g = _ladder(s, PRO_TIER)
            return (g, g), "pro"
        if a.get("reference_image_url") or a.get("reference_image_base64"):
            g = max(1, math.ceil(s * s * 8 / 65536))
            return (g, g), f"v3 from a reference, ceil({s}*{s}*8/65536)"
        g = _ladder(s, V3_TEXT)
        return (g, g), "v3 from text"
    if tool in ("create_character_pro_flash",) or (tool == "create_object_pro_flash" and int(a.get("n_directions", 1)) == 8):
        g = _ladder(s, PRO_FLASH_8)
        return (g, g), "pro flash, image + rotation"
    if tool in ("create_object_pro_flash", "create_image_pro_flash", "edit_image_pro_flash", "inpaint_image_pro_flash"):
        g = _ladder(s, PRO_FLASH_1)
        return (g, g), "pro flash ladder"
    if tool == "animate_character":
        mode = a.get("mode")
        if a.get("template_action"):
            frames = TEMPLATE_FRAMES.get(a["template_action"], 8)
            mode = mode or "pixminimax"
        else:
            frames = int(a.get("frame_count") or 8)
        if a.get("template_animation_id") and mode in (None, "template"):
            per = (1, 1) if s <= 92 else (1, frames)
            note = "template, 1 per direction up to ~92 px, more above (receipt)"
        elif mode == "pixminimax":
            g = 1 if frames <= 8 else min(6, math.ceil(frames / 8) * (1 if s <= 32 else 2))
            per, note = (g, g), "pixminimax, 1 per direction for 4 or 8 frames"
        elif mode == "skeleton-v3":
            per, note = (2, 4), "skeleton-v3"
        else:
            typical = {64: 1, 96: 3, 128: 4, 160: 6}.get(int(s))       # at 8 frames, guide's examples
            g8 = typical or max(1, math.ceil((s * 1.25) ** 2 * 8 / 65536))
            g = max(1, math.ceil(g8 * frames / 8))
            per, note = (g, g), "v3, ceil(w*h*frames/65536) on the generated canvas"
        return (per[0] * n, per[1] * n), f"{note}; {n} direction(s)"
    if tool == "animate_object":
        frames = int(a.get("frame_count") or 8)
        if a.get("mode") == "pixminimax":
            return (n, n), "pixminimax"
        g = max(1, math.ceil(s * s * frames / 65536))
        return (g * n, g * n), "v3"
    if tool == "create_1_direction_object":
        return (10, 15), "10 or 15 by candidate sheet size"
    if tool == "create_8_direction_object":
        g = 10 if s <= 84 else 15 if s <= 112 else 25
        return (g, g), "by longest side"
    if tool in ("inpaint_image", "edit_image", "create_character_state", "create_image_pro"):
        g = _ladder(s, EDIT_TIER)
        return (g, g), "10/15/25 by canvas"
    return (1, 25), "unknown tool: check the receipt"


# --- log -------------------------------------------------------------------------------------

def scrub(v, key=""):
    if isinstance(v, dict):
        return {k: scrub(x, k) for k, x in v.items() if not SECRET_KEY.search(k)}
    if isinstance(v, list):
        return [scrub(x, key) for x in v]
    if isinstance(v, str):
        if v.startswith("data:") or (len(v) > 200 and re.fullmatch(r"[A-Za-z0-9+/=\s]+", v)):
            return f"<image sha256:{hashlib.sha256(v.encode()).hexdigest()[:12]} len:{len(v)}>"
        if re.search(r"bearer\s+\S+", v, re.I):
            return "<removed>"
    return v


def read_log(work):
    p = Path(work) / "calls.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def calls_used(work):
    """Billed jobs logged in this work folder (failed jobs count: the cap guards against loops)."""
    return sum(r.get("jobs", 1) for r in read_log(work))


def cap_of(work, cfg_cap):
    p = Path(work) / "budget.json"
    if p.exists():
        d = json.loads(p.read_text())
        return int(d.get("cap", cfg_cap)), d
    return int(cfg_cap), None


def approve(work, cap, note):
    p = Path(work) / "budget.json"
    d = {"cap": int(cap), "note": note, "date": _dt.datetime.now().isoformat(timespec="seconds")}
    p.write_text(json.dumps(d, indent=1) + "\n")
    with open(Path(work) / "sources.md", "a") as f:
        f.write(f"- pixellab cap raised to {cap} for this request: {note} ({d['date']})\n")
    return d


def budget(work, cfg_cap, next_jobs=1):
    """(ok, message): whether `next_jobs` more billed jobs fit under the cap."""
    cap, _ = cap_of(work, cfg_cap)
    used = calls_used(work)
    if cfg_cap == 0 and cap == 0:
        return False, "the config says never call PixelLab (max_calls_per_request: 0)"
    if used + next_jobs > cap:
        return False, (f"{used} calls used + {next_jobs} next > cap {cap}: ask the user before going on "
                       f"(then: pixellab.py approve WORK --cap N --note \"what they said\")")
    return True, f"{used} used + {next_jobs} next <= cap {cap}"


def cached(work, h):
    """A logged call with the same hash and an output on disk: reuse it instead of paying again."""
    for r in reversed(read_log(work)):
        if r.get("hash") == h and r.get("status", "ok") == "ok" and r.get("out"):
            if all((Path(work) / o).exists() for o in (r["out"] if isinstance(r["out"], list) else [r["out"]])):
                return r
    return None


def log_call(work, call, job=None, out=None, status="ok", canvas=None, note=None):
    """Append one call. `call` is what prompts.fill returned (a dict with template fields)."""
    if not call.get("template") or not call.get("template_version"):
        raise ValueError("refused: a PixelLab call without a template (every call goes through pixellab.py fill)")
    work = Path(work)
    args = scrub(call["arguments"])
    jobs = jobs_of(call["tool"], call["arguments"])
    (lo, hi), why = estimate(call["tool"], call["arguments"], canvas)
    prev = read_log(work)
    rec = {"n": len(prev) + 1, "time": _dt.datetime.now().isoformat(timespec="seconds"), "tool": call["tool"],
           "template": call["template"], "template_version": call["template_version"],
           "template_status": call.get("template_status"), "hash": call.get("hash"), "jobs": jobs,
           "generations_est": [lo, hi], "job": job, "out": out, "status": status, "texts": call.get("texts", {}),
           "arguments": args, "note": note}
    with open(work / "calls.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    texts = " | ".join(f'{k}="{v}"' for k, v in rec["texts"].items()) or "(no text)"
    est = f"{lo}" if lo == hi else f"{lo}-{hi}"
    outs = ", ".join(out) if isinstance(out, list) else (out or "-")
    line = (f"- pixellab call {rec['n']:02d} | {rec['time']} | tool {rec['tool']} | template "
            f"{rec['template']}@v{rec['template_version']} | job {job or '-'} | jobs {jobs} | est {est} gen | "
            f"status {status} | out {outs} | {texts} | args {json.dumps({k: v for k, v in args.items() if k not in rec['texts']})}\n")
    with open(work / "sources.md", "a") as f:
        f.write(line)
    return rec


def log_balance(work, usd=None, generations=None, when="before"):
    t = _dt.datetime.now().isoformat(timespec="seconds")
    line = f"- pixellab balance {when} | {t} | usd {usd} | generations {generations}\n"
    with open(Path(work) / "sources.md", "a") as f:
        f.write(line)
    return line


def plan_table(entries, cap, used=0):
    """Rows and totals for a list of planned invocations: {tool, args or fields, canvas, count, why}."""
    rows, jobs, lo, hi = [], 0, 0.0, 0.0
    for e in entries:
        a = dict(e.get("args", {}))
        for k in ("directions", "template_action", "mode", "frame_count", "size", "width", "height",
                  "reference_image_url", "n_directions", "template_animation_id", "tile_size"):
            if k in e and k not in a:
                a[k] = e[k]
        if a.get("directions") == "all8":
            a["directions"] = DIRECTIONS8
        k = int(e.get("count", 1))
        j = jobs_of(e["tool"], a) * k
        (l, h), why = estimate(e["tool"], a, e.get("canvas"))
        rows.append({"tool": e["tool"], "count": k, "jobs": j, "gen": (l * k, h * k), "why": e.get("why", ""), "price": why})
        jobs += j
        lo += l * k
        hi += h * k
    return rows, {"jobs": jobs, "gen": (round(lo, 2), round(hi, 2)), "cap": cap, "used": used,
                  "over": used + jobs > cap}
