"""Import PixelLab output into a work folder.

Every file lands twice: an untouched copy in WORK/raw/ (never edited: the raw side of every pair
judgement) and the working copy in WORK/out/ under the names the rest of the skill expects:

    out/<name>-<dir>-1x.png                     a rotation (direction)
    out/<name>-<anim>-<dir>-f<N>-1x.png         frame N of an animation clip, from 0
    out/<name>-<anim>-<dir>-1x.png              frame 0 again (what rounds.py snapshots)
    out/<name>-<anim>-<dir>-contact-4x.png      the clip's frames side by side (the pair judge sees it)

Each raw file has a sidecar `.json` (tool, scrubbed arguments, job id, source member, sha256, date,
keying and edge report). Backgrounds: a transparent image is kept; an opaque one is keyed out from
its border colour (flood fill from the edges, so an interior pixel of that colour stays), and the
edge is checked for a halo of near-background pixels. Semi-transparent pixels are snapped to 0/255.

PixelLab ZIP layouts (MCP tool guide, 2026-12-04): characters `<state>/rotations/<direction>.png`
and `<state>/animations/<name>/<direction>/frame_NNN.png` plus `metadata.json`; objects the same
without the state folder.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import io
import json
import re
import zipfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

from pixkit.color import srgb_to_oklab
from pixkit.imaging import contact

from .calls import scrub

DIRS = ("south", "south-east", "east", "north-east", "north", "north-west", "west", "south-west")
KEY_TOL = 0.04          # OKLab distance to the border colour that the flood fill removes
HALO_TOL = 0.10         # an edge pixel this close to the keyed colour is reported as halo


def _rgba(im):
    return np.asarray(im.convert("RGBA")).copy()


def snap_alpha(a):
    semi = int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum())
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    a[a[..., 3] == 0] = 0
    return a, semi


def key_background(a, tol=KEY_TOL):
    """Remove an opaque flat background. Returns (image, report). The key colour is the most common
    border colour; it is removed by a 4-connected flood fill from the border within `tol`."""
    if (a[..., 3] == 0).any():
        return a, {"keyed": False, "reason": "already transparent"}
    h, w = a.shape[:2]
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])[:, :3]
    cols, counts = np.unique(border, axis=0, return_counts=True)
    key = cols[counts.argmax()]
    share = counts.max() / len(border)
    if share < 0.6:
        return a, {"keyed": False, "reason": f"border is not one colour ({share:.0%} {key.tolist()}): cut out by hand or use remove_background"}
    lab = srgb_to_oklab(a[..., :3].reshape(-1, 3).astype(float)).reshape(h, w, 3)
    klab = srgb_to_oklab(key[None].astype(float))[0]
    near = np.linalg.norm(lab - klab, axis=2) < tol
    seen = np.zeros((h, w), bool)
    q = deque((y, x) for y in range(h) for x in (0, w - 1) if near[y, x])
    q.extend((y, x) for x in range(w) for y in (0, h - 1) if near[y, x])
    for y, x in q:
        seen[y, x] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and near[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    out = a.copy()
    out[seen] = 0
    dist = np.linalg.norm(lab - klab, axis=2)
    opaque = out[..., 3] > 0
    clear = ~opaque
    edge = opaque & (np.pad(clear, 1)[:-2, 1:-1] | np.pad(clear, 1)[2:, 1:-1] | np.pad(clear, 1)[1:-1, :-2] | np.pad(clear, 1)[1:-1, 2:])
    halo = edge & (dist < HALO_TOL)
    ys, xs = np.nonzero(halo)
    return out, {"keyed": True, "key": "#%02x%02x%02x" % tuple(int(v) for v in key), "removed_px": int(seen.sum()),
                 "edge_px": int(edge.sum()), "halo_px": int(halo.sum()),
                 "halo_box": [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)] if len(xs) else None}


def prepare(img):
    """Image -> (RGBA array, report): alpha snapped, an opaque background keyed out."""
    a = _rgba(img)
    a, semi = snap_alpha(a)
    a, rep = key_background(a)
    rep["semi_alpha_snapped"] = semi
    rep["size"] = [a.shape[1], a.shape[0]]
    rep["colors"] = int(len(np.unique(a[a[..., 3] > 0].reshape(-1, 4), axis=0))) if (a[..., 3] > 0).any() else 0
    return a, rep


def _write(work, rel, arr, meta):
    work = Path(work)
    raw = work / "raw" / rel
    out = work / "out" / rel
    for p in (raw, out):
        p.parent.mkdir(parents=True, exist_ok=True)
    if raw.exists():
        same = np.array_equal(np.asarray(Image.open(raw).convert("RGBA")), arr)
        if same:
            return None                                  # already imported (a later ZIP of the same character)
        raise FileExistsError(f"{raw} exists with other pixels: raw imports are immutable (use another name)")
    Image.fromarray(arr, "RGBA").save(raw)
    Image.fromarray(arr, "RGBA").save(out)
    meta = {**meta, "file": str(Path("raw") / rel), "sha256": hashlib.sha256(arr.tobytes()).hexdigest(),
            "date": _dt.date.today().isoformat()}
    raw.with_suffix(".json").write_text(json.dumps(meta, indent=1) + "\n")
    return out


def import_image(work, src, rel, call=None, job=None, extra=None):
    """One image (path or bytes) to raw/<rel> and out/<rel>. Returns (out path, report)."""
    im = Image.open(io.BytesIO(src) if isinstance(src, (bytes, bytearray)) else src)
    arr, rep = prepare(im)
    meta = {"tool": (call or {}).get("tool"), "template": (call or {}).get("template"),
            "template_version": (call or {}).get("template_version"),
            "arguments": scrub((call or {}).get("arguments", {})),
            "job": job, "source": str(src) if not isinstance(src, (bytes, bytearray)) else (extra or {}).get("member"),
            "import": rep, **(extra or {})}
    out = _write(work, rel, arr, meta)
    if out is None:
        rep["already_imported"] = True
        out = Path(work) / "out" / rel
    return out, rep


def parse_member(name):
    """('rotation', state, dir, None, None) or ('frame', state, dir, anim, n) for a ZIP member."""
    parts = Path(name).parts
    if not name.endswith(".png"):
        return None
    if "rotations" in parts:
        i = parts.index("rotations")
        d = Path(parts[-1]).stem
        if d in DIRS and i + 2 == len(parts):
            return ("rotation", "/".join(parts[:i]) or None, d, None, None)
    if "animations" in parts:
        i = parts.index("animations")
        if len(parts) == i + 4:
            anim, d, f = parts[i + 1], parts[i + 2], Path(parts[i + 3]).stem
            m = re.fullmatch(r"frame_(\d+)", f)
            if m and d in DIRS:
                return ("frame", "/".join(parts[:i]) or None, d, anim, int(m.group(1)))
    return None


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "x"


def import_zip(work, zpath, name, call=None, job=None, state=None, anim_names=None, z=4):
    """A character or object ZIP. Returns a summary {rotations: {dir: path}, clips: {(anim, dir): [paths]}}."""
    work = Path(work)
    rot, clips, reports, missing = {}, {}, {}, []
    with zipfile.ZipFile(zpath) as zf:
        members = sorted(zf.namelist())
        missing = [m for m in members if m.endswith("MISSING_FRAMES.txt")]
        states = sorted({p[1] for p in (parse_member(m) for m in members) if p} - {None})
        if state is None and len(states) > 1:
            raise ValueError(f"ZIP holds several states {states}: pass state=")
        for m in members:
            p = parse_member(m)
            if not p or (state and p[1] != state):
                continue
            kind, _, d, anim, n = p
            if kind == "rotation":
                rel = f"{name}-{d}-1x.png"
                rot[d], reports[rel] = import_image(work, zf.read(m), rel, call, job, {"member": m, "direction": d})
            else:
                a = (anim_names or {}).get(anim, slug(anim))
                rel = f"{name}-{a}-{d}-f{n}-1x.png"
                path, reports[rel] = import_image(work, zf.read(m), rel, call, job,
                                                  {"member": m, "direction": d, "animation": anim, "frame": n})
                clips.setdefault((a, d), []).append((n, path))
    for (a, d), fr in clips.items():
        fr.sort()
        clips[(a, d)] = [p for _, p in fr]
        frames = [Image.open(p).convert("RGBA") for p in clips[(a, d)]]
        sizes = {f.size for f in frames}
        if len(sizes) > 1:
            raise ValueError(f"clip {a}/{d}: frames differ in size {sizes}")
        frames[0].save(work / "out" / f"{name}-{a}-{d}-1x.png")
        contact(frames, z).save(work / "out" / f"{name}-{a}-{d}-contact-{z}x.png")
    return {"rotations": rot, "clips": clips, "reports": reports, "missing": missing}


def stage_unit(work, name, rotation=None, frames=None, z=4):
    """A refine unit: WORK/refine/<name>/out/<name>-1x.png (+ -fN-1x.png and contact sheet), so that
    rounds.py, patch.py and the judge run on one direction at a time. Round 1 is the raw import."""
    import shutil
    u = Path(work) / "refine" / name
    (u / "out").mkdir(parents=True, exist_ok=True)
    src0 = rotation or frames[0]
    shutil.copy2(src0, u / "out" / f"{name}-1x.png")
    if frames:
        ims = []
        for i, f in enumerate(frames):
            shutil.copy2(f, u / "out" / f"{name}-f{i}-1x.png")
            ims.append(Image.open(f).convert("RGBA"))
        contact(ims, z).save(u / "out" / f"{name}-contact-{z}x.png")
    return u
