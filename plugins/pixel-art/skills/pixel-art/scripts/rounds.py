#!/usr/bin/env python3
"""rounds.py: immutable round snapshots, blind judge sets, accept-only-if-better, rollback.

Every finished round is frozen in `rounds/rN/` and a revision replaces the best version only when a
blind pairwise judge prefers it in both orders (the pair is shown twice, sides swapped). Otherwise
the best version stays and its sources are restored.

    python scripts/rounds.py snapshot WORK 1 --name knight          # freeze rounds/r1/
    python scripts/rounds.py gate WORK 1 --name knight              # judge/gate-r1/: silhouette + values, neutral name
    python scripts/rounds.py pair WORK 2 --name knight              # judge/pair-r2/: best so far vs r2, both orders
    python scripts/rounds.py decide WORK 2 --first X --second Y     # verdicts as letters as the judge wrote them
    python scripts/rounds.py best WORK                              # best round and history
    python scripts/rounds.py restore WORK 1                         # copy r1's sources back (rollback)
    python scripts/rounds.py snapshot WORK 4 --name knight --note "reopen blockout: horn too long"
    python scripts/rounds.py snapshot WORK 2 --name knight --base   # first render of the locked blockout: best by declaration
    python scripts/rounds.py findings WORK                          # findings kept and rejected, per round
    python scripts/rounds.py ship WORK [--round N] [--no-export]    # final/ = the latest snapshot (after a pair judgement: the best
                                                                    # round), then export.py copies the finished piece to the export folder

Blockouts of one stage: snapshot each as its own round under its own name (r1 knight-a, r2
knight-b, ...); `pair` then compares any round with the best one using each round's saved name.

Files a round keeps: make.py, *.py helpers, layers/, patches/*.txt, art-direction.md, critic-*.md,
check-*.txt, selfcheck-*.txt, and from out/ the 1x, 4x, silhouette, values, contact sheet, onion skin
and GIF of the piece, with its manifest and owner maps (which layer shows each pixel: export.py
builds the Aseprite layers from them). State lives in rounds/best.json: {"best": N, "history": [...]}.

When `decide` rejects a round, the patches that round added (in its snapshot, not in the best
round's) move from patches/ to patches/rejected/, so a re-render of make.py does not apply them, and
their findings (the `finding:` header line) are logged in the history; `findings` lists them, which
shows over a few pieces which kinds of finding the critic overcalls.
"""
import argparse
import json
import os
import random
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

KEEP_GLOBS = ["make.py", "*.py", "art-direction.md", "critic-*.md", "refine-*.md", "check-*.txt",
              "selfcheck-*.txt", "state.md"]
KEEP_DIRS = ["layers"]
PATCHES = "patches"
OUT_SUFFIXES = ["-1x.png", "-4x.png", "-silhouette-4x.png", "-values-4x.png", "-contact-4x.png",
                "-onion-4x.png", ".gif", "-f0-1x.png", "-owner.png"]
GREY = (140, 140, 140, 255)


def rounds_dir(work):
    return Path(work) / "rounds"


def state(work):
    p = rounds_dir(work) / "best.json"
    return json.loads(p.read_text()) if p.exists() else {"best": None, "history": []}


def save_state(work, st):
    rounds_dir(work).mkdir(parents=True, exist_ok=True)
    (rounds_dir(work) / "best.json").write_text(json.dumps(st, indent=1) + "\n")


def _patch_files(folder):
    d = Path(folder) / PATCHES
    return sorted(f.name for f in d.glob("*.txt")) if d.is_dir() else []


def _finding(path):
    for line in Path(path).read_text().splitlines()[:12]:
        if line.startswith("finding:"):
            return line.split(":", 1)[1].strip()
    return ""


def snapshot(work, n, name, note=None, base=False, out_dir="out"):
    work = Path(work)
    dst = rounds_dir(work) / f"r{n}"
    if dst.exists():
        raise SystemExit(f"rounds/r{n} exists; snapshots are immutable (use the next round number)")
    out = work / out_dir
    if not (out / f"{name}-1x.png").exists():           # checked first: never leave a half-made round
        raise SystemExit(f"{out_dir}/{name}-1x.png missing: render before snapshotting (a blockout: --out out-thumb)")
    dst.mkdir(parents=True)
    for g in KEEP_GLOBS:
        for f in work.glob(g):
            if f.is_file():
                shutil.copy2(f, dst / f.name)
    for d in KEEP_DIRS:
        if (work / d).is_dir():
            shutil.copytree(work / d, dst / d)
    pf = _patch_files(work)
    if pf:
        (dst / PATCHES).mkdir()
        for f in pf:
            shutil.copy2(work / PATCHES / f, dst / PATCHES / f)
    (dst / "out").mkdir()
    copied = 0
    for suf in OUT_SUFFIXES:
        f = out / f"{name}{suf}"
        if f.exists():
            shutil.copy2(f, dst / "out" / f.name)
            copied += 1
    for tail in ("-1x.png", "-owner.png"):            # every frame of a clip, not only frame 0
        for f in out.glob(f"{name}-f*{tail}"):
            if f.name[len(name) + 2:-len(tail)].isdigit() and not (dst / "out" / f.name).exists():
                shutil.copy2(f, dst / "out" / f.name)
                copied += tail == "-1x.png"
    man = out / "manifest.json"                       # layer names and frame times, for export.py
    if man.exists():
        try:
            if json.loads(man.read_text()).get("name") == name:
                shutil.copy2(man, dst / "out" / man.name)
        except ValueError:
            pass
    st = state(work)
    st.setdefault("names", {})[str(n)] = name       # rounds may hold different variants (blockouts a, b, c)
    if note:
        st["history"].append({"round": n, "event": "note", "note": note})
    if base and st["best"] != n:
        st["best"] = n
        st["history"].append({"round": n, "event": "base: first render of the locked blockout, best by declaration"})
    if st["best"] is None:
        st["best"] = n
        st["history"].append({"round": n, "event": "first snapshot, best by default"})
    save_state(work, st)
    print(f"rounds/r{n}: {copied} renders, best is r{st['best']}")
    return dst


def _sprite(work, n, name=None):
    name = state(work).get("names", {}).get(str(n), name)
    p = rounds_dir(work) / f"r{n}" / "out" / f"{name}-1x.png"
    if not p.exists():
        raise SystemExit(f"missing {p}")
    return Image.open(p).convert("RGBA")


MIN_LONG_SIDE = 512   # below ~200 px the model misreads images; at 4x a 16-px icon is only 64 px


def _tile(im, z=None):
    """1x and a zoom whose long side is >= MIN_LONG_SIDE, side by side on neutral grey."""
    w, h = im.size
    if z is None:
        z = min(32, max(4, -(-MIN_LONG_SIDE // max(w, h))))
    t = Image.new("RGBA", (w + 16 + w * z + 8, max(h * z, h) + 16), GREY)
    t.alpha_composite(im, (8, 8))
    t.alpha_composite(im.resize((w * z, h * z), Image.NEAREST), (w + 16, 8))
    return t.convert("RGB")


def _pair_image(a, b, z=None):
    ta, tb = _tile(a, z), _tile(b, z)
    W, H = ta.width + tb.width + 24, max(ta.height, tb.height)
    im = Image.new("RGB", (W, H), (255, 255, 255))
    im.paste(ta, (0, 0))
    im.paste(tb, (ta.width + 24, 0))
    return im


def _patch_box(work, cand, best, margin=2):
    """Union of the boxes of the patches round `cand` added, plus a margin; None without patches."""
    new = set(_patch_files(rounds_dir(work) / f"r{cand}")) - set(_patch_files(rounds_dir(work) / f"r{best}"))
    boxes = []
    for f in new:
        for line in (rounds_dir(work) / f"r{cand}" / PATCHES / f).read_text().splitlines()[:20]:
            if line.startswith("box:"):
                boxes.append([int(v) for v in line.split(":", 1)[1].split(",")])
    if not boxes:
        return None
    x0 = min(b[0] for b in boxes) - margin
    y0 = min(b[1] for b in boxes) - margin
    x1 = max(b[0] + b[2] for b in boxes) + margin
    y1 = max(b[1] + b[3] for b in boxes) + margin
    return x0, y0, x1 - x0, y1 - y0


def _crop32(im, box):
    x, y, w, h = box
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(im.width, x + w), min(im.height, y + h)
    c = im.crop((x0, y0, x1, y1))
    z = 32 if max(c.size) * 32 <= 1024 else max(8, 1024 // max(c.size))
    bg = Image.new("RGBA", c.size, GREY)
    bg.alpha_composite(c)
    return bg.resize((c.width * z, c.height * z), Image.NEAREST).convert("RGB")


def pair(work, n, name, seed=None, box=None):
    """Best-so-far vs round n, shown twice with sides swapped. Letters are random per set. When round n
    added patches (or `box` is given), each letter also gets `<letter>-crop.png`: that area at 32x."""
    st = state(work)
    if st["best"] is None:
        raise SystemExit("no best round yet: snapshot first")
    best = st["best"]
    if best == n:
        raise SystemExit(f"round {n} is already the best")
    rng = random.Random(seed if seed is not None else f"{work}:{n}")
    letters = rng.sample("ABCDEFGHJKLMNPQRSTUVWXYZ", 2)
    key = {letters[0]: best, letters[1]: n}
    if rng.random() < 0.5:
        key = {letters[0]: n, letters[1]: best}
    inv = {v: k for k, v in key.items()}
    d = Path(work) / "judge" / f"pair-r{n}"
    d.mkdir(parents=True, exist_ok=True)
    ims = {r: _sprite(work, r, name) for r in (best, n)}
    L, R = sorted(key)                              # first showing: alphabetical left
    _pair_image(ims[key[L]], ims[key[R]]).save(d / "first.png")
    _pair_image(ims[key[R]], ims[key[L]]).save(d / "second.png")
    box = box or _patch_box(work, n, best)
    for letter, r in key.items():
        _tile(ims[r]).save(d / f"{letter}.png")
        if box:
            _crop32(ims[r], box).save(d / f"{letter}-crop.png")
        rname = state(work).get("names", {}).get(str(r), name)
        sheet = rounds_dir(work) / f"r{r}" / "out" / f"{rname}-contact-4x.png"
        if sheet.exists():                          # animation: the judge also sees every frame
            shutil.copy2(sheet, d / f"{letter}-contact.png")
    (d / "key.json").write_text(json.dumps({"key": key, "first": [L, R], "second": [R, L], "best": best, "candidate": n}, indent=1) + "\n")
    crops = f" Crops of the changed area at 32x: {L}-crop.png, {R}-crop.png." if box else ""
    print(f"{d}: first.png shows {L} | {R}; second.png shows {R} | {L}. Send both to the judge separately.{crops}")
    return d, inv


def gate(work, n, name):
    """Silhouette, values and the render of round n under neutral names, for the cold 'what is it?' read."""
    import numpy as np
    im = _sprite(work, n, name)
    a = np.asarray(im)
    mask = a[..., 3] > 0
    sil = np.full(mask.shape + (4,), (205, 205, 205, 255), np.uint8)
    sil[mask] = (20, 20, 20, 255)
    rgb = a[..., :3].astype(float)
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]).astype(np.uint8)
    val = np.full(mask.shape + (4,), (150, 150, 150, 255), np.uint8)
    val[mask, 0] = val[mask, 1] = val[mask, 2] = lum[mask]
    d = Path(work) / "judge" / f"gate-r{n}"
    d.mkdir(parents=True, exist_ok=True)
    _tile(Image.fromarray(sil)).save(d / "S.png")
    _tile(Image.fromarray(val)).save(d / "V.png")
    _tile(im).save(d / "C.png")
    print(f"{d}: S.png (silhouette), V.png (values), C.png (the render): 1x + zoom each. "
          "Blockout gate: S then V. Read gate after the first full render: C alone, cold.")
    return d


def decide(work, n, first, second):
    """Accept round n only if the judge preferred it in both showings; 'tie' keeps the best."""
    d = Path(work) / "judge" / f"pair-r{n}"
    meta = json.loads((d / "key.json").read_text())
    key = {k: int(v) for k, v in meta["key"].items()}
    best, cand = meta["best"], meta["candidate"]
    votes = []
    for v in (first, second):
        v = v.strip().upper()
        votes.append(None if v in ("TIE", "T", "=") else key.get(v))
        if v not in ("TIE", "T", "=") and v not in key:
            raise SystemExit(f"verdict {v!r} is not one of {sorted(key)} or 'tie'")
    accepted = votes[0] == cand and votes[1] == cand
    st = state(work)
    entry = {"round": cand, "vs": best, "votes": votes, "accepted": accepted}
    new = sorted(set(_patch_files(rounds_dir(work) / f"r{cand}")) - set(_patch_files(rounds_dir(work) / f"r{best}")))
    if new:
        entry["patches"] = [{"patch": f, "finding": _finding(rounds_dir(work) / f"r{cand}" / PATCHES / f)} for f in new]
    if accepted:
        st["best"] = cand
    else:
        rej = Path(work) / PATCHES / "rejected"
        for f in new:
            src = Path(work) / PATCHES / f
            if src.exists():
                rej.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), rej / f"r{cand}-{f}")
        if new:
            print(f"moved {len(new)} patch(es) of r{cand} to {PATCHES}/rejected/")
    st["history"].append(entry)
    save_state(work, st)
    msg = f"r{cand} {'ACCEPTED' if accepted else 'REJECTED'} (votes {votes}); best is r{st['best']}"
    if not accepted:
        msg += f". Roll back: python scripts/rounds.py restore {work} {best}"
    print(msg)
    return accepted


def restore(work, n):
    work = Path(work)
    src = rounds_dir(work) / f"r{n}"
    if not src.exists():
        raise SystemExit(f"missing {src}")
    for f in src.iterdir():
        if f.is_file() and not f.name.startswith("critic-"):
            shutil.copy2(f, work / f.name)
    for d in KEEP_DIRS:
        if (src / d).is_dir():
            if (work / d).exists():
                shutil.rmtree(work / d)
            shutil.copytree(src / d, work / d)
    keep = set(_patch_files(src))                   # patches/rejected/ stays as it is
    for f in _patch_files(work):
        if f not in keep:
            rej = work / PATCHES / "rejected"
            rej.mkdir(parents=True, exist_ok=True)
            shutil.move(str(work / PATCHES / f), rej / f"restore-r{n}-{f}")
    for f in keep:
        (work / PATCHES).mkdir(exist_ok=True)
        shutil.copy2(src / PATCHES / f, work / PATCHES / f)
    if not (work / "make.py").exists() and (src / "out").is_dir():
        # an image-only unit (an imported or PixelLab image refined by patches): the image is the source
        (work / "out").mkdir(exist_ok=True)
        for f in (src / "out").iterdir():
            shutil.copy2(f, work / "out" / f.name)
        print(f"restored r{n}'s images to out/ (no make.py: the image is the source)")
        return
    print(f"restored sources of r{n}; re-render with make.py before going on")


def findings(work):
    """Findings each judged round carried, and whether the pair judge kept them."""
    rows = []
    for h in state(work)["history"]:
        for p in h.get("patches", []):
            rows.append((h["round"], "kept" if h.get("accepted") else "rejected", p["patch"], p["finding"]))
    for r in rows:
        print(f"r{r[0]} {r[1]:<8} {r[2]}: {r[3]}")
    if not rows:
        print("no judged patches yet")
    return rows


def ship(work, n=None):
    """Copy a round's renders to final/: round `n` when given; else the latest snapshot, unless a pair
    judgement has been run in this folder, in which case the best round it left (judging is on request:
    without it every later snapshot is the maker's own revision and the last one is the piece)."""
    st = state(work)
    if st["best"] is None:
        raise SystemExit("no rounds yet")
    if n is None:
        judged = any("votes" in h for h in st["history"])
        have = sorted(int(d.name[1:]) for d in rounds_dir(work).iterdir() if d.is_dir() and re.fullmatch(r"r\d+", d.name) and (d / "out").is_dir())
        n = st["best"] if judged or not have else have[-1]
    src = rounds_dir(work) / f"r{n}" / "out"
    if not src.is_dir():
        raise SystemExit(f"no renders in rounds/r{n}")
    dst = Path(work) / "final"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    (dst / "ROUND.txt").write_text(f"r{n}\n")
    print(f"final/ = rounds/r{n}/out ({len(list(dst.iterdir())) - 1} files)")
    return dst


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("snapshot", "gate", "pair"):
        p = sub.add_parser(c)
        p.add_argument("work"); p.add_argument("round", type=int)
        p.add_argument("--name", required=(c == "snapshot"), help="name in out/; gate and pair default to the name the round was saved with")
        if c == "snapshot":
            p.add_argument("--note", help='why this round exists, e.g. "reopen blockout: <reason>"')
            p.add_argument("--base", action="store_true", help="first full render after the locked blockout: becomes the best without a pair")
            p.add_argument("--out", default="out", help="render folder to freeze (a blockout: out-thumb)")
        if c == "pair":
            p.add_argument("--box", help="x,y,w,h to crop at 32x for the judge (default: the boxes of the round's new patches)")
    p = sub.add_parser("decide")
    p.add_argument("work"); p.add_argument("round", type=int)
    p.add_argument("--first", required=True); p.add_argument("--second", required=True)
    p = sub.add_parser("best"); p.add_argument("work")
    p = sub.add_parser("restore"); p.add_argument("work"); p.add_argument("round", type=int)
    p = sub.add_parser("findings"); p.add_argument("work")
    p = sub.add_parser("ship"); p.add_argument("work"); p.add_argument("--round", type=int, default=None)
    p.add_argument("--no-export", action="store_true", help="final/ only: do not copy the finished piece to the export folder "
                   "(a unit of a larger piece, e.g. one direction of a character)")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        snapshot(a.work, a.round, a.name, a.note, a.base, a.out)
    elif a.cmd == "gate":
        gate(a.work, a.round, a.name)
    elif a.cmd == "pair":
        pair(a.work, a.round, a.name, box=[int(v) for v in a.box.split(",")] if a.box else None)
    elif a.cmd == "decide":
        decide(a.work, a.round, a.first, a.second)
    elif a.cmd == "best":
        print(json.dumps(state(a.work), indent=1))
    elif a.cmd == "restore":
        restore(a.work, a.round)
    elif a.cmd == "findings":
        findings(a.work)
    elif a.cmd == "ship":
        ship(a.work, a.round)
        if not a.no_export:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import export
            try:
                export.run(a.work)
            except SystemExit as e:                      # final/ is made either way; say why the copy was not
                print(f"not exported: {e}")


if __name__ == "__main__":
    sys.exit(main())
