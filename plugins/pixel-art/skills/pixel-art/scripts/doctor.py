#!/usr/bin/env python3
"""doctor.py: can this machine draw, and where will the files go? Run by pixel-art-setup.

    python scripts/doctor.py [--tools yes|no]

Prints one line per check, `ok`, `warn` or `FAIL`, and exits 1 when a FAIL is there. It draws a
small test piece in a temporary folder and exports it in every format, so a broken install shows
here and not in the middle of a request. Nothing is written outside the temporary folder, and
nothing that holds credentials is read. `--tools` is what the caller sees in its own tool list
(tools named `mcp__pixellab__*`): the script cannot see the session's tools.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

ROWS = []


def row(level: str, name: str, detail: str):
    ROWS.append(level)
    print(f"{level:<4} {name}: {detail}")


def _writable(path: Path) -> tuple[bool, Path]:
    """Can `path` be written or made? Returns (yes, the folder that was tested)."""
    p = path
    while not p.exists() and p != p.parent:
        p = p.parent
    return os.access(p, os.W_OK | os.X_OK), p


def environment():
    v = sys.version_info
    row("ok" if v >= (3, 10) else "FAIL", "python", f"{v.major}.{v.minor}.{v.micro}" + ("" if v >= (3, 10) else " (3.10 or newer is needed)"))
    missing = []
    for mod, pkg in (("numpy", "numpy"), ("PIL", "pillow"), ("yaml", "pyyaml")):
        try:
            m = __import__(mod)
            row("ok", pkg, getattr(m, "__version__", "installed"))
        except ImportError:
            missing.append(pkg)
            row("FAIL", pkg, "not installed")
    venv = HERE.parent / ".venv" / "bin" / "python"
    if shutil.which("uv"):
        row("ok", "uv", shutil.which("uv") + (" (the skill's own .venv is used first)" if venv.exists() else ""))
    elif venv.exists() and not missing:
        row("ok", "uv", "not found, but the skill's own .venv has what it needs")
    else:
        row("FAIL" if missing else "warn", "uv", "not found: install it (https://docs.astral.sh/uv/), the skill runs its "
            "scripts with `uv run --with numpy --with pillow --with pyyaml python`")
    row("ok" if shutil.which("rsvg-convert") else "warn", "rsvg-convert",
        shutil.which("rsvg-convert") or "not found: only SVG layers need it (librsvg)")
    return not missing


def places():
    import scopes
    u, how = scopes.user_dir()
    ok, tested = _writable(u)
    row("ok" if ok else "FAIL", "your data folder", f"{u} ({how})" + ("" if ok else f": {tested} is not writable"))
    cfg, used = scopes.load_config()
    errs = scopes.validate_config(cfg)
    files = ", ".join(f"{s}: {p}" for s, p in used) or "no config file yet: the defaults are in force"
    row("FAIL" if errs else "ok", "config", "; ".join(errs) + f" ({files})" if errs else files)
    if errs:
        return
    d = scopes.output_dirs()
    for key, label in (("work", "work folders"), ("export", "finished pieces")):
        path = d[key]["path"]
        if path is None:
            row("ok", label, "not exported: they stay in each work folder's final/ (output.export_dir is none)")
            continue
        ok, tested = _writable(path)
        where = f"{path}" + ("/<date>-<slug>/" if key == "work" else "") + f" ({d[key]['from']})"
        row("ok" if ok else "FAIL", label, where + ("" if ok else f": {tested} is not writable"))
    out = cfg["output"]
    row("ok", "exported as", f"{', '.join(out['formats'])}; scales {', '.join(str(s) for s in out['scales'])}")
    if d["work"]["path"] is not None and Path.cwd() not in [d["work"]["path"], *d["work"]["path"].parents]:
        row("warn", "work folders", "outside the folder this session works in: Claude Code may ask before each file it writes there")


def drawing():
    """Draw, snapshot, ship and export a test piece in a temporary folder; compare what comes back."""
    import numpy as np
    from PIL import Image, features
    import export
    import rounds
    import work as workmod
    from pixkit import Piece, Roles, aseprite

    tmp = Path(tempfile.mkdtemp(prefix="pixel-art-doctor-"))
    try:
        env = {"HOME": str(tmp), "PIXEL_ART_HOME": str(tmp / "data")}
        w = workmod.new("doctor", env=env, cwd=tmp)
        r = Roles()
        r.ramp("body", L=[0.35, 0.6, 0.8])
        r.set_hue("body", hue=30, chroma=0.1, hue_shift=-10)
        r.add("ink", L=0.12)
        p = Piece(16, 16, r, frames=2, name="doctor", durations=[100, 200])
        a = p.layer("body", z=0)
        a.buf[4:12, 4:12] = r.id("body.1")
        b = p.layer("eye", z=5, animated=True)
        b.buf[0][6, 6] = r.id("ink")
        b.buf[1][6, 7] = r.id("ink")
        p.export(w / "out")
        silent = lambda *_: None  # noqa: E731
        stdout, sys.stdout = sys.stdout, open(os.devnull, "w")
        try:
            rounds.snapshot(w, 1, "doctor")
            rounds.ship(w)
        finally:
            sys.stdout.close()
            sys.stdout = stdout
        res = export.run(w, formats=list(export.scopes.FORMATS), scales=[1, "preview"], env=env, log=silent)
        frames = [np.asarray(Image.open(w / "final" / f"doctor-f{i}-1x.png").convert("RGBA")) for i in range(2)]
        made = {f.name for f in res["files"]}
        row("ok", "draw and render", f"a 16 px test piece, 2 frames, {len(list((w / 'out').iterdir()))} files")
        ase = aseprite.read(res["dir"] / "doctor.aseprite")
        same = all((x == y).all() for x, y in zip(ase["frames"], frames)) and ase["durations"] == [100, 200]
        row("ok" if same else "FAIL", "aseprite", "layers " + ", ".join(ase["layers"]) + "; frames and times read back "
            + ("the same" if same else "DIFFERENT from the render"))
        gif = Image.open(res["dir"] / "doctor.gif")
        row("ok" if gif.n_frames == 2 else "FAIL", "gif", f"{gif.n_frames} frames at {gif.size[0]}x{gif.size[1]}")
        if "doctor.webp" in made:
            row("ok", "webp", "animated, lossless")
        else:
            row("warn", "webp", ("not written: " + "; ".join(n for n in res["notes"] if "webp" in n)) if features.check("webp")
                else "this Pillow build has no WebP: the other formats are not affected")
        row("ok" if {"doctor-sheet.png", "doctor-sheet.json", "doctor-frames"} <= made else "FAIL", "sheet and frames",
            "sprite sheet with its JSON, numbered frames")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def knowledge():
    sheets = list((HERE.parent / "constructions").glob("*.yaml"))
    row("ok" if sheets else "warn", "construction sheets", f"{len(sheets)} shipped with the plugin")
    lib = HERE.parent.parent / "pixel-art-library" / "index.json"
    row("ok" if lib.exists() else "warn", "craft library", "found" if lib.exists() else f"index not found at {lib}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tools", choices=("yes", "no"), help="are the PixelLab MCP tools (Claude Code: mcp__pixellab__*) in the session's tool list")
    a = ap.parse_args(argv)
    can_draw = environment()
    try:
        places()
    except Exception as e:  # noqa: BLE001  (a broken config file must not hide the other checks)
        row("FAIL", "config", f"{type(e).__name__}: {e}")
    if can_draw:
        try:
            drawing()
        except Exception as e:  # noqa: BLE001
            row("FAIL", "draw and render", f"{type(e).__name__}: {e}")
        knowledge()
    if a.tools:
        row("ok", "PixelLab", "connected (an option: used only when a request asks for it, or as your saved mode)" if a.tools == "yes"
            else "not connected (optional: drawing by hand needs no account)")
    fails, warns = ROWS.count("FAIL"), ROWS.count("warn")
    print(f"\n{'ready' if not fails else 'NOT ready'}: {fails} failed, {warns} warning(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
