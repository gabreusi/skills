#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10", "numpy>=1.26", "pyyaml>=6"]
# ///
"""Deterministic measurements for the pixel-art analysis pipeline.

Subcommands
  measure <input> --out DIR    recover the native pixel grid, palette, value, structure and
                               animation metrics; write DIR/metrics.json and DIR/derived/*.png
  zoom DIR --box x,y,w,h       enlarged crop of the native image with a pixel grid and rulers
  stats DIR --box x,y,w,h      colors inside a box and the tight box of its non-background pixels
  track DIR --box x,y,w,h      one moving region of an animation: per-frame box and centroid, period,
                               travel per cycle and bob; writes DIR/track.json and DIR/track/<name>.*
  selftest                     synthetic round trips (PNG, JPEG, GIF) of the measurements
  schema                       sheet.md front-matter template, controlled vocabulary, required headings
  check DIR                    validate DIR/sheet.md (keys, values, headings, hex, boxes, crops, evidence tags)
  index ROOT                   build ROOT/INDEX.md and ROOT/index.jsonl from ROOT/<collection>/<slug>/sheet.md
  plan INPUT... [--root DIR]   output folder and state of each input (new, partial, complete, not-media)

Coordinates are native-pixel coordinates (0-based, origin top-left) of DIR/derived/native.png,
or of DIR/derived/frames/NNN.png with --frame. Inputs: PNG, GIF, WebP, JPEG, BMP and any video
ffmpeg reads. Run with `uv run measure_art.py ...` (dependencies are declared above).
Every heuristic here is a hint for a human or agent to confirm by looking; none is a verdict.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageSequence

VERSION = "1.5.0"
LOSSLESS_FORMATS = {"PNG", "GIF", "BMP", "TGA", "TIFF", "PPM"}
# the sibling pixel-art skill ships the reference palettes (plugin layout: skills/<name>/scripts/this file)
DEFAULT_PALETTES_DIR = Path(__file__).resolve().parents[2] / "pixel-art" / "palettes"
VIEW_MAX = 1400          # longest side of view images, in display pixels
RARE_SHARE = 0.001       # palette colors under this pixel share are flagged "rare"
ABSORB_VISIBLE_SHARE = 0.003   # an absorbed color with at least this share and a distinct hue/value is flagged
LOSSY_MERGE = 0.03       # OKLab distance used to merge compression noise into one color
MERGE_SWEEP = (0.02, 0.03, 0.04)   # lossy sources: palette size at each, to expose threshold sensitivity
RGB_MERGE = 6            # also merge when no channel differs by more than this (OKLab inflates tiny
                         # differences near black: #010000 is 0.042 from #000000)
FRAME_DELTA = 0.1        # lossy sources: frame changes between colors closer than this (OKLab) are noise
DEDUPE_SHARE = 0.02      # lossy sources: frames differing in at most this share of the moving area are one
MAX_LISTED_COLORS = 160  # palette rows written to metrics.json (most used first)


# ----------------------------------------------------------------------------- color

def srgb_to_oklab(rgb: np.ndarray) -> np.ndarray:
    c = rgb.astype(np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]
    l_ = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m_ = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s_ = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    ], axis=-1)


def lch(lab: np.ndarray):
    chroma = np.hypot(lab[..., 1], lab[..., 2])
    hue = (np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) + 360.0) % 360.0
    return lab[..., 0], chroma, hue


def to_hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb[:3])


def hue_diff(a: float, b: float) -> float:
    """Signed shortest difference b - a in degrees."""
    return (b - a + 180.0) % 360.0 - 180.0


def r3(x) -> float:
    return float(round(float(x), 3))


# ----------------------------------------------------------------------------- input

class FrameSource:
    """Random access to the frames of an image, animation or video, as RGBA uint8 arrays."""

    def __init__(self, path: Path, max_frames: int, workdir: Path):
        self.path = path
        self.info: dict = {"path": str(path), "bytes": path.stat().st_size, "sha256": sha256(path)}
        self._pil = None
        self._files: list[Path] = []
        self.durations: list[int] = []
        try:
            im = Image.open(path)
            im.load()
            self._pil = im
            n = getattr(im, "n_frames", 1)
            self.info.update(container="image", format=im.format, mode=im.mode,
                             size=list(im.size), frames_in_file=n)
            self.count = min(n, max_frames)
            for i in range(self.count):
                im.seek(i)
                self.durations.append(int(im.info.get("duration", 0) or 0))
            im.seek(0)
            self.lossy = im.format not in LOSSLESS_FORMATS
        except Exception:
            self._open_video(path, max_frames, workdir)
        self.info["frames_read"] = self.count
        self.info["truncated"] = self.info.get("frames_in_file", self.count) > self.count

    def _open_video(self, path: Path, max_frames: int, workdir: Path):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise SystemExit("error: input is not an image and ffmpeg/ffprobe are not installed")
        # stdin is closed for ffmpeg/ffprobe: ffmpeg otherwise reads it and swallows the input of
        # callers that pipe file lists into a loop
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,avg_frame_rate,r_frame_rate,nb_frames,codec_name",
             "-show_entries", "format=duration,format_name", "-of", "json", str(path)],
            capture_output=True, text=True, stdin=subprocess.DEVNULL)
        probe = json.loads(r.stdout or "{}") if r.returncode == 0 else {}
        if not probe.get("streams"):
            raise SystemExit(f"error: {path} is neither an image nor a video; nothing to measure")
        st = probe["streams"][0]
        num, den = (st.get("avg_frame_rate") or st.get("r_frame_rate") or "0/1").split("/")
        fps = float(num) / float(den) if float(den) else 0.0
        if fps <= 0:
            num, den = st.get("r_frame_rate", "10/1").split("/")
            fps = float(num) / float(den)
        out = workdir / "_video_frames"
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-frames:v", str(max_frames),
                        "-fps_mode", "passthrough", str(out / "f_%05d.png")], check=True,
                       stdin=subprocess.DEVNULL)
        self._files = sorted(out.glob("f_*.png"))
        self.count = len(self._files)
        if self.count == 0:
            raise SystemExit("error: ffmpeg decoded no frames")
        self.durations = [int(round(1000.0 / fps))] * self.count
        nb = int(st.get("nb_frames") or 0) or None
        self.info.update(container="video", format=probe["format"].get("format_name"),
                         codec=st.get("codec_name"), size=[st["width"], st["height"]],
                         fps=r3(fps), duration_s=r3(float(probe["format"].get("duration", 0))),
                         frames_in_file=nb or self.count)
        self.lossy = True
        self._tmp = out

    def get(self, i: int) -> np.ndarray:
        if self._pil is not None:
            self._pil.seek(i)
            return np.asarray(self._pil.convert("RGBA")).copy()
        with Image.open(self._files[i]) as im:
            return np.asarray(im.convert("RGBA")).copy()

    def cleanup(self):
        if self._files:
            shutil.rmtree(self._tmp, ignore_errors=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_box(text: str) -> tuple[int, int, int, int]:
    x, y, w, h = (int(round(float(v))) for v in text.split(","))
    if w <= 0 or h <= 0:
        raise SystemExit("error: box width and height must be positive")
    return x, y, w, h


def apply_crop(arr: np.ndarray, box):
    if box is None:
        return arr
    x, y, w, h = box
    H, W = arr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        raise SystemExit("error: crop box lies outside the image")
    return arr[y0:y1, x0:x1]


def uniform_border_box(arr: np.ndarray, tol: int = 12):
    """Box [x, y, w, h] left after trimming rows/columns that match the corner color."""
    a = arr.astype(np.int16)
    H, W = a.shape[:2]
    ref = a[0, 0]

    def uniform(sl):
        return np.abs(sl - ref).max() <= tol

    top = 0
    while top < H - 1 and uniform(a[top]):
        top += 1
    bottom = H
    while bottom - 1 > top and uniform(a[bottom - 1]):
        bottom -= 1
    left = 0
    while left < W - 1 and uniform(a[top:bottom, left]):
        left += 1
    right = W
    while right - 1 > left and uniform(a[top:bottom, right - 1]):
        right -= 1
    if (top, left, bottom, right) == (0, 0, H, W):
        return None
    return [int(left), int(top), int(right - left), int(bottom - top)]


def border_sides(box, H, W):
    """Sides a uniform border was trimmed from, and whether that looks like a mat or padding (three or
    four sides, or two opposite sides of similar width: letterbox) rather than flat sky, road or floor
    touching one edge."""
    if not box:
        return [], False
    x, y, w, h = box
    widths = {"top": y, "bottom": H - y - h, "left": x, "right": W - x - w}
    sides = [k for k, v in widths.items() if v > 0]
    pair = (set(sides) in ({"top", "bottom"}, {"left", "right"}) and
            max(widths[k] for k in sides) <= 1.5 * min(widths[k] for k in sides) + 2)
    return sides, len(sides) >= 3 or pair


# ----------------------------------------------------------------------------- grid

def edge_profiles(arr: np.ndarray, thresh: int = 24):
    """Edge energy per column/row boundary from the largest channel difference (RGBA)."""
    a = arr.astype(np.int16)
    dx = np.abs(a[:, 1:] - a[:, :-1]).max(axis=2)
    dy = np.abs(a[1:] - a[:-1]).max(axis=2)
    px = np.where(dx > thresh, dx, 0).sum(axis=0).astype(np.float64)
    py = np.where(dy > thresh, dy, 0).sum(axis=1).astype(np.float64)
    return px, py


def luma_profiles(arr: np.ndarray, thresh: float = 24.0):
    """Same from alpha-weighted luma plus alpha: robust to video chroma subsampling."""
    a = arr.astype(np.float64)
    alpha = a[..., 3] / 255.0
    y = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) * alpha + a[..., 3] * 0.5
    dx = np.abs(np.diff(y, axis=1))
    dy = np.abs(np.diff(y, axis=0))
    return np.where(dx > thresh, dx, 0).sum(axis=0), np.where(dy > thresh, dy, 0).sum(axis=1)


def lattice_scores(profile: np.ndarray, periods: np.ndarray):
    pos = np.arange(1, len(profile) + 1, dtype=np.float64)   # boundary before pixel j+1
    nz = profile > 0
    pos, w = pos[nz], profile[nz]
    tot = w.sum()
    scores = np.zeros(len(periods))
    phases = np.zeros(len(periods))
    if tot <= 0:
        return scores, phases
    for s in range(0, len(periods), 128):
        p = periods[s:s + 128, None]
        ang = 2.0 * np.pi * pos[None, :] / p
        re = (w * np.cos(ang)).sum(axis=1)
        im = (w * np.sin(ang)).sum(axis=1)
        scores[s:s + 128] = np.hypot(re, im) / tot
        phases[s:s + 128] = np.arctan2(im, re)
    return scores, phases


def local_maxima(periods, sc, floor):
    return [i for i in range(1, len(periods) - 1)
            if periods[i] >= 1.5 and sc[i] >= sc[i - 1] and sc[i] >= sc[i + 1] and sc[i] >= floor]


def prominence(periods, sc, i) -> float:
    """Peak score over the 90th percentile of scores away from the peak and its sub-multiples."""
    p = periods[i]
    keep = periods >= 1.5
    for k in range(1, 9):
        keep &= np.abs(periods - p / k) > 0.05 * p / k
    rest = sc[keep]
    floor = float(np.percentile(rest, 90)) if rest.size else 0.0
    return float(sc[i]) / max(floor, 1e-6)


def choose(periods, sc):
    """Largest period whose lattice score is within 85% of the best one (finer lattices of the
    true grid score as high as the grid itself; coarser ones cancel out). A weak but sharp peak
    (blurred or resampled uploads) is accepted when it stands far above the background."""
    usable = periods >= 1.5
    if not usable.any():
        return None, 0.0, 0.0
    ib = int(np.argmax(np.where(usable, sc, -1)))
    best = float(sc[ib])
    prom = prominence(periods, sc, ib)
    if best < 0.5 and not (best >= 0.12 and prom >= 4.0):
        return None, best, prom
    cand = local_maxima(periods, sc, 0.85 * best) or [ib]
    return max(cand, key=lambda k: periods[k]), best, prom


def snap(p: float) -> float:
    return float(round(p)) if abs(p - round(p)) <= 0.03 and round(p) >= 2 else p


def detect_grid(arr: np.ndarray, lossy: bool) -> dict:
    """Lattice search on a luma profile and on an RGBA profile. Lossy sources (JPEG, video) use luma
    first: their chroma is subsampled in 2x2 blocks, which fakes a 2-px grid in the RGBA profile."""
    luma = detect_grid_profiles(*luma_profiles(arr), "luma")
    if lossy and luma["scale_x"] > 1:
        return luma
    rgba = detect_grid_profiles(*edge_profiles(arr), "rgba")
    if lossy and rgba["scale_x"] == 2.0 and rgba["score"] < 0.75:
        rgba = dict(rgba, scale_x=1.0, scale_y=1.0, offset_x=0.0, offset_y=0.0,
                    rejected="2-px grid from chroma subsampling, not from the art")
    found = [luma, rgba]
    with_grid = [r for r in found if r["scale_x"] > 1 or r["scale_y"] > 1]
    return max(with_grid or found, key=lambda r: r["score"])


def detect_grid_profiles(px: np.ndarray, py: np.ndarray, method: str) -> dict:
    n = max(len(px), len(py)) + 1
    pmax = min(64.0, n / 3.0)
    none = {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "score": 0.0,
            "score_x": 0.0, "score_y": 0.0, "prominence": 0.0, "profile": method,
            "coarser_grids_partially_present": []}
    if pmax < 1.5 or (px.sum() <= 0 and py.sum() <= 0):
        return none
    periods = np.round(np.arange(1.0, pmax + 1e-9, 0.01), 2)
    scx, phx = lattice_scores(px, periods)
    scy, phy = lattice_scores(py, periods)
    wx, wy = px.sum(), py.sum()
    mode = "y" if wx < 0.05 * wy else "x" if wy < 0.05 * wx else "both"   # an axis with almost no edges is ignored
    comb = {"x": scx, "y": scy, "both": np.minimum(scx, scy)}[mode]
    i, best, prom = choose(periods, comb)
    res = dict(none, score=r3(best), prominence=r3(min(prom, 999)))
    if i is not None:
        p = snap(float(periods[i]))
        s_x, ph_x = lattice_scores(px, np.array([p]))
        s_y, ph_y = lattice_scores(py, np.array([p]))
        score = {"x": s_x[0], "y": s_y[0], "both": min(s_x[0], s_y[0])}[mode]
        res.update(scale_x=r3(p), scale_y=r3(p), score_x=r3(s_x[0]), score_y=r3(s_y[0]),
                   offset_x=r3((ph_x[0] / (2 * np.pi) * p) % p), offset_y=r3((ph_y[0] / (2 * np.pi) * p) % p),
                   score=r3(score))
        res["coarser_grids_partially_present"] = [
            {"scale": r3(snap(float(periods[k]))), "score": r3(comb[k])}
            for k in local_maxima(periods, comb, 0.55) if periods[k] > p * 1.5][:4]
        return res
    # no common square grid: try each axis on its own (non-square pixels, stretched uploads)
    ix, bx, _ = choose(periods, scx)
    iy, by, _ = choose(periods, scy)
    if ix is not None and iy is not None and min(bx, by) >= 0.85:
        sx, sy = snap(float(periods[ix])), snap(float(periods[iy]))
        res.update(scale_x=r3(sx), scale_y=r3(sy), score_x=r3(scx[ix]), score_y=r3(scy[iy]),
                   offset_x=r3((phx[ix] / (2 * np.pi) * sx) % sx), offset_y=r3((phy[iy] / (2 * np.pi) * sy) % sy),
                   score=r3(min(scx[ix], scy[iy])))
    return res


def cell_axis(n: int, s: float, o: float):
    """Cell centers along one axis and the first cell index."""
    if s <= 1.0:
        return np.arange(n, dtype=np.float64) + 0.5, 0
    k0 = math.ceil((-o - 0.5 * s) / s)
    k1 = math.floor((n - o - 0.5 * s) / s - 1e-9)
    ks = np.arange(k0, k1 + 1)
    return o + (ks + 0.5) * s, k0


def reconstruct(arr: np.ndarray, g: dict) -> np.ndarray:
    H, W = arr.shape[:2]
    cx, _ = cell_axis(W, g["scale_x"], g["offset_x"])
    cy, _ = cell_axis(H, g["scale_y"], g["offset_y"])
    if g["scale_x"] <= 1 and g["scale_y"] <= 1:
        return arr.copy()
    fx = [-0.25, 0.0, 0.25] if g["scale_x"] >= 3 else [0.0]
    fy = [-0.25, 0.0, 0.25] if g["scale_y"] >= 3 else [0.0]
    samples = []
    for dy in fy:
        ys = np.clip(np.floor(cy + dy * g["scale_y"]).astype(int), 0, H - 1)
        for dx in fx:
            xs = np.clip(np.floor(cx + dx * g["scale_x"]).astype(int), 0, W - 1)
            samples.append(arr[ys][:, xs])
    return np.median(np.stack(samples), axis=0).round().astype(np.uint8)


def reconstruction_error(arr: np.ndarray, native: np.ndarray, g: dict):
    H, W = arr.shape[:2]
    if g["scale_x"] <= 1 and g["scale_y"] <= 1:
        return None, None
    step = 2 if H * W > 3_000_000 else 1
    ys = np.arange(0, H, step)
    xs = np.arange(0, W, step)
    _, kx0 = cell_axis(W, g["scale_x"], g["offset_x"])
    _, ky0 = cell_axis(H, g["scale_y"], g["offset_y"])
    ix = np.clip(np.floor((xs - g["offset_x"]) / g["scale_x"]).astype(int) - kx0, 0, native.shape[1] - 1)
    iy = np.clip(np.floor((ys - g["offset_y"]) / g["scale_y"]).astype(int) - ky0, 0, native.shape[0] - 1)
    pred = native[iy][:, ix]
    src = arr[ys][:, xs]
    err = np.linalg.norm(srgb_to_oklab(src[..., :3]) - srgb_to_oklab(pred[..., :3]), axis=-1)
    err = np.where((src[..., 3] >= 128) != (pred[..., 3] >= 128), 1.0, err)
    return err, {"mean": r3(err.mean()), "share_above_0.1": r3((err > 0.1).mean()),
                 "sampling_step": step}


def grid_confidence(score: float, err_mean, scale: float, override: bool = False) -> str:
    if scale <= 1:
        return "none"
    if override:
        return "forced by --scale"
    level = "high" if score >= 0.9 else "medium" if score >= 0.75 else "low"
    if err_mean is not None and err_mean > 0.06:
        level = {"high": "medium", "medium": "low", "low": "low"}[level]
    return level


# ----------------------------------------------------------------------------- palette

class Palette:
    def __init__(self, natives: list[np.ndarray], merge: float):
        px = np.concatenate([n.reshape(-1, 4) for n in natives])
        px = px[px[:, 3] >= 128][:, :3]
        if len(px) == 0:
            raise SystemExit("error: the native image has no opaque pixels")
        keys = (px[:, 0].astype(np.uint32) << 16) | (px[:, 1].astype(np.uint32) << 8) | px[:, 2]
        uk, counts = np.unique(keys, return_counts=True)
        order = np.argsort(-counts, kind="stable")
        uk, counts = uk[order], counts[order]
        rgb = np.stack([(uk >> 16) & 255, (uk >> 8) & 255, uk & 255], axis=1).astype(np.uint8)
        lab = srgb_to_oklab(rgb)
        self.raw_unique = int(len(uk))
        self.merge = merge
        assign = np.empty(len(uk), dtype=np.int64)
        if merge <= 0:
            assign[:] = np.arange(len(uk))
            reps = list(range(len(uk)))
        else:
            centers: list[np.ndarray] = []
            center_rgb: list[np.ndarray] = []
            reps = []
            rgb_i16 = rgb.astype(np.int16)
            for i in range(len(uk)):
                if centers:
                    d = np.linalg.norm(np.asarray(centers) - lab[i], axis=1)
                    near_rgb = np.abs(np.asarray(center_rgb) - rgb_i16[i]).max(axis=1) <= RGB_MERGE
                    j = int(np.argmin(np.where(near_rgb, -1.0, d)))
                    if d[j] < merge or near_rgb[j]:
                        assign[i] = j
                        continue
                centers.append(lab[i])
                center_rgb.append(rgb_i16[i])
                reps.append(i)
                assign[i] = len(reps) - 1
        self.absorbed = []
        self.absorbed_visible = []
        if merge > 0:
            # Second pass for lossy sources: compression shifts the chroma of small or busy areas, so a
            # minor cluster close to a major color is taken as that color (each absorption is reported).
            ccount = np.bincount(assign, weights=counts, minlength=len(reps))
            share = ccount / ccount.sum()
            major = np.nonzero(share >= 0.015)[0]
            remap = np.arange(len(reps))
            if len(major):
                for j in np.nonzero(share < 0.015)[0].tolist():
                    d = np.linalg.norm(lab[[reps[m] for m in major]] - lab[reps[j]], axis=1)
                    near_rgb = np.abs(rgb[[reps[m] for m in major]].astype(np.int16)
                                      - rgb[reps[j]].astype(np.int16)).max(axis=1) <= 2 * RGB_MERGE
                    jj = int(np.argmin(np.where(near_rgb, -1.0, d)))
                    if d[jj] < 2 * merge or near_rgb[jj]:
                        remap[j] = int(major[jj])
                        self.absorbed.append({"hex": to_hex(rgb[reps[j]]), "into": to_hex(rgb[reps[major[jj]]]),
                                              "share": r3(share[j]), "distance": r3(d[jj])})
                        # a color the first pass kept apart (distance >= merge) with a large share, or a
                        # visible one with another hue, chroma class or lightness, may be art, not noise
                        la, lb = lab[reps[j]], lab[reps[major[jj]]]
                        (La,), (Ca,), (ha,) = lch(la[None])
                        (Lb,), (Cb,), (hb,) = lch(lb[None])
                        neutral_a, neutral_b = Ca < 0.04, Cb < 0.04
                        differs = (neutral_a != neutral_b or abs(La - Lb) >= 0.03 or
                                   (not neutral_a and abs(hue_diff(ha, hb)) >= 8))
                        if d[jj] >= merge and (share[j] >= 0.01 or (share[j] >= ABSORB_VISIBLE_SHARE and differs)):
                            self.absorbed_visible.append(dict(self.absorbed[-1], dL=r3(La - Lb),
                                                              dh=r3(hue_diff(ha, hb)) if not neutral_a else None))
            assign = remap[assign]
        # renumber clusters by pixel count, most used first
        ccount = np.bincount(assign, weights=counts, minlength=len(reps))
        used = [c for c in np.argsort(-ccount, kind="stable").tolist() if ccount[c] > 0]
        new_id = {c: n for n, c in enumerate(used)}
        assign = np.array([new_id[a] for a in assign.tolist()], dtype=np.int64)
        reps = [reps[c] for c in used]
        self.rgb = rgb[reps]
        self.lab = lab[reps]
        self.count = ccount[used].astype(np.int64)
        self.key_to_index = dict(zip(uk.tolist(), assign.tolist()))
        total = self.count.sum()
        self.share = self.count / total
        self.L, self.C, self.h = lch(self.lab)

    def index_map(self, native: np.ndarray) -> np.ndarray:
        H, W = native.shape[:2]
        idx = np.full((H, W), -1, dtype=np.int64)
        opaque = native[..., 3] >= 128
        keys = ((native[..., 0].astype(np.uint32) << 16) | (native[..., 1].astype(np.uint32) << 8)
                | native[..., 2])
        uk, inv = np.unique(keys[opaque], return_inverse=True)
        lookup = self.key_to_index
        missing = [k for k in uk.tolist() if k not in lookup]
        if missing:   # colors absent from the palette sample: nearest entry
            m = np.array(missing, dtype=np.uint32)
            c = np.stack([(m >> 16) & 255, (m >> 8) & 255, m & 255], axis=1).astype(np.uint8)
            d = np.linalg.norm(srgb_to_oklab(c)[:, None, :] - self.lab[None, :, :], axis=2)
            for k, j in zip(missing, np.argmin(d, axis=1).tolist()):
                lookup[k] = j
        table = np.fromiter((lookup[k] for k in uk.tolist()), dtype=np.int64, count=len(uk))
        idx[opaque] = table[inv.reshape(-1)]
        return idx

    def render(self, idx: np.ndarray) -> np.ndarray:
        out = np.zeros(idx.shape + (4,), dtype=np.uint8)
        m = idx >= 0
        out[m, :3] = self.rgb[idx[m]]
        out[m, 3] = 255
        return out

    def ramps(self, idx: np.ndarray | None = None):
        """Hue families of the palette, dark to light. With `idx` (an index map), each family is split
        into the color sets that occur together in one connected region of the image (one iris, one
        sprite), and each set into chains whose steps are distinct in lightness (>= 0.03 L) and close in
        chroma (<= 0.06), so unrelated objects of a similar hue and parallel value pairs are separate
        ramps. A color may then appear in several ramps."""
        chroma_min = 0.04
        core = [i for i in range(len(self.rgb)) if self.share[i] >= RARE_SHARE][:MAX_LISTED_COLORS]
        chrom = [i for i in core if self.C[i] >= chroma_min]
        achrom = [i for i in core if self.C[i] < chroma_min]
        groups: list[list[int]] = []
        if chrom:
            chrom.sort(key=lambda i: self.h[i])
            hues = [self.h[i] for i in chrom]
            gaps = [(hues[(j + 1) % len(hues)] - hues[j]) % 360 for j in range(len(hues))]
            if len(hues) == 1:
                groups = [chrom]
            else:
                start = (int(np.argmax(gaps)) + 1) % len(hues)
                ordered = chrom[start:] + chrom[:start]
                cur = [ordered[0]]
                for a, b in zip(ordered, ordered[1:]):
                    if (self.h[b] - self.h[a]) % 360 > 30:
                        groups.append(cur)
                        cur = []
                    cur.append(b)
                groups.append(cur)
        fams = [(True, g) for g in groups] + ([(False, achrom)] if achrom else [])
        if idx is not None:
            split, seen = [], set()
            for chromatic, g in fams:
                lab_c, sizes = label_components(np.isin(idx, g))
                sets = []
                for c in np.nonzero(sizes >= 4)[0].tolist():
                    vals, cnt = np.unique(idx[lab_c == c], return_counts=True)
                    st = frozenset(v for v, n_ in zip(vals.tolist(), cnt.tolist()) if n_ >= 2)
                    if len(st) and st not in sets:
                        sets.append(st)
                sets = [st for st in sets if not any(st < o for o in sets)] or [frozenset(g)]
                for st in sets:
                    chains: list[list[int]] = []
                    for i in sorted(st, key=lambda i: self.L[i]):
                        fit_ = [ch for ch in chains if self.L[i] - self.L[ch[-1]] >= 0.03
                                and abs(self.C[i] - self.C[ch[-1]]) <= 0.06]
                        if fit_:
                            min(fit_, key=lambda ch: abs(self.C[i] - self.C[ch[-1]])).append(i)
                        else:
                            chains.append([i])
                    for ch in chains:
                        key = tuple(ch)
                        if key not in seen:
                            seen.add(key)
                            split.append((chromatic, ch))
            fams = split
        out = []
        for chromatic, g in fams:
            g = sorted(g, key=lambda i: self.L[i])
            Ls = [r3(self.L[i]) for i in g]
            dL = [r3(b - a) for a, b in zip(Ls, Ls[1:])]
            entry = {"kind": "chromatic" if chromatic else "achromatic", "colors": g,
                     "hex": [to_hex(self.rgb[i]) for i in g], "L": Ls,
                     "min_step_L": min(dL) if dL else None,
                     "pixel_share": r3(sum(self.share[i] for i in g))}
            if chromatic and len(g) >= 2:
                entry["hue_dark_to_light_deg"] = r3(hue_diff(self.h[g[0]], self.h[g[-1]]))
                entry["hues"] = [r3(self.h[i]) for i in g]
            out.append(entry)
        out.sort(key=lambda e: -e["pixel_share"])
        return out


def known_palette_matches(pal: Palette, palettes_dir: Path | None, tol: float):
    if not palettes_dir or not palettes_dir.is_dir():
        return {"checked": False, "reason": "palettes directory not found"}
    results = []
    for f in sorted(palettes_dir.glob("*.json")):
        try:
            data = json.loads(f.read_text())
            cols = data.get("colors") or []
            ref = np.array([[int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)] for c in cols],
                           dtype=np.uint8)
        except Exception:
            continue
        if len(ref) == 0:
            continue
        d = np.linalg.norm(pal.lab[:, None, :] - srgb_to_oklab(ref)[None, :, :], axis=2).min(axis=1)
        hit = d <= tol
        results.append({"palette": f.stem, "name": data.get("name", f.stem), "size": int(len(ref)),
                        "colors_matched": r3(hit.mean()), "pixels_matched": r3(pal.share[hit].sum())})
    results.sort(key=lambda r: (-r["pixels_matched"], r["size"]))
    good = [r for r in results if r["colors_matched"] >= 0.75 and r["pixels_matched"] >= 0.75]
    return {"checked": True, "tolerance_oklab": tol, "palettes_checked": len(results), "matches": good[:3],
            "note": "a match means the art's colors are (nearly) a subset of that palette; "
                    "large palettes match more easily"}


# ----------------------------------------------------------------------------- structure

NEIGH4 = ((0, 1), (1, 0), (0, -1), (-1, 0))
NEIGH8 = NEIGH4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def shifted(a: np.ndarray, dy: int, dx: int, fill):
    out = np.full_like(a, fill)
    H, W = a.shape
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    out[yd, xd] = a[ys, xs]
    return out


def background(idx: np.ndarray):
    border = np.concatenate([idx[0], idx[-1], idx[:, 0], idx[:, -1]])
    if (border == -1).mean() >= 0.5:
        return -1, r3((border == -1).mean())
    vals, counts = np.unique(border, return_counts=True)
    j = int(np.argmax(counts))
    share = counts[j] / len(border)
    return (int(vals[j]) if share >= 0.6 else None), r3(share)


def flood_outside(idx: np.ndarray, bg: int) -> np.ndarray:
    H, W = idx.shape
    is_bg = idx == bg
    out = np.zeros((H, W), dtype=bool)
    q = deque()
    for y in range(H):
        for x in (0, W - 1):
            if is_bg[y, x] and not out[y, x]:
                out[y, x] = True
                q.append((y, x))
    for x in range(W):
        for y in (0, H - 1):
            if is_bg[y, x] and not out[y, x]:
                out[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in NEIGH4:
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and is_bg[ny, nx] and not out[ny, nx]:
                out[ny, nx] = True
                q.append((ny, nx))
    return out


def components(mask: np.ndarray, neigh=NEIGH8, same: np.ndarray | None = None):
    """Connected components of mask; with `same`, pixels must also share the same value."""
    H, W = mask.shape
    label = np.full((H, W), -1, dtype=np.int64)
    comps = []
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if label[y0, x0] >= 0:
            continue
        cid = len(comps)
        label[y0, x0] = cid
        q = deque([(y0, x0)])
        v = same[y0, x0] if same is not None else None
        area, minx, miny, maxx, maxy = 0, x0, y0, x0, y0
        while q:
            y, x = q.popleft()
            area += 1
            minx, maxx, miny, maxy = min(minx, x), max(maxx, x), min(miny, y), max(maxy, y)
            for dy, dx in neigh:
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and label[ny, nx] < 0 and \
                        (same is None or same[ny, nx] == v):
                    label[ny, nx] = cid
                    q.append((ny, nx))
        comps.append({"area": area, "bbox": [minx, miny, maxx - minx + 1, maxy - miny + 1]})
    return comps


def adjacency_counts(idx: np.ndarray, k: int) -> np.ndarray:
    """4-neighbour contacts between palette colors; the diagonal holds each color's contacts with any
    other color (its edge length)."""
    adj = np.zeros((k, k))
    for a, b in ((idx[:, :-1], idx[:, 1:]), (idx[:-1], idx[1:])):
        m = (a != b) & (a >= 0) & (b >= 0)
        np.add.at(adj, (a[m], b[m]), 1)
    adj = adj + adj.T
    np.fill_diagonal(adj, adj.sum(axis=1))
    return adj


def core_without_rare_fg(pal, idx, fg, bg):
    """Palette size without rare colors, with the rare cut taken on the foreground's own pixels for
    colors that live there: a 3-pixel accent on a small subject is not noise."""
    canvas = set(np.nonzero(pal.share >= RARE_SHARE)[0].tolist())
    if bg is None or not fg.any():
        return len(canvas)
    cnt = np.bincount(idx[fg & (idx >= 0)], minlength=len(pal.rgb))
    in_fg = set(np.nonzero(cnt / max(1, cnt.sum()) >= RARE_SHARE)[0].tolist())
    return len(canvas | in_fg)


def mirror_score(idx: np.ndarray, fg: np.ndarray, box) -> float | None:
    x, y, w, h = box
    if w < 3:
        return None
    sub, m = idx[y:y + h, x:x + w], fg[y:y + h, x:x + w]
    flip, mf = sub[:, ::-1], m[:, ::-1]
    either = m | mf
    if either.sum() == 0:
        return None
    same = (sub == flip) & m & mf
    return r3(same.sum() / either.sum())


def glyph_mask(idx: np.ndarray, fg: np.ndarray):
    """Pixel-font text: components 3 to 12 px tall, mostly one color (at least 70% of their pixels),
    not wider than twice their height, in a row of at least 4 that overlap vertically with gaps under
    7 px. Sprites, eyes and sparkles are many-colored, isolated or part of a larger component, so they
    are not caught. Returns the mask and the text lines found as boxes."""
    lab, sizes = label_components(fg)
    if not len(sizes):
        return np.zeros_like(fg), []
    cand = []
    ys, xs = np.nonzero(lab >= 0)
    ids = lab[ys, xs]
    order = np.argsort(ids, kind="stable")
    ys, xs, ids = ys[order], xs[order], ids[order]
    starts = np.searchsorted(ids, np.arange(len(sizes)))
    ends = np.append(starts[1:], len(ids))
    for c in range(len(sizes)):
        if sizes[c] < 3 or sizes[c] > 80:
            continue
        cy, cx = ys[starts[c]:ends[c]], xs[starts[c]:ends[c]]
        h, w = int(cy.max() - cy.min() + 1), int(cx.max() - cx.min() + 1)
        if not (3 <= h <= 12) or w > 2 * h or (w >= 3 and sizes[c] > 0.75 * w * h):
            continue
        _, cnt = np.unique(idx[cy, cx], return_counts=True)
        if cnt.max() < 0.7 * sizes[c]:
            continue
        cand.append((c, int(cx.min()), int(cy.min()), w, h))
    cand.sort(key=lambda t: (t[2], t[1]))
    used, lines = set(), []
    for k, a in enumerate(cand):
        if a[0] in used:
            continue
        row = [a]
        for b in cand:
            if b is a or b[0] in used:
                continue
            ov = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
            if ov >= 0.5 * min(a[4], b[4]) and abs(b[4] - a[4]) <= 5:
                row.append(b)
        row.sort(key=lambda t: t[1])
        groups, cur = [], [row[0]]
        for b in row[1:]:
            if b[1] - max(t[1] + t[3] for t in cur) <= 6:
                cur.append(b)
            else:
                groups.append(cur)
                cur = [b]
        groups.append(cur)
        for g in groups:
            if len(g) >= 4:
                used.update(t[0] for t in g)
                x0 = min(t[1] for t in g)
                y0 = min(t[2] for t in g)
                x1 = max(t[1] + t[3] for t in g)
                y1 = max(t[2] + t[4] for t in g)
                lines.append([x0, y0, x1 - x0, y1 - y0])
    if not used:
        return np.zeros_like(fg), []
    keep = np.zeros(len(sizes) + 1, bool)
    keep[list(used)] = True
    return keep[np.where(lab >= 0, lab, len(sizes))], lines


def structure_metrics(idx: np.ndarray, pal: Palette):
    H, W = idx.shape
    opaque = idx >= 0
    bg, bg_share = background(idx)
    res: dict = {}
    if bg is None:
        fg = opaque.copy()
        outside = ~opaque
        res["background"] = {"kind": "none (scene fills the frame or border is varied)",
                             "border_dominant_share": bg_share}
    else:
        outside = flood_outside(idx, bg)
        fg = ~outside & opaque
        res["background"] = {"kind": "transparent" if bg == -1 else "solid color",
                             "hex": None if bg == -1 else to_hex(pal.rgb[bg]),
                             "palette_index": None if bg == -1 else bg, "border_share": bg_share}
    res["foreground_share"] = r3(fg.mean())
    if fg.any():
        ys, xs = np.nonzero(fg)
        res["foreground_bbox"] = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1),
                                  int(ys.max() - ys.min() + 1)]
    if bg is not None and fg.any():
        comps = components(fg, NEIGH8)
        big = sorted([c for c in comps if c["area"] >= 4], key=lambda c: -c["area"])
        res["objects"] = {
            "count": len(big), "specks_under_4px": len(comps) - len(big),
            "median_size": [int(np.median([c["bbox"][2] for c in big])),
                            int(np.median([c["bbox"][3] for c in big]))] if big else None,
            "items_largest_first": big[:60]}
        res["symmetry_mirror_x"] = {"foreground_bbox": mirror_score(idx, fg, res["foreground_bbox"]),
                                    "largest_objects": [mirror_score(idx, fg, c["bbox"]) for c in big[:5]]}
        glyphs, lines = glyph_mask(idx, fg)
        if lines:
            res["glyph_like_text"] = {"pixels": int(glyphs.sum()), "lines": lines[:20],
                                      "note": "rows of small 1-2 color components read as pixel-font text "
                                              "(a hint); left out of the *_without_glyphs and subject fields"}
        res["outline"] = outline_metrics(idx, fg, outside, pal)
        if res["outline"] is not None:
            res["outline"]["subject_based"] = outline_subject(idx, fg & ~glyphs, outside, pal)
    else:
        glyphs = np.zeros_like(fg)
        res["outline"] = {"heuristic_guess": "undetermined: no background around the subject (a scene that "
                                             "fills the frame, or a crop with no margin), so there is no "
                                             "outer contour to read", "subject_based": None}
    return res, fg, bg, glyphs


def outline_metrics(idx, fg, outside, pal: Palette):
    H, W = idx.shape
    boundary = np.zeros_like(fg)
    darker, checked = 0, 0
    for dy, dx in NEIGH4:
        nb_out = shifted(outside, dy, dx, False)   # neighbour at (y-dy, x-dx) is outside
        b = fg & nb_out
        boundary |= b
        inward = shifted(idx, -dy, -dx, -1)         # pixel at (y+dy, x+dx)
        ok = b & (inward >= 0)
        Lb = np.where(ok, pal.L[np.clip(idx, 0, None)], 0)
        Li = np.where(ok, pal.L[np.clip(inward, 0, None)], 0)
        darker += int(((Li - Lb) >= 0.05)[ok].sum())
        checked += int(ok.sum())
    if boundary.sum() == 0:
        return None
    vals, counts = np.unique(idx[boundary], return_counts=True)
    order = np.argsort(-counts)
    top = [{"hex": to_hex(pal.rgb[vals[i]]), "share": r3(counts[i] / counts.sum()),
            "L": r3(pal.L[vals[i]])} for i in order[:5]]
    Lmin, Lmax = float(pal.L.min()), float(pal.L.max())
    dark_cut = Lmin + 0.35 * (Lmax - Lmin)
    dark_share = float((pal.L[idx[boundary]] <= dark_cut).mean())
    dom_dark = top[0]["share"] >= 0.6 and top[0]["L"] <= Lmin + 0.25 * (Lmax - Lmin)
    darker_share = darker / checked if checked else 0.0
    guess = ("uniform dark outline (one color)" if dom_dark else
             "dark outline built from several dark colors (colored or selective outline)"
             if dark_share >= 0.75 else
             "edge pixels darker than the interior but not uniformly dark (selective outline or rim shading)"
             if darker_share >= 0.6 else "no consistent outline, or mixed")
    return {"boundary_pixels": int(boundary.sum()), "boundary_colors_top": top,
            "boundary_dark_share": r3(dark_share),
            "boundary_darker_than_inside_share": r3(darker_share), "heuristic_guess": guess}


def outline_subject(idx, fg, outside, pal: Palette):
    """Outline read on the subject: the outer contour of the foreground without text, plus the thin
    interior lines (1 px wide between two pixels of another color) that the outer contour misses."""
    H, W = idx.shape
    if fg.mean() >= 0.9:
        return {"heuristic_guess": "undetermined: the foreground fills the frame (a backdrop or full scene), "
                                   "so its edge is the frame, not a subject outline"}
    outer = np.zeros_like(fg)
    for dy, dx in NEIGH4:
        outer |= fg & shifted(outside, dy, dx, False)
    if not outer.any():
        return {"heuristic_guess": "undetermined: no subject contour"}
    line = np.zeros_like(fg)
    Lp = np.append(pal.L, 2.0)            # index -1 and the -2 fill read as "not darker"
    Li = Lp[idx]
    for dy, dx in ((0, 1), (1, 0)):
        a, b = shifted(idx, dy, dx, -1), shifted(idx, -dy, -dx, -1)
        # 1 px thick across this axis, and clearly darker than at least one side
        line |= (a != idx) & (b != idx) & (a >= 0) & (b >= 0) & ((Lp[a] - Li >= 0.15) | (Lp[b] - Li >= 0.15))
    inner = line & fg & ~outer
    Lmin, Lmax = float(pal.L.min()), float(pal.L.max())

    def top(mask):
        vals, counts = np.unique(idx[mask], return_counts=True)
        o = np.argsort(-counts)
        return [{"hex": to_hex(pal.rgb[vals[i]]), "share": r3(counts[i] / counts.sum()), "L": r3(pal.L[vals[i]])}
                for i in o[:4]]
    otop = top(outer)
    itop = top(inner) if inner.sum() >= 8 else []
    dark = lambda e: e["L"] <= Lmin + 0.25 * (Lmax - Lmin)
    uniform = otop[0]["share"] >= 0.6 and dark(otop[0])
    other_inner = sum(e["share"] for e in itop if e["hex"] != otop[0]["hex"]) if itop else 0.0
    if uniform and itop and other_inner >= 0.15:
        guess = (f"mixed: dark outer contour {otop[0]['hex']}, {other_inner:.0%} of interior lines in other "
                 f"colors ({', '.join(e['hex'] for e in itop[:3] if e['hex'] != otop[0]['hex'])})")
    elif uniform:
        guess = "uniform dark outline (one color)" + (", interior lines too" if itop else "")
    elif float((pal.L[idx[outer]] <= Lmin + 0.35 * (Lmax - Lmin)).mean()) >= 0.75:
        guess = "dark outline built from several dark colors (colored or selective outline)"
    else:
        guess = "no consistent outline, or mixed"
    return {"outer_pixels": int(outer.sum()), "outer_colors_top": otop, "interior_line_pixels": int(inner.sum()),
            "interior_line_colors_top": itop, "heuristic_guess": guess}


def pixel_craft(idx: np.ndarray, fg: np.ndarray, pal: Palette, glyphs: np.ndarray | None = None):
    H, W = idx.shape
    res: dict = {}
    fg_n = max(1, int(fg.sum()))
    # orphans: differ from all 8 neighbours (image border counts as different)
    differs = np.ones_like(fg)
    for dy, dx in NEIGH8:
        differs &= shifted(idx, dy, dx, -2) != idx
    orph = differs & fg
    ys, xs = np.nonzero(orph)
    res["orphans"] = {"count": int(orph.sum()), "per_1000_fg_px": r3(1000 * orph.sum() / fg_n),
                      "sample_xy": [[int(x), int(y)] for y, x in list(zip(ys, xs))[:40]],
                      "note": "single pixels unlike all 8 neighbours: highlights, eyes, AA or noise; check by zoom"}
    # 2x2 checkerboard windows
    a, b = idx[:-1, :-1], idx[:-1, 1:]
    c, d = idx[1:, :-1], idx[1:, 1:]
    win = (a == d) & (b == c) & (a != b) & (a >= 0) & (b >= 0)
    mark = np.zeros_like(fg)
    mark[:-1, :-1] |= win
    mark[:-1, 1:] |= win
    mark[1:, :-1] |= win
    mark[1:, 1:] |= win
    pairs = Counter()
    for y, x in zip(*np.nonzero(win)):
        p = tuple(sorted((int(a[y, x]), int(b[y, x]))))
        pairs[p] += 1
    if glyphs is not None and glyphs.any():
        fgt = fg & ~glyphs
        nt = max(1, int(fgt.sum()))
        res["orphans"]["per_1000_fg_px_without_glyphs"] = r3(1000 * (orph & fgt).sum() / nt)
    res["checker_dither"] = {"windows": int(win.sum()), "pixel_share_of_fg": r3((mark & fg).sum() / fg_n),
                             "top_pairs": [{"hex": [to_hex(pal.rgb[p[0]]), to_hex(pal.rgb[p[1]])],
                                            "windows": n} for p, n in pairs.most_common(5)]}
    if glyphs is not None and glyphs.any():
        fgt = fg & ~glyphs
        res["checker_dither"]["pixel_share_of_fg_without_glyphs"] = r3((mark & fgt).sum() / max(1, int(fgt.sum())))
    # same-colour clusters (4-connected)
    comps = components(idx >= 0, NEIGH4, same=idx) if idx.size <= 400_000 else None
    if comps is not None:
        sizes = np.array([c["area"] for c in comps])
        res["color_clusters"] = {"count": int(len(sizes)), "median_size": int(np.median(sizes)),
                                 "share_size_1": r3((sizes == 1).mean()),
                                 "share_size_le_3": r3((sizes <= 3).mean())}
    # repeated tiles and colours per tile
    tiles = {}
    for t in (8, 16, 32):
        if H < 2 * t or W < 2 * t:
            continue
        seen = Counter()
        per_tile_colors = []
        for ty in range(0, H - t + 1, t):
            for tx in range(0, W - t + 1, t):
                tile = idx[ty:ty + t, tx:tx + t]
                u = np.unique(tile)
                per_tile_colors.append(int((u >= 0).sum()))
                if len(u) > 1:
                    seen[tile.tobytes()] += 1
        nonuni = sum(seen.values())
        dup = sum(v for v in seen.values() if v > 1)
        tiles[str(t)] = {"non_uniform_tiles": nonuni,
                         "share_with_exact_duplicate": r3(dup / nonuni) if nonuni else 0.0,
                         "max_colors_per_tile": max(per_tile_colors),
                         "median_colors_per_tile": int(np.median(per_tile_colors))}
    res["tiles_aligned_to_origin"] = tiles
    return res, orph, mark


def value_metrics(idx: np.ndarray, pal: Palette):
    m = idx >= 0
    L = pal.L[idx[m]]
    hist, _ = np.histogram(L, bins=10, range=(0, 1))
    mean = float(L.mean())
    key = "high key (light)" if mean > 0.68 else "low key (dark)" if mean < 0.38 else "middle key"
    dark, light = float((L < 0.38).mean()), float((L > 0.68).mean())
    key_mass = ("low key (dark)" if dark >= 0.5 else "high key (light)" if light >= 0.5 else
                "middle key" if (dark < 0.35 and light < 0.35) else
                "mixed: large dark and light masses" if min(dark, light) >= 0.3 else
                "middle key, leaning dark" if dark > light else "middle key, leaning light")
    C = pal.C[idx[m]]
    hdeg = pal.h[idx[m]]
    neutral = C < 0.04
    warm = ~neutral & ((hdeg < 115) | (hdeg >= 340))
    cool = ~neutral & (hdeg >= 150) & (hdeg < 300)
    hue_hist, _ = np.histogram(hdeg[~neutral], bins=12, range=(0, 360))
    return ({"L_mean": r3(mean), "L_std": r3(L.std()), "L_p5": r3(np.percentile(L, 5)),
             "L_p95": r3(np.percentile(L, 95)), "L_range": [r3(L.min()), r3(L.max())],
             "key_guess": key, "key_guess_by_mass": key_mass, "dark_share_L_below_0.38": r3(dark),
             "light_share_L_above_0.68": r3(light),
             "histogram_10_bins_0_to_1": [r3(v / L.size) for v in hist]},
            {"warm_share": r3(warm.mean()), "cool_share": r3(cool.mean()),
             "neutral_share": r3(neutral.mean()), "chroma_mean": r3(C.mean()),
             "chroma_p90": r3(np.percentile(C, 90)),
             "hue_histogram_12_bins_of_30deg": [r3(v / max(1, (~neutral).sum())) for v in hue_hist],
             "shares_with_neutral_below_chroma_0.025": {
                 "warm": r3((~(C < 0.025) & ((hdeg < 115) | (hdeg >= 340))).mean()),
                 "cool": r3((~(C < 0.025) & (hdeg >= 150) & (hdeg < 300)).mean()),
                 "neutral": r3((C < 0.025).mean()),
                 "note": "low-chroma tints (a grayish teal sky, C 0.03) count by hue here"},
             "note": "OKLCH hue: red ~30, yellow ~110, green ~140, cyan ~195, blue ~265, magenta ~330"})


def otsu(values: np.ndarray, levels: int):
    hist, edges = np.histogram(values, bins=128, range=(0, 1))
    p = hist / max(1, hist.sum())
    centers = (edges[:-1] + edges[1:]) / 2
    best, best_t = -1.0, None
    rng = range(1, 127)
    cands = [(t,) for t in rng] if levels == 2 else [(t1, t2) for t1 in rng for t2 in range(t1 + 1, 127)]
    cum_p, cum_m = np.cumsum(p), np.cumsum(p * centers)
    total_m = cum_m[-1]

    def seg(a, b):   # bins [a, b)
        w = cum_p[b - 1] - (cum_p[a - 1] if a > 0 else 0)
        mm = cum_m[b - 1] - (cum_m[a - 1] if a > 0 else 0)
        return w, (mm / w if w > 0 else 0)

    for ts in cands:
        bounds = (0,) + ts + (128,)
        var = 0.0
        for a, b in zip(bounds, bounds[1:]):
            w, mu = seg(a, b)
            var += w * (mu - total_m) ** 2
        if var > best:
            best, best_t = var, ts
    return [r3(edges[t]) for t in best_t]


# ----------------------------------------------------------------------------- drawing

def font(size: int = 12):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def checker_bg(w: int, h: int, cell: int = 8) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w]
    tile = (((yy // cell) + (xx // cell)) % 2).astype(np.uint8)
    arr = np.where(tile[..., None] == 1, 190, 150).astype(np.uint8).repeat(3, axis=2)
    return Image.fromarray(arr, "RGB")


def upscale(rgba: np.ndarray, f: int) -> Image.Image:
    im = Image.fromarray(rgba, "RGBA")
    if f != 1:
        im = im.resize((im.width * f, im.height * f), Image.NEAREST)
    bg = checker_bg(im.width, im.height, max(4, f * 2))
    bg.paste(im, (0, 0), im)
    return bg


def view_factor(w: int, h: int, target: int = VIEW_MAX) -> int:
    return max(1, target // max(w, h))


def ruler_step(f: int) -> int:
    for s in (1, 2, 4, 8, 16, 32, 64, 128, 256):
        if s * f >= 44:
            return s
    return 512


def add_rulers(img: Image.Image, f: int, origin=(0, 0), grid: bool = False) -> Image.Image:
    left, top = 40, 18
    out = Image.new("RGB", (img.width + left, img.height + top), (24, 24, 24))
    out.paste(img, (left, top))
    d = ImageDraw.Draw(out, "RGBA")
    fnt = font(11)
    step = ruler_step(f)
    ox, oy = origin
    first_x = (-ox) % step
    for nx in range(first_x, img.width // f + 1, step):
        x = left + nx * f
        d.line([(x, top - 5), (x, top - 1)], fill=(220, 220, 220))
        d.text((x + 2, 2), str(ox + nx), fill=(230, 230, 120), font=fnt)
        if grid:
            d.line([(x, top), (x, top + img.height)], fill=(255, 60, 60, 150))
    first_y = (-oy) % step
    for ny in range(first_y, img.height // f + 1, step):
        y = top + ny * f
        d.line([(left - 5, y), (left - 1, y)], fill=(220, 220, 220))
        d.text((2, y + 1), str(oy + ny), fill=(230, 230, 120), font=fnt)
        if grid:
            d.line([(left, y), (left + img.width, y)], fill=(255, 60, 60, 150))
    return out


def pixel_grid(img: Image.Image, f: int) -> Image.Image:
    if f < 6:
        return img
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for x in range(0, img.width, f):
        d.line([(x, 0), (x, img.height)], fill=(0, 0, 0, 55))
    for y in range(0, img.height, f):
        d.line([(0, y), (img.width, y)], fill=(0, 0, 0, 55))
    base = img.convert("RGBA")
    base.alpha_composite(over)
    return base.convert("RGB")


def gray_from_L(idx: np.ndarray, pal: Palette, levels=None) -> np.ndarray:
    L = np.where(idx >= 0, pal.L[np.clip(idx, 0, None)], np.nan)
    if levels:
        q = np.digitize(L, levels)
        L = q / len(levels)
    g = np.nan_to_num(L * 255, nan=0).clip(0, 255).astype(np.uint8)
    rgba = np.dstack([g, g, g, np.where(idx >= 0, 255, 0).astype(np.uint8)])
    return rgba


def label(img: Image.Image, text: str) -> Image.Image:
    out = Image.new("RGB", (img.width, img.height + 18), (24, 24, 24))
    out.paste(img, (0, 18))
    ImageDraw.Draw(out).text((4, 3), text, fill=(240, 240, 240), font=font(12))
    return out


def hstack(imgs: list[Image.Image], gap: int = 8) -> Image.Image:
    w = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    h = max(i.height for i in imgs)
    out = Image.new("RGB", (w, h), (24, 24, 24))
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out


def fit(img: Image.Image, longest: int = VIEW_MAX) -> Image.Image:
    if max(img.size) <= longest:
        return img
    r = longest / max(img.size)
    return img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS)


def palette_image(pal: Palette, ramps) -> Image.Image:
    sw, gap, lab_h = 44, 6, 30
    rows = [r["colors"] for r in ramps]
    if not rows:
        im = Image.new("RGB", (300, 40), (36, 36, 36))
        ImageDraw.Draw(im).text((6, 12), "no color above the rare-share cutoff", fill=(220, 220, 220))
        return im
    width = max(len(r) for r in rows) * (sw + gap) + 130
    height = len(rows) * (sw + lab_h + gap) + 10
    im = Image.new("RGB", (max(width, 300), height), (36, 36, 36))
    d = ImageDraw.Draw(im)
    fnt = font(10)
    y = 6
    for r, cols in zip(ramps, rows):
        info = f"{r['kind'][:5]} {int(r['pixel_share'] * 100)}%"
        if "hue_dark_to_light_deg" in r:
            info += f"\nhue {r['hue_dark_to_light_deg']:+.0f}deg"
        d.text((6, y + 4), info, fill=(220, 220, 220), font=fnt)
        x = 120
        for i in cols:
            d.rectangle([x, y, x + sw, y + sw], fill=tuple(int(v) for v in pal.rgb[i]))
            d.text((x, y + sw + 2), to_hex(pal.rgb[i])[1:], fill=(230, 230, 230), font=fnt)
            d.text((x, y + sw + 14), f"{pal.share[i] * 100:.1f}%", fill=(170, 170, 170), font=fnt)
            x += sw + gap
        y += sw + lab_h + gap
    return im


# ----------------------------------------------------------------------------- measure

def measure(args):
    src = Path(args.input).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    der = out / "derived"
    created = not out.exists()
    out.mkdir(parents=True, exist_ok=True)
    notes: list[str] = []
    try:
        fs = FrameSource(src, args.max_frames, out)
    except SystemExit:
        if created and not any(out.iterdir()):
            out.rmdir()
        raise
    der.mkdir(parents=True, exist_ok=True)
    try:
        return _measure(args, fs, out, der, notes)
    finally:
        fs.cleanup()


def _measure(args, fs: FrameSource, out: Path, der: Path, notes: list[str]):
    crop = parse_box(args.crop) if args.crop else None
    n = fs.count
    sample_ids = sorted({0, (n - 1) // 2, n - 1})
    first = apply_crop(fs.get(0), crop)
    border_box = uniform_border_box(first[..., :3])
    sides, mat = border_sides(border_box, first.shape[0], first.shape[1])
    if border_box and not crop and mat:
        notes.append(f"uniform border around the content; content box in source px: {border_box}. "
                     "Consider --crop to exclude mats, padding or captions.")

    # grid
    per_frame = []
    if args.scale:
        parts = [float(v) for v in args.scale.split(",")]
        sx, sy = (parts[0], parts[0]) if len(parts) == 1 else parts[:2]
        ox, oy = ([float(v) for v in args.offset.split(",")] if args.offset else (0.0, 0.0))
        g = {"scale_x": sx, "scale_y": sy, "offset_x": ox % sx if sx > 1 else 0.0,
             "offset_y": oy % sy if sy > 1 else 0.0, "score_x": None, "score_y": None, "score": 1.0,
             "override": True}
    else:
        best = None
        for i in sample_ids:
            gi = detect_grid(apply_crop(fs.get(i), crop) if i else first, fs.lossy)
            per_frame.append({"frame": i, "scale_x": gi["scale_x"], "scale_y": gi["scale_y"],
                              "score": gi["score"]})
            if best is None or gi["score"] > best["score"]:
                best = gi
        g = dict(best, override=False)
        if args.offset:
            g["offset_x"], g["offset_y"] = [float(v) for v in args.offset.split(",")]
    good = [p for p in per_frame if p["score"] >= 0.75 and p["scale_x"] > 1]
    varies = len({(round(p["scale_x"], 1), round(p["scale_y"], 1)) for p in good}) > 1

    # reconstruct every frame
    natives = []
    for i in range(n):
        arr = first if i == 0 else apply_crop(fs.get(i), crop)
        natives.append(reconstruct(arr, g))
    nh, nw = natives[0].shape[:2]
    err_map, err = reconstruction_error(first, natives[0], g)
    conf = grid_confidence(g["score"], err["mean"] if err else None, max(g["scale_x"], g["scale_y"]),
                           g.get("override", False))
    if conf == "low":
        notes.append("grid confidence is low (blurred, compressed or resampled source): verify the pixel "
                     "size on a zoom of the source and rerun with --scale/--offset if it is wrong.")
    if g["scale_x"] <= 1 and g["scale_y"] <= 1:
        notes.append("no pixel grid larger than 1 source px was found: either the image is already at "
                     "native size, or it is not grid-aligned pixel art (painting, photo, rotated, "
                     "filtered, mixed pixel sizes). Check visually; force a scale with --scale if needed.")
    if abs(g["scale_x"] - g["scale_y"]) > 0.02 * max(g["scale_x"], g["scale_y"]):
        notes.append("horizontal and vertical scales differ: non-square pixels or a stretched upload.")
    if g["scale_x"] != round(g["scale_x"]) or g["scale_y"] != round(g["scale_y"]):
        notes.append("non-integer scale: the upload was resampled; expect blended edge colors.")
    if varies:
        notes.append("the grid differs between sampled frames (zoom, pan or mixed sources); "
                     "per-frame values are in grid.per_frame.")
    if g.get("coarser_grids_partially_present"):
        notes.append("mixed pixel scales: a coarser grid fits part of the image "
                     f"({g['coarser_grids_partially_present']}). Elements drawn at that scale appear as "
                     "repeated blocks in native.png; crop them and rerun with --scale to analyze them.")

    # palette
    raw_unique = len(np.unique(natives[0][natives[0][..., 3] >= 128][:, :3].astype(np.uint32)
                               .dot([65536, 256, 1])))
    if args.merge is not None:
        merge = args.merge
    else:
        merge = LOSSY_MERGE if (fs.lossy or raw_unique > 256) else 0.0
    sample_for_pal = natives if len(natives) <= 64 else natives[:: max(1, len(natives) // 64)]
    pal = Palette(sample_for_pal, merge)
    sweep = None
    if merge > 0:
        notes.append(f"palette colors were merged within OKLab distance {merge} to absorb compression "
                     "or resampling noise; rare entries may still be artifacts (check by zoom).")
        sweep = {str(v): int((Palette(sample_for_pal, v).share >= RARE_SHARE).sum()) if v != merge
                 else int((pal.share >= RARE_SHARE).sum()) for v in MERGE_SWEEP}
        lo, hi = min(sweep.values()), max(sweep.values())
        if hi > max(lo + 2, 1.25 * lo):
            notes.append(f"palette size depends on the merge threshold ({sweep}, colors above "
                         f"{RARE_SHARE:.1%} share): a high threshold can fold small highlights and accents "
                         "into their neighbours, a low one keeps compression noise. Zoom on highlights and "
                         "accents and rerun with the --merge whose palette keeps every color you can see as "
                         "distinct; record the choice.")
    if pal.absorbed_visible:
        notes.append("the merge folded colors that look distinct (share at least "
                     f"{ABSORB_VISIBLE_SHARE:.1%}, other hue, chroma or lightness) into neighbours: " +
                     ", ".join(f"{a['hex']} into {a['into']}" for a in pal.absorbed_visible[:6]) +
                     " (palette.absorbed_visible_colors). Zoom on them; if they are art, rerun with a lower --merge.")
    idxs = [pal.index_map(nv) for nv in natives]
    snapped = [pal.render(ix) for ix in idxs]

    # animation
    anim = None
    key = 0
    key_unique = 0
    if n > 1:
        anim = animation_metrics(idxs, fs.durations, fs.lossy, pal.lab)
        uq = anim["_unique_source_frames"]
        kf = str(args.key_frame or "first").strip().lower()
        if kf == "last":
            key_unique = len(uq) - 1
        elif kf.startswith("s:"):   # a file (source) frame: the unique frame that shows it
            src = max(0, min(n - 1, int(kf[2:])))
            key_unique = max(j for j, u in enumerate(uq) if u <= src)
        elif kf != "first":
            key_unique = max(0, min(len(uq) - 1, int(kf)))
            if int(kf) >= len(uq):
                notes.append(f"--key-frame {kf} is past the last unique frame; used frame {key_unique}")
        key = uq[key_unique]
        if kf != "first":
            print(f"key frame: frame {key_unique} (derived/frames/{key_unique:03d}.png) = source frame {key}")
    kidx = idxs[key]

    struct, fg, bg, glyphs = structure_metrics(kidx, pal)
    craft, orph, dith = pixel_craft(kidx, fg, pal, glyphs)
    value, color = value_metrics(kidx, pal)
    ramps = pal.ramps()
    ramps_adj = pal.ramps(kidx)
    # rare cut relative to the foreground: an accent can be rare on the canvas but not on a small subject
    core_fg = core_without_rare_fg(pal, kidx, fg, bg)
    per_frame_sizes = per_frame_present = None
    if n > 1:
        uq = anim["_unique_source_frames"]
        sizes_, present = [], []
        for u in uq[:: max(1, len(uq) // 200)]:
            cnt = np.bincount(idxs[u][idxs[u] >= 0], minlength=len(pal.rgb))
            sizes_.append(int((cnt / max(1, cnt.sum()) >= RARE_SHARE).sum()))
            present.append(int((cnt >= 3).sum()))
        per_frame_sizes = {"median": int(np.median(sizes_)), "min": int(min(sizes_)), "max": int(max(sizes_)),
                           "frames_sampled": len(sizes_)}
        per_frame_present = {"median": int(np.median(present)), "min": int(min(present)),
                             "max": int(max(present)), "frames_sampled": len(present),
                             "note": "colors with at least 3 px in one frame; palette.size pools every frame"}
    tol = 0.02 if merge == 0 else 0.05
    matches = known_palette_matches(pal, Path(args.palettes_dir) if args.palettes_dir else None, tol)
    core = int((pal.share >= RARE_SHARE).sum())
    if core > 64:
        notes.append(f"{core} palette colors above {RARE_SHARE:.1%} share: painterly, filtered, "
                     "downscaled-from-painting or not pixel art; check visually.")

    if anim and anim["repeating_cycle"] and anim["repeating_cycle"]["residual_share"] > 0.1:
        notes.append(f"the canvas repeats every {anim['repeating_cycle']['period_ms']} ms only in part: "
                     f"{anim['repeating_cycle']['residual_share']:.0%} of the moving area still differs one "
                     "period apart, so some elements loop on other periods or not at all; measure each "
                     "moving element with `track` (animation.motion_regions lists candidate boxes)")
    elif anim and not anim["repeating_cycle"]:
        notes.append("no repeating cycle in the whole canvas (the file may hold one loop, or elements loop "
                     "on different periods); measure each moving element with `track`")
    # derived images
    Image.fromarray(snapped[key], "RGBA").save(der / "native.png")
    f = view_factor(nw, nh)
    view = upscale(snapped[key], f)
    add_rulers(fit(view), f if max(view.size) <= VIEW_MAX else 1).save(der / "view.png")
    gf = max(1, 256 // max(nw, nh))
    upscale(snapped[key], gf).save(der / "glance.png")
    blur = fit(view).filter(ImageFilter.GaussianBlur(radius=max(2, int(max(fit(view).size) * 0.012))))
    blur.save(der / "squint.png")
    fit(upscale(gray_from_L(kidx, pal), f)).save(der / "value.png")
    Lvals = pal.L[kidx[kidx >= 0]]
    t2, t3 = otsu(Lvals, 2), otsu(Lvals, 3)
    value["notan_thresholds"] = {"two_values": t2, "three_values": t3}
    n2 = label(fit(upscale(gray_from_L(kidx, pal, t2), f), VIEW_MAX // 2), f"2 values (L<{t2[0]})")
    n3 = label(fit(upscale(gray_from_L(kidx, pal, t3), f), VIEW_MAX // 2), f"3 values (L<{t3[0]}, <{t3[1]})")
    hstack([n2, n3]).save(der / "notan.png")
    palette_image(pal, ramps).save(der / "palette.png")
    feat = gray_from_L(kidx, pal)
    feat[..., :3] = (feat[..., :3] * 0.45).astype(np.uint8)
    feat[dith & (kidx >= 0)] = [220, 60, 220, 255]
    feat[orph] = [255, 230, 0, 255]
    fit(upscale(feat, f)).save(der / "features.png")
    derived = {k: f"derived/{k}.png" for k in ("native", "view", "glance", "squint", "value", "notan",
                                               "palette", "features")}
    if bg is not None and fg.any():
        sil = np.where(fg[..., None], [20, 20, 20, 255], [235, 235, 235, 255]).astype(np.uint8)
        fit(upscale(sil, f)).save(der / "silhouette.png")
        derived["silhouette"] = "derived/silhouette.png"
    if err_map is not None:
        e = np.clip(err_map / 0.15, 0, 1)
        heat = np.dstack([(e * 255), (np.clip(e * 2 - 1, 0, 1) * 255), np.zeros_like(e),
                          np.full_like(e, 255)]).astype(np.uint8)
        fit(Image.fromarray(heat, "RGBA").convert("RGB"), 1024).save(der / "grid-fit.png")
        derived["grid_fit"] = "derived/grid-fit.png"
    if anim:
        fdir = der / "frames"
        fdir.mkdir(exist_ok=True)
        for stale in fdir.glob("*.png"):     # a previous run may have written more frames
            stale.unlink()
        for j, fi in enumerate(anim["_unique_source_frames"]):
            Image.fromarray(snapped[fi], "RGBA").save(fdir / f"{j:03d}.png")
        heat = motion_heat(idxs, anim["_unique_source_frames"], anim["_pd"], anim["_delta"])
        add_rulers(fit(upscale(heat_image(heat, snapped[key]), f)), f if max(nw, nh) * f <= VIEW_MAX else 1
                   ).save(der / "motion.png")
        derived["motion"] = "derived/motion.png"
        anim["motion_regions"] = table(motion_regions(heat))
        box = None
        if bg is not None:   # subject box per frame, and the union used to crop the contact sheet
            union = None
            for s in anim["frames"]:
                m = idxs[s["source_frame"]] != bg
                if m.any():
                    ys, xs = np.nonzero(m)
                    b = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
                    s["subject_box"] = [b[0], b[1], b[2] - b[0], b[3] - b[1]]
                    union = b if union is None else [min(union[0], b[0]), min(union[1], b[1]),
                                                     max(union[2], b[2]), max(union[3], b[3])]
                else:
                    s["subject_box"] = None
            if union and (union[2] - union[0]) * (union[3] - union[1]) < 0.6 * nw * nh:
                box = [max(0, union[0] - 2), max(0, union[1] - 2), min(nw, union[2] + 2), min(nh, union[3] + 2)]
                anim["contact_sheet_crop"] = [box[0], box[1], box[2] - box[0], box[3] - box[1]]
        contact_sheet(snapped, anim, box).save(der / "contact-sheet.png")
        derived["frames_dir"] = "derived/frames/"
        derived["contact_sheet"] = "derived/contact-sheet.png"
        (fdir / "index.json").write_text(compact_json({
            "frames": anim["frames"], "source_frames": n, "lossy": bool(fs.lossy),
            "note": "frame N is NNN.png; source_frame is the first file frame it shows"}))
        for k in ("_unique_source_frames", "_moving", "_pd", "_delta"):
            anim.pop(k)
        anim["frames_listed"] = min(len(anim["frames"]), 200)
        anim["frames"] = table(anim["frames"][:200])
    if struct.get("objects"):
        struct["objects"]["items_largest_first"] = table(
            [{"area": c["area"], "x": c["bbox"][0], "y": c["bbox"][1], "w": c["bbox"][2], "h": c["bbox"][3]}
             for c in struct["objects"]["items_largest_first"]])

    metrics = {
        "tool": {"name": "measure_art.py", "version": VERSION},
        "input": dict(fs.info, lossy_encoding=bool(fs.lossy)),
        "crop": {"box_source_px": list(crop) if crop else None, "uniform_border_content_box": border_box,
                 "uniform_border_sides": sides, "uniform_border_likely_mat": bool(mat)},
        "grid": dict(g, confidence=conf, reconstruction_error=err, per_frame=per_frame,
                     varies_across_frames=varies),
        "native": {"width": int(nw), "height": int(nh), "key_frame": key_unique, "key_source_frame": key,
                   "opaque_share": r3((kidx >= 0).mean()), "raw_unique_colors_before_merge": raw_unique},
        "palette": {"size": len(pal.rgb), "size_without_rare": core, "merge_threshold_oklab": merge,
                    "merge_sweep_size_without_rare": sweep,
                    "colors": table([{"i": i, "hex": to_hex(pal.rgb[i]), "share": r3(pal.share[i]),
                                      "L": r3(pal.L[i]), "C": r3(pal.C[i]), "h": r3(pal.h[i]),
                                      "rare": bool(pal.share[i] < RARE_SHARE)}
                                     for i in range(min(len(pal.rgb), MAX_LISTED_COLORS))]),
                    "colors_not_listed": {"count": max(0, len(pal.rgb) - MAX_LISTED_COLORS),
                                          "total_share": r3(pal.share[MAX_LISTED_COLORS:].sum())},
                    "absorbed_minor_colors": table(pal.absorbed[:40]),
                    "absorbed_count": len(pal.absorbed),
                    "ramps_by_hue": ramps, "ramps_by_hue_and_adjacency": ramps_adj,
                    "size_without_rare_relative_to_foreground": core_fg,
                    "size_without_rare_per_frame": per_frame_sizes, "size_per_frame": per_frame_present,
                    "absorbed_visible_colors": table(pal.absorbed_visible[:20]),
                    "known_palette_matches": matches},
        "value": value, "color": color, "structure": struct, "pixel_craft": craft,
        "animation": anim, "derived": derived, "notes": notes,
        "conventions": "coordinates are native px [x, y, w, h], origin top-left; L/C/h are OKLCH; "
                       "shares are fractions of opaque native pixels unless named otherwise",
    }
    (out / "metrics.json").write_text(compact_json(metrics))
    print(summary(metrics, out))


def table(rows: list[dict]) -> dict:
    """List of same-keyed dicts as {columns, rows}: one short line per row in the JSON file."""
    cols = list(rows[0].keys()) if rows else []
    return {"columns": cols, "rows": [[r[c] for c in cols] for r in rows]}


def compact_json(obj) -> str:
    """Indented JSON with innermost arrays kept on one line, so the file stays short to read."""
    text = json.dumps(obj, indent=1)
    return re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda m: "[" + " ".join(m.group(1).split()) + "]", text)


def pair_distance(lab: np.ndarray) -> np.ndarray:
    """OKLab distance between palette entries, with one extra last row/column for transparency, so an
    index map with -1 (transparent) can index it directly: d[a, b] for index maps a and b."""
    k = len(lab)
    d = np.ones((k + 1, k + 1))
    d[:k, :k] = np.linalg.norm(lab[:, None, :] - lab[None, :, :], axis=2)
    d[k, k] = 0.0
    return d


def change_mask(a: np.ndarray, b: np.ndarray, pd: np.ndarray, delta: float) -> np.ndarray:
    """Pixels that differ between two index maps. Lossless sources: any index change. Lossy sources:
    only changes between colors more than `delta` apart in OKLab, because compression makes pixels
    flicker between near colors of the merged palette from frame to frame."""
    ch = a != b
    if delta > 0:
        ch &= pd[a, b] > delta
    return ch


def frame_timeline(durations: list[int]):
    """Uniform time step (ms) and the number of steps each source frame lasts."""
    ds = [d if d > 0 else 100 for d in durations]
    g = 0
    for d in ds:
        g = math.gcd(g, d)
    dt = g if g >= 20 else min(ds)
    reps = [max(1, int(round(d / dt))) for d in ds]
    while sum(reps) > 4000 and dt < max(ds):   # very long files: coarser step
        dt *= 2
        reps = [max(1, int(round(d / dt))) for d in ds]
    return dt, reps


def find_period(prof: dict, n: int):
    """Period, in samples (possibly fractional), from a lag profile {lag: mean distance}. Lossy video
    never repeats exactly and a resampled loop has a non-integer period (8 drawings of 80 ms at 15 fps
    = 9.6 video frames), so candidates are L/k for each well-matching lag L. A candidate P is kept only
    if every lag near a multiple of P matches, allowing a mismatch that grows with the lag's distance e
    (in samples) from the exact multiple, since a lag 0.4 sample off shows partly different drawings.
    The smallest kept candidate wins. Returns (period, score, typical, confidence) or None."""
    if not prof:
        return None
    vals = np.array(list(prof.values()), dtype=np.float64)
    dmin, dtyp = float(vals.min()), float(np.median(vals))
    if dtyp <= 0:
        return None
    spread = dtyp - dmin
    thr = dmin + 0.2 * spread
    lmax = max(prof)
    low = [L for L, v in prof.items() if v <= thr]
    cands = sorted({round(L / k, 3) for L in low for k in range(1, L + 1) if L / k >= 2})
    for p in cands:
        mults, m = [], 1
        while m * p <= lmax + 0.5:
            L = int(round(m * p))
            if L in prof:
                mults.append((L, abs(L - m * p)))
            m += 1
        if not mults or any(prof[L] > thr + 1.2 * e * spread for L, e in mults):
            continue
        best_e = min(e for _, e in mults)
        if best_e > 0.3:
            continue
        use = [(L, e) for L, e in mults if e <= best_e + 0.15]
        w = np.array([n - L for L, _ in use], dtype=np.float64)
        score = float((np.array([prof[L] for L, _ in use]) * w).sum() / w.sum())
        conf = 1.0 - score / dtyp
        if conf < 0.35:
            return None
        return p, score, dtyp, conf
    return None


def lag_profile(dist: np.ndarray, seq: list[int], min_pairs: int):
    """Mean distance between samples L apart, for each lag with at least min_pairs pairs."""
    s = np.asarray(seq)
    n = len(s)
    out = {}
    for L in range(1, n - min_pairs + 1):
        v = dist[s[:-L], s[L:]]
        v = v[~np.isnan(v)]
        if len(v) >= min_pairs:
            out[L] = float(v.mean())
    return out


def period_block(dist, seq, dt, unit_px, starts_ms):
    """repeating_cycle summary from a unique-frame distance matrix and the per-sample unique index."""
    n = len(seq)
    found = find_period(lag_profile(dist, seq, max(2, n // 6)), n) if n >= 4 else None
    if not found:
        return None
    p, score, typ, sep = found
    period_ms = p * dt
    in_cycle = [j for j, t in enumerate(starts_ms) if t < period_ms - dt / 2]
    # score: share of the compared area still differing one period apart (noise plus anything that
    # loops on another period); sep: how much better the period matches than a typical lag
    conf = ("high" if score <= 0.1 and sep >= 0.75 else "medium" if score <= 0.2 and sep >= 0.5 else "low")
    return {"length_frames": len(in_cycle), "period_ms": r3(period_ms), "period_samples": r3(p),
            "sample_ms": dt, "repeats_in_file": r3(n / p), "confidence": conf,
            "residual_share": r3(score), "separation": r3(sep),
            "residual_px": r3(score * unit_px), "typical_px": r3(typ * unit_px)}


def animation_metrics(idxs, durations, lossy, lab, bg=None, delta=None):
    """Frames are compared by their changed pixels relative to the moving area (pixels that change
    anywhere in the file), so a small sprite on a large canvas is not judged by the share of the whole
    canvas it changes. Lossy sources ignore changes between near colors (compression flicker)."""
    pd = pair_distance(lab)
    if delta is None:
        delta = FRAME_DELTA if lossy else 0.0
    n = len(idxs)
    moving = np.zeros(idxs[0].shape, dtype=bool)
    consec = []
    for i in range(1, n):
        c = change_mask(idxs[i - 1], idxs[i], pd, delta)
        consec.append(int(c.sum()))
        moving |= c
    area = int(moving.sum())
    tol_share = DEDUPE_SHARE if lossy else 0.0
    tol = max(2, int(tol_share * area)) if lossy else 0

    uniq, holds = [0], [durations[0] if durations else 0]
    for i in range(1, n):
        d = durations[i] if i < len(durations) else 0
        if int(change_mask(idxs[uniq[-1]], idxs[i], pd, delta).sum()) <= tol:
            holds[-1] += d
        else:
            uniq.append(i)
            holds.append(d)
    # distinct frames and the period are judged on the moving pixels only (at most 4000 of them)
    mv = np.flatnonzero(moving.ravel())
    if len(mv) > 4000:
        mv = mv[np.linspace(0, len(mv) - 1, 4000).astype(int)]
    X = np.stack([idxs[u].ravel()[mv] for u in uniq]) if len(mv) else np.zeros((len(uniq), 0), np.int64)
    scale_px = area / max(len(mv), 1)          # sampled pixels -> pixels of the moving area

    def diff_counts(rows, x):
        ch = rows != x
        if delta > 0:
            ch &= pd[rows, x] > delta
        return ch.sum(axis=1) * scale_px

    distinct, ids = [], []
    for j in range(len(uniq)):
        match = None
        if distinct:
            dc = diff_counts(X[distinct], X[j])
            k = int(np.argmin(dc))
            if dc[k] <= tol:
                match = k
        if match is None:
            distinct.append(j)
            match = len(distinct) - 1
        ids.append(match)

    # period on a uniform time grid: each source frame lasts reps[i] samples of dt ms
    dt, reps = frame_timeline(list(durations[:n]) + [durations[-1] if durations else 100] * (n - len(durations)))
    src_to_u = np.zeros(n, dtype=int)
    for j, u in enumerate(uniq):
        src_to_u[u:] = j
    seq = [int(src_to_u[i]) for i in range(n) for _ in range(reps[i])]
    starts, t = [], 0
    for j, u in enumerate(uniq):
        starts.append(t)
        t += holds[j] if holds[j] else dt
    cycle = None
    if len(uniq) > 1 and len(mv) and len(uniq) <= 600:
        U = len(uniq)
        dist = np.zeros((U, U))
        for j in range(U):
            dist[j] = diff_counts(X, X[j]) / max(area, 1)
        cycle = period_block(dist, seq, dt, area, starts)
    loop_len = cycle["length_frames"] if cycle else len(uniq)
    steps = []
    for j, u in enumerate(uniq):
        prev = idxs[uniq[j - 1]] if j else None
        ch = None if prev is None else r3(change_mask(prev, idxs[u], pd, delta).mean())
        steps.append({"frame": j, "source_frame": u, "source_frames": int((uniq[j + 1] if j + 1 < len(uniq)
                                                                             else n) - u),
                      "start_ms": int(starts[j]), "distinct_id": ids[j], "hold_ms": holds[j],
                      "changed_share_vs_previous": ch})
    close = (r3(change_mask(idxs[uniq[loop_len - 1]], idxs[uniq[0]], pd, delta).mean())
             if loop_len > 1 else None)
    hold_counts = Counter(holds[:loop_len])
    return {
        "source_frames": n, "unique_consecutive_frames": len(uniq),
        "distinct_frames": len(distinct),
        "repeating_cycle": cycle,
        "cycle_duration_ms": int(round(cycle["period_ms"])) if cycle else int(sum(holds)),
        "holds_ms_histogram": {str(k): v for k, v in sorted(hold_counts.items())},
        "last_to_first_changed_share": close,
        "frames": steps,
        "dedupe_tolerance_changed_share": tol_share,
        "dedupe": {"method": "changed pixels relative to the moving area" +
                             ("; lossy: changes between colors closer than color_delta_oklab ignored"
                              if delta > 0 else "; exact"),
                   "color_delta_oklab": delta, "tolerance_share_of_moving_area": tol_share,
                   "moving_area_px": area, "tolerance_px": tol,
                   "consecutive_changed_px": {"min": min(consec) if consec else 0,
                                              "median": int(np.median(consec)) if consec else 0,
                                              "max": max(consec) if consec else 0}},
        "frame_numbering": "frame N = derived/frames/NNN.png = --frame N = --key-frame N; source_frame is "
                           "the first file frame it shows (--key-frame s:N takes a file frame)",
        "note": "durations come from the file (GIF/WebP) or from the video frame rate; a video may "
                "contain the loop several times or start mid-cycle; the cycle is the whole canvas's, "
                "use `track` for each moving element",
        "_unique_source_frames": uniq, "_moving": moving, "_pd": pd, "_delta": delta,
    }


def motion_heat(idxs, uniq, pd, delta):
    """Per pixel: share of consecutive unique-frame steps in which it changes."""
    cnt = np.zeros(idxs[0].shape, dtype=np.float64)
    for a, b in zip(uniq, uniq[1:]):
        cnt += change_mask(idxs[a], idxs[b], pd, delta)
    return cnt / max(len(uniq) - 1, 1)


def motion_regions(heat: np.ndarray, limit: int = 12):
    """Boxes around separate moving areas (changes 2 px apart are joined): candidate --box values
    for `track`, largest first. A hint: a demo may split into several boxes or merge with a neighbour."""
    m = heat > 0
    if not m.any():
        return []
    grown = m.copy()
    for _ in range(2):
        g = grown.copy()
        g[1:] |= grown[:-1]
        g[:-1] |= grown[1:]
        g[:, 1:] |= grown[:, :-1]
        g[:, :-1] |= grown[:, 1:]
        grown = g
    comps = components(grown)
    H, W = heat.shape
    out = []
    for c in sorted(comps, key=lambda c: -c["area"]):
        x, y, w, h = c["bbox"]
        x0, y0, x1, y1 = x + 2, y + 2, min(W, x + w - 2), min(H, y + h - 2)   # undo the growth
        if x1 <= x0 or y1 <= y0:
            continue
        sub = heat[y0:y1, x0:x1]
        if (sub > 0).sum() < 3:
            continue
        out.append({"box": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)],
                    "changing_px": int((sub > 0).sum()), "mean_change_rate": r3(sub[sub > 0].mean())})
        if len(out) >= limit:
            break
    return out


def heat_image(heat: np.ndarray, base: np.ndarray) -> np.ndarray:
    """Gray key frame with change frequency from dark red (rare) to yellow (every step)."""
    g = (base[..., :3].astype(np.float64).mean(axis=2) * 0.35).astype(np.uint8)
    out = np.dstack([g, g, g, np.full_like(g, 255)])
    m = heat > 0
    t = np.clip(heat / max(float(heat.max()), 1e-9), 0, 1)
    out[m, 0] = (120 + 135 * np.clip(t[m] * 2, 0, 1)).astype(np.uint8)
    out[m, 1] = (255 * np.clip(t[m] * 2 - 1, 0, 1)).astype(np.uint8)
    out[m, 2] = 0
    return out


def contact_sheet(snapped, anim, box=None) -> Image.Image:
    frames = anim["frames"]
    cyc = anim["repeating_cycle"]["length_frames"] if anim["repeating_cycle"] else len(frames)
    cyc = max(1, min(cyc, len(frames)))
    show = frames[:min(cyc, 48)] if cyc <= 48 else [frames[int(k * (cyc - 1) / 47)] for k in range(48)]
    x0, y0, x1, y1 = box if box else (0, 0, snapped[0].shape[1], snapped[0].shape[0])
    f = max(1, 200 // max(x1 - x0, y1 - y0))
    cells = []
    for s in show:
        im = upscale(snapped[s["source_frame"]][y0:y1, x0:x1], f)
        im = fit(im, 220)
        cells.append(label(im, f"#{s['frame']} src{s['source_frame']} id{s['distinct_id']} {s['hold_ms']}ms"))
    cols = min(8, len(cells))
    cw = max(c.width for c in cells) + 6
    ch = max(c.height for c in cells) + 6
    rows = math.ceil(len(cells) / cols)
    sheet = Image.new("RGB", (cols * cw, rows * ch), (24, 24, 24))
    for k, c in enumerate(cells):
        sheet.paste(c, ((k % cols) * cw, (k // cols) * ch))
    return fit(sheet, 1568)


def summary(m: dict, out: Path) -> str:
    g, p, nat = m["grid"], m["palette"], m["native"]
    lines = [f"wrote {out / 'metrics.json'}",
             f"native {nat['width']}x{nat['height']}  scale {g['scale_x']}x{g['scale_y']}  "
             f"offset ({g['offset_x']}, {g['offset_y']})  grid confidence {g['confidence']}",
             f"palette {p['size']} colors ({p['size_without_rare']} above {RARE_SHARE:.1%} share), "
             f"merge {p['merge_threshold_oklab']}"]
    if m["animation"]:
        a = m["animation"]
        c = a["repeating_cycle"]
        cyc = (f"cycle {c['period_ms']} ms = {c['length_frames']} frames ({c['confidence']})" if c
               else "no repeating cycle")
        lines.append(f"animation: {a['source_frames']} source frames, {a['unique_consecutive_frames']} "
                     f"unique (derived/frames/000-{a['unique_consecutive_frames'] - 1:03d}.png), "
                     f"{a['distinct_frames']} distinct, {cyc}; motion heat map derived/motion.png")
    lines += [f"note: {n}" for n in m["notes"]]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- zoom / stats

def load_native(d: Path, frame):
    path = d / "derived" / ("native.png" if frame is None else f"frames/{int(frame):03d}.png")
    if not path.exists():
        raise SystemExit(f"error: {path} not found; run `measure` first")
    return np.asarray(Image.open(path).convert("RGBA")), path


def zoom(args):
    d = Path(args.dir).expanduser().resolve()
    arr, _ = load_native(d, args.frame)
    x, y, w, h = parse_box(args.box)
    H, W = arr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        raise SystemExit("error: box lies outside the native image")
    sub = arr[y0:y1, x0:x1]
    f = args.factor or max(2, min(48, 900 // max(sub.shape[:2])))
    img = pixel_grid(upscale(sub, f), f)
    img = add_rulers(img, f, origin=(x0, y0), grid=False)
    crops = d / "crops"
    crops.mkdir(exist_ok=True)
    name = args.name or f"zoom-{x0}-{y0}-{x1 - x0}x{y1 - y0}"
    path = crops / f"{name}.png"
    img.save(path)
    print(f"wrote {path}  box {x0},{y0},{x1 - x0},{y1 - y0}  factor {f}")


def stats(args):
    d = Path(args.dir).expanduser().resolve()
    arr, path = load_native(d, args.frame)
    x, y, w, h = parse_box(args.box)
    H, W = arr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    sub = arr[y0:y1, x0:x1]
    opaque = sub[..., 3] >= 128
    keys = (sub[..., 0].astype(np.int64) << 16) | (sub[..., 1].astype(np.int64) << 8) | sub[..., 2]
    excl = set()
    for hx in (args.exclude or "").split(","):
        hx = hx.strip().lstrip("#")
        if len(hx) == 6:
            excl.add(int(hx, 16))
    keep = opaque & ~np.isin(keys, list(excl)) if excl else opaque
    incl = {int(h.tolist()[0]) << 16 | int(h.tolist()[1]) << 8 | int(h.tolist()[2]) for h in parse_hexes(args.include)}
    if incl:
        keep &= np.isin(keys, list(incl))
    seed_info = None
    if args.seed:
        sx, sy = (int(round(float(v))) for v in args.seed.split(","))
        lx, ly = sx - x0, sy - y0
        if not (0 <= lx < keep.shape[1] and 0 <= ly < keep.shape[0]) or not keep[ly, lx]:
            raise SystemExit(f"error: seed {sx},{sy} is outside the box or on an excluded color")
        lab_c, _ = label_components(keep)
        keep = lab_c == lab_c[ly, lx]
        seed_info = [sx, sy]
    vals, counts = np.unique(keys[keep], return_counts=True)
    order = np.argsort(-counts)
    res = {"image": str(path), "box": [x0, y0, x1 - x0, y1 - y0],
           "included": sorted(to_hex([(k >> 16) & 255, (k >> 8) & 255, k & 255]) for k in incl) or None,
           "seed_component_of": seed_info, "excluded": sorted(to_hex(
        [(k >> 16) & 255, (k >> 8) & 255, k & 255]) for k in excl),
        "pixels_counted": int(keep.sum()), "colors": len(vals),
        "color_counts": [{"hex": to_hex([(int(vals[i]) >> 16) & 255, (int(vals[i]) >> 8) & 255,
                                         int(vals[i]) & 255]), "count": int(counts[i])} for i in order]}
    if keep.any():
        ys, xs = np.nonzero(keep)
        res["tight_bbox"] = [int(x0 + xs.min()), int(y0 + ys.min()), int(xs.max() - xs.min() + 1),
                             int(ys.max() - ys.min() + 1)]
    print(compact_json(res))


# ----------------------------------------------------------------------------- track

def label_components(mask: np.ndarray):
    """8-connected component labels (-1 outside the mask) and the size of each component."""
    H, W = mask.shape
    lab = np.full((H, W), -1, dtype=np.int64)
    sizes = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0] >= 0:
            continue
        cid = len(sizes)
        lab[y0, x0] = cid
        q = deque([(int(y0), int(x0))])
        n = 0
        while q:
            y, x = q.popleft()
            n += 1
            for dy, dx in NEIGH8:
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and lab[ny, nx] < 0:
                    lab[ny, nx] = cid
                    q.append((ny, nx))
        sizes.append(n)
    return lab, np.array(sizes, dtype=np.int64)


def frame_table(d: Path):
    """Unique frames of a measured animation: rows with frame, source_frame, source_frames, start_ms,
    hold_ms; plus the file's lossy flag and dedupe delta. Older folders fall back to metrics.json."""
    m = json.loads((d / "metrics.json").read_text())
    anim = m.get("animation")
    if not anim:
        raise SystemExit("error: this folder was measured from a still image; track needs an animation")
    idx = d / "derived" / "frames" / "index.json"
    if idx.exists():
        rows = json.loads(idx.read_text())["frames"]
    else:
        cols, rr = anim["frames"]["columns"], anim["frames"]["rows"]
        rows = [dict(zip(cols, r)) for r in rr]
        t = 0
        for k, r in enumerate(rows):
            nxt = rows[k + 1]["source_frame"] if k + 1 < len(rows) else anim["source_frames"]
            r.setdefault("source_frames", nxt - r["source_frame"])
            r.setdefault("start_ms", t)
            t += r["hold_ms"]
    have = [r for r in rows if (d / "derived" / "frames" / f"{r['frame']:03d}.png").exists()]
    if len(have) < len(rows):
        print(f"warning: only {len(have)} of {len(rows)} frames are in derived/frames (measured with an "
              "older tool); remeasure for the full file")
    lossy = bool(m["input"].get("lossy_encoding"))
    delta = (anim.get("dedupe") or {}).get("color_delta_oklab", FRAME_DELTA if lossy else 0.0)
    return have, lossy, delta, m


def parse_hexes(text):
    out = []
    for hx in (text or "").split(","):
        hx = hx.strip().lstrip("#")
        if len(hx) == 6:
            out.append([int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)])
    return np.array(out, dtype=np.uint8).reshape(-1, 3)


def best_shift(a, b, pd, delta, valid, smax):
    """Integer shift (dx, dy) of a that best predicts b inside the box, by mismatching pixels."""
    H, W = a.shape
    res = {}
    for dy in range(-smax, smax + 1):
        for dx in range(-smax, smax + 1):
            ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
            xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
            sa, sb = a[ys, xs], b[yd, xd]
            v = valid[yd, xd]
            if v.sum() < 0.3 * valid.sum():
                continue
            res[(dx, dy)] = change_mask(sa, sb, pd, delta)[v].mean()
    return res


def track(args):
    d = Path(args.dir).expanduser().resolve()
    rows, lossy, delta, m = frame_table(d)
    if len(rows) < 2:
        raise SystemExit("error: fewer than two frames to track")
    x, y, w, h = parse_box(args.box)
    first = np.asarray(Image.open(d / "derived" / "frames" / f"{rows[0]['frame']:03d}.png").convert("RGBA"))
    H, W = first.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 - x0 < 2 or y1 - y0 < 2:
        raise SystemExit("error: box lies outside the frames or is smaller than 2x2")
    crops = [np.asarray(Image.open(d / "derived" / "frames" / f"{r['frame']:03d}.png").convert("RGBA"))
             [y0:y1, x0:x1] for r in rows]
    # index the box's colors (frames are palette-snapped, so colors are exact palette entries)
    keys = [(c[..., 0].astype(np.int64) << 16) | (c[..., 1].astype(np.int64) << 8) | c[..., 2] for c in crops]
    keys = [np.where(c[..., 3] >= 128, k, -1) for c, k in zip(crops, keys)]
    uk = np.unique(np.concatenate([k.ravel() for k in keys]))
    uk = uk[uk >= 0]
    rgb = np.stack([(uk >> 16) & 255, (uk >> 8) & 255, uk & 255], axis=1).astype(np.uint8)
    lab = srgb_to_oklab(rgb)
    pd = pair_distance(lab)
    idx = [np.where(k >= 0, np.searchsorted(uk, k), -1) for k in keys]
    # background: the given colors, or the most common color on the box border across frames;
    # colors within exclude_delta of a background color count as background too
    ex = parse_hexes(args.exclude)
    if len(ex) == 0:
        border = np.concatenate([np.concatenate([i[0], i[-1], i[:, 0], i[:, -1]]) for i in idx])
        border = border[border >= 0]
        auto = int(np.bincount(border).argmax()) if len(border) else None
        ex = rgb[[auto]] if auto is not None else ex
        ex_auto = True
    else:
        ex_auto = False
    ex_delta = args.exclude_delta if args.exclude_delta is not None else (0.04 if lossy else 0.0)
    if len(ex):
        dex = np.linalg.norm(lab[:, None, :] - srgb_to_oklab(ex)[None, :, :], axis=2).min(axis=1)
        is_bg_color = np.append(dex <= max(ex_delta, 1e-9), True)       # last entry: transparent
    else:
        is_bg_color = np.append(np.zeros(len(lab), bool), True)
    min_comp = args.min_component or (3 if lossy else 1)
    bh, bw = y1 - y0, x1 - x0
    ring = np.zeros((bh, bw), bool)
    rw = max(1, min(2, bw // 8, bh // 8))
    ring[:rw], ring[-rw:], ring[:, :rw], ring[:, -rw:] = True, True, True, True
    smax = max(1, min(6, bw // 4, bh // 4))
    # camera or background motion: a shift that predicts the box border much better than no shift.
    # It is judged on the border so a sprite moving inside the box is never taken for the camera;
    # pixels that only the shift explains belong to the moving background, not the subject.
    shifts = [(0, 0)]
    for j in range(1, len(idx)):
        res = best_shift(idx[j - 1], idx[j], pd, delta, ring, smax)
        z = res.get((0, 0), 1.0)
        bs = min(res, key=res.get)
        shifts.append(bs if bs != (0, 0) and res[bs] < 0.5 * z and z > 0.2 else (0, 0))
    # colors that move with the camera: when the box shifts as a whole, a color whose pixels are mostly
    # explained by that shift (and not by standing still) is background, like an excluded color
    camera_colors = []
    if any(sh != (0, 0) for sh in shifts[1:]):
        moved = np.zeros(len(lab) + 1)
        seen = np.zeros(len(lab) + 1)
        for j in range(1, len(idx)):
            if shifts[j] == (0, 0):
                continue
            dx, dy = shifts[j]
            pred = shifted(idx[j - 1], dy, dx, -1)
            only = ~change_mask(pred, idx[j], pd, delta) & (pred >= 0) & change_mask(idx[j - 1], idx[j], pd, delta)
            np.add.at(moved, idx[j][only], 1)
            np.add.at(seen, idx[j].ravel(), 1)
        share = np.where(seen > 0, moved / np.maximum(seen, 1), 0)
        cam = (share >= 0.4) & ~is_bg_color
        cam[-1] = False
        if cam[:-1].any() and (~(is_bg_color | cam))[:-1].any():
            camera_colors = [to_hex(rgb[i]) for i in np.nonzero(cam[:-1])[0]]
            is_bg_color = is_bg_color | cam
    # static decoration (a check mark, a label) never changes: pixels whose color changes in at most 5%
    # of the steps; a subject component made almost only of such pixels is left out
    flips = np.zeros((bh, bw))
    for j in range(1, len(idx)):
        flips += change_mask(idx[j - 1], idx[j], pd, delta)
    static = flips <= 0.05 * max(len(idx) - 1, 1)
    def subject_masks(drop_static_px):
        dropped = 0
        per, masks = [], []
        for j, ix in enumerate(idx):
            fg = ~is_bg_color[ix]
            if drop_static_px:
                fg &= ~static
            sh = shifts[j] if j else (shifts[1] if len(shifts) > 1 else (0, 0))
            if sh != (0, 0):
                a = idx[j - 1] if j else idx[1]
                dx, dy = sh if j else (-sh[0], -sh[1])
                pred = shifted(a, dy, dx, -1)
                same_shift = ~change_mask(pred, ix, pd, delta) & (pred >= 0)
                same_zero = ~change_mask(a, ix, pd, delta)
                fg &= ~(same_shift & ~same_zero)
            lab_c, sizes = label_components(fg)
            if len(sizes):
                keep = sizes >= min_comp
                if not args.keep_static:
                    st = np.bincount(lab_c[lab_c >= 0], weights=static[lab_c >= 0], minlength=len(sizes))
                    is_static = st >= 0.9 * sizes
                    if (keep & ~is_static).any():
                        dropped = max(dropped, int(sizes[keep & is_static].sum()))
                        keep &= ~is_static
                fg = (lab_c >= 0) & keep[np.maximum(lab_c, 0)]
            masks.append(fg)
            row = {"frame": rows[j]["frame"], "start_ms": int(rows[j]["start_ms"]), "hold_ms": int(rows[j]["hold_ms"]),
                   "pixels": int(fg.sum())}
            if fg.any():
                ys, xs = np.nonzero(fg)
                row.update(x=int(x0 + xs.min()), y=int(y0 + ys.min()), w=int(xs.max() - xs.min() + 1),
                           h=int(ys.max() - ys.min() + 1), cx=r3(x0 + xs.mean()), cy=r3(y0 + ys.mean()),
                           bottom=int(y0 + ys.max()))
            else:
                row.update(x=None, y=None, w=None, h=None, cx=None, cy=None, bottom=None)
            row["changed_px"] = (None if j == 0 else
                                 int((change_mask(idx[j - 1], ix, pd, delta) & (masks[j - 1] | fg)).sum()))
            row["background_shift"] = list(shifts[j]) if j else None
            per.append(row)
        return per, masks, dropped

    per, masks, dropped_static = subject_masks(False)
    # a subject that travels cannot own pixels that never change: then drop static pixels one by one
    # (an X mark the runner runs across would otherwise join it while they touch)
    cxs = [r["cx"] for r in per if r["cx"] is not None]
    travels = len(cxs) > 2 and np.median(np.abs(np.diff(cxs))) >= 0.5
    if travels and not args.keep_static:
        per, masks, d2 = subject_masks(True)
        dropped_static = max(dropped_static, int((static & ~is_bg_color[idx[0]]).sum()))
    union = np.zeros((bh, bw), bool)
    for fg in masks:
        union |= fg
    # distances are shares of the subject's size in one frame (the union of a traveling subject's
    # positions would make every pose look alike)
    area = max(int(np.median([int(fg.sum()) for fg in masks])), 1)
    U = len(idx)
    dist = np.zeros((U, U))
    for a in range(U):
        for b in range(a + 1, U):
            either = masks[a] | masks[b]
            diff = either & ((masks[a] != masks[b]) | change_mask(idx[a], idx[b], pd, delta))
            dist[a, b] = dist[b, a] = diff.sum() / area
    # pose distance: the same comparison after moving each frame so the subjects' centroids meet
    # (best of +-2 px around that), so a figure that travels still repeats on its drawing cycle
    pose = np.zeros((U, U))
    cent = [(int(round(r["cx"] - x0)), int(round(r["cy"] - y0))) if r["cx"] is not None else None for r in per]
    for a in range(U):
        for b in range(a + 1, U):
            if cent[a] is None or cent[b] is None:
                pose[a, b] = pose[b, a] = dist[a, b]
                continue
            best = None
            for ddy in range(-2, 3):
                for ddx in range(-2, 3):
                    dx_, dy_ = cent[a][0] - cent[b][0] + ddx, cent[a][1] - cent[b][1] + ddy
                    mb = shifted(masks[b], dy_, dx_, False)
                    ib = shifted(idx[b], dy_, dx_, -1)
                    either = masks[a] | mb
                    diff = either & ((masks[a] != mb) | change_mask(idx[a], ib, pd, delta))
                    v = diff.sum() / area
                    best = v if best is None or v < best else best
            pose[a, b] = pose[b, a] = best
    # a subject cut by the box edge (entering, leaving, wrapping) cannot be compared by pose
    edge = [r["x"] is not None and (r["x"] == x0 or r["x"] + r["w"] == x1) for r in per]
    if 0 < sum(edge) <= 0.4 * U:
        for a in range(U):
            if edge[a]:
                pose[a, :] = np.nan
                pose[:, a] = np.nan
                pose[a, a] = 0.0
    # uniform time grid, as in measure
    holds = [r["hold_ms"] for r in rows]
    dt, reps = frame_timeline([r["hold_ms"] // max(1, r.get("source_frames", 1)) or r["hold_ms"]
                               for r in rows])
    reps = [max(1, int(round(hms / dt))) for hms in holds]
    seq = [j for j in range(U) for _ in range(reps[j])]
    starts = [r["start_ms"] - rows[0]["start_ms"] for r in rows]
    cyc = period_block(dist, seq, dt, area, starts)
    pcyc = period_block(pose, seq, dt, area, starts)
    tol = max(2, int(DEDUPE_SHARE * area)) if lossy else 0
    # per-sample series for travel and bob
    S = len(seq)
    cx = np.array([per[j]["cx"] if per[j]["cx"] is not None else np.nan for j in seq], dtype=np.float64)
    cy = np.array([per[j]["cy"] if per[j]["cy"] is not None else np.nan for j in seq], dtype=np.float64)
    top = np.array([per[j]["y"] if per[j]["y"] is not None else np.nan for j in seq], dtype=np.float64)
    bot = np.array([per[j]["bottom"] if per[j]["bottom"] is not None else np.nan for j in seq], dtype=np.float64)

    def velocity(v, span):
        dv = np.diff(v)
        dv = dv[~np.isnan(dv)]
        if not len(dv):
            return None, 0
        med = np.median(dv[dv != 0]) if (dv != 0).any() else 0.0
        wrap = np.abs(dv) > span / 3
        if med:
            wrap |= (np.sign(dv) == -np.sign(med)) & (np.abs(dv) > span / 4)
        return float(dv[~wrap].mean()) if (~wrap).any() else 0.0, int(wrap.sum())

    vx, wraps_x = velocity(cx, bw)
    vy, wraps_y = velocity(cy, bh)
    # bob and travel are per drawing cycle: the pose period when there is one, else the box's period
    p = pcyc["period_samples"] if pcyc else (cyc["period_samples"] if cyc else None)

    def per_cycle_range(v):
        if np.isnan(v).all():
            return None
        if not p or S < p:
            return r3(np.nanmax(v) - np.nanmin(v))
        win = max(2, int(round(p)))
        rngs = [np.nanmax(v[s:s + win]) - np.nanmin(v[s:s + win]) for s in range(0, S - win + 1)
                if not np.isnan(v[s:s + win]).all()]
        return r3(float(np.median(rngs))) if rngs else None

    drawings = None
    if p:
        win = max(1, int(round(p)))
        counts = []
        for s in range(0, S - win + 1):
            ch = sum(1 for t in range(s + 1, s + win) if seq[t] != seq[t - 1] and not (pose[seq[t], seq[t - 1]] * area <= tol))
            counts.append(ch + 1)
        drawings = int(np.median(counts)) if counts else None
    region_holds = Counter()
    run = holds[0]
    for j in range(1, U):
        if dist[j, j - 1] * area <= tol:
            run += holds[j]
        else:
            region_holds[run] += 1
            run = holds[j]
    region_holds[run] += 1
    n_shift = sum(1 for s in shifts[1:] if s != (0, 0))
    name = args.name or f"box-{x0}-{y0}-{bw}x{bh}"
    summary_ = {
        "box": [x0, y0, bw, bh], "frames": U, "sample_ms": dt,
        "background": {"colors": [to_hex(c) for c in ex], "auto": ex_auto, "color_delta_oklab": ex_delta,
                       "moving_with_camera": camera_colors, "min_component_px": min_comp},
        "subject_area_px": int(union.sum()), "subject_px_per_frame": area,
        "period_ms": cyc["period_ms"] if cyc else None,
        "period_frames": cyc["period_samples"] if cyc else None,
        "period_confidence": cyc["confidence"] if cyc else None,
        "cycle": cyc,
        "pose_period_ms": pcyc["period_ms"] if pcyc else None,
        "pose_period_frames": pcyc["period_samples"] if pcyc else None,
        "pose_period_confidence": pcyc["confidence"] if pcyc else None,
        "drawings_per_cycle": drawings,
        "travel_px_per_cycle": ({"x": r3(vx * p), "y": r3(vy * p)} if (p and vx is not None) else None),
        "speed_px_per_s": {"x": r3(vx * 1000 / dt), "y": r3(vy * 1000 / dt)} if vx is not None else None,
        "wraps": wraps_x + wraps_y,
        "bob_px": {"top": per_cycle_range(top), "centroid_y": per_cycle_range(cy), "bottom": per_cycle_range(bot)},
        "sway_px": {"centroid_x": per_cycle_range(cx - np.arange(S) * (vx or 0.0))},
        "holds_ms_histogram": {str(k): v for k, v in sorted(region_holds.items())},
        "background_motion": {"frames_with_shift": n_shift,
                              "shifts": dict(Counter(f"{s[0]},{s[1]}" for s in shifts[1:] if s != (0, 0)))},
        "notes": [],
    }
    if summary_["wraps"]:
        summary_["notes"].append(f"{summary_['wraps']} jumps larger than a third of the box were read as the "
                                 "subject wrapping around and left out of travel and speed")
    if n_shift:
        summary_["notes"].append("the box content shifts as a whole on some frames (camera or scrolling "
                                 "background); pixels explained only by that shift were left out of the subject")
    if dropped_static:
        summary_["notes"].append(f"up to {dropped_static} px of static elements (never changing) were left "
                                 "out of the subject; --keep-static keeps them")
    summary_["static_px_left_out"] = dropped_static
    if int(union.sum()) == 0:
        summary_["notes"].append("no subject pixels: every pixel matched the background colors")
    tdir = d / "track"
    tdir.mkdir(exist_ok=True)
    full = dict(summary_, name=name, command=" ".join(sys.argv[1:]) if sys.argv else "",
                per_frame=table(per),
                conventions="native px of derived/frames; frame = derived/frames/NNN.png; period_frames "
                            "and travel are per sample_ms step (one video frame for videos)")
    (tdir / f"{name}.json").write_text(compact_json(full))
    allp = d / "track.json"
    alls = json.loads(allp.read_text()) if allp.exists() else {}
    alls[name] = summary_
    allp.write_text(compact_json(alls))
    track_plot(per, rows, (x0, y0, bw, bh), tdir / f"{name}.png")
    print(f"wrote {tdir / (name + '.json')} and track.json[{name}] (cite as [M: track.{name}.<field>])")
    print(f"box {x0},{y0},{bw},{bh}  background {', '.join(summary_['background']['colors'])}"
          f"{' (auto)' if ex_auto else ''}  subject area {int(union.sum())} px")
    print("frame  start_ms hold  x   y   w   h    cx     cy    changed")
    for r in per[:60]:
        print(f"{r['frame']:5d} {r['start_ms']:8d} {r['hold_ms']:4d} " +
              (f"{r['x']:3d} {r['y']:3d} {r['w']:3d} {r['h']:3d} {r['cx']:6.1f} {r['cy']:6.1f}"
               if r["x"] is not None else "  -   -   -   -      -      -") +
              f" {'' if r['changed_px'] is None else r['changed_px']:>6}")
    if len(per) > 60:
        print(f"... {len(per) - 60} more frames in the JSON file")
    print(f"period {summary_['period_ms']} ms = {summary_['period_frames']} steps of {dt} ms "
          f"({summary_['period_confidence']}), pose period {summary_['pose_period_ms']} ms, drawings per "
          f"cycle {drawings}, travel per cycle "
          f"{summary_['travel_px_per_cycle']}, bob {summary_['bob_px']}, holds {summary_['holds_ms_histogram']}")
    for n_ in summary_["notes"]:
        print(f"note: {n_}")


def track_plot(per, rows, box, path):
    """Top, bottom and centroid of the subject per frame, on a time axis, for a check by eye."""
    x0, y0, bw, bh = box
    total = max(1, rows[-1]["start_ms"] + rows[-1]["hold_ms"] - rows[0]["start_ms"])
    W, Hy, Hx = 900, 220, 160
    img = Image.new("RGB", (W + 60, Hy + Hx + 50), (20, 20, 20))
    dr = ImageDraw.Draw(img)
    fnt = font(11)

    def tx(t):
        return 50 + int((t - rows[0]["start_ms"]) / total * W)

    def yy(v):
        return 20 + int((v - y0) / max(bh, 1) * Hy)

    def xx(v):
        return 40 + Hy + int((v - x0) / max(bw, 1) * Hx)

    for r in per:
        if r["x"] is None:
            continue
        a, b = tx(r["start_ms"]), tx(r["start_ms"] + r["hold_ms"])
        dr.line([(a, yy(r["y"])), (b, yy(r["y"]))], fill=(255, 210, 60), width=2)
        dr.line([(a, yy(r["bottom"])), (b, yy(r["bottom"]))], fill=(90, 170, 255), width=2)
        dr.line([(a, yy(r["cy"])), (b, yy(r["cy"]))], fill=(200, 200, 200), width=1)
        dr.line([(a, xx(r["cx"])), (b, xx(r["cx"]))], fill=(120, 230, 120), width=2)
    dr.text((4, 4), "y: top (yellow), centroid (gray), bottom (blue); below: centroid x (green). "
            "Time left to right.", fill=(230, 230, 230), font=fnt)
    dr.text((4, 22), f"y{y0}", fill=(160, 160, 160), font=fnt)
    dr.text((4, 10 + Hy), f"y{y0 + bh}", fill=(160, 160, 160), font=fnt)
    dr.text((4, 40 + Hy), f"x{x0}", fill=(160, 160, 160), font=fnt)
    dr.text((4, 30 + Hy + Hx), f"x{x0 + bw}", fill=(160, 160, 160), font=fnt)
    img.save(path)


# ----------------------------------------------------------------------------- sheet contract

SHEET_SCHEMA = "pixel-art-sheet/1"

# field -> {value: definition}; the single source of truth for the controlled vocabulary
ENUMS: dict[str, dict[str, str]] = {
    "status": {"complete": "every section written and `check` passes",
               "partial": "budget or input problems left sections incomplete (say which in Open questions)"},
    "input_kind": {
        "still": "one finished artwork",
        "animation": "frames meant to play as motion (loop, cycle, effect)",
        "process-recording": "frames showing one artwork being built (sketch to final, timelapse)",
        "tutorial": "instructional sheet or animation: annotated steps or text teaching a technique",
        "collection": "many separate sprites, icons or variants on one sheet",
        "comparison": "deliberate side-by-side: A/B variants, before/after, reference photo vs pixel version",
        "editor-screenshot": "the art shown inside an editor UI (canvas, layers or palette panels visible)",
        "non-pixel-reference": "not pixel art (painting, photo, smooth illustration) kept as a reference"},
    "pixel_art": {"yes": "grid-aligned, limited palette, deliberate pixel placement",
                  "partial": "pixel art mixed with non-pixel elements (smooth gradients, filters, overlays, mixels)",
                  "no": "not pixel art", "uncertain": "the evidence does not settle it (say why)"},
    "purpose": {"game-sprite": "character, enemy, item or prop for a game", "game-scene": "playfield or screen mock-up",
                "tileset": "repeatable tiles", "ui": "HUD, bars, frames, buttons", "icon-set": "icons or emblems",
                "portrait": "bust or face", "character-art": "full character illustration (not a game sprite)",
                "landscape": "environment or scenery", "illustration": "narrative or decorative scene",
                "animation-loop": "looping motion piece", "vfx": "effect: fire, magic, impact, weather",
                "tutorial": "teaching material", "study": "exercise, test or style study", "other": "say what"},
    "grid_confidence": {"high": "", "medium": "", "low": "", "none": "no grid (not grid-aligned or native 1x)",
                        "forced": "grid set by --scale after a visual measurement"},
    "canvas_class": {"micro": "longest native side <= 16", "small": "17-32", "medium": "33-64",
                     "large": "65-128", "xlarge": "129-320", "huge": "> 320", "n/a": "no native grid"},
    "palette_reliability": {"exact": "lossless source, exact colors", "clustered": "lossy or resampled source, colors merged",
                            "approximate": "low grid confidence or heavy compression", "unknown": ""},
    "value_key": {"high": "mostly light values", "middle": "", "low": "mostly dark values"},
    "contrast": {"high": "near-full value range with strong adjacent contrasts", "medium": "",
                 "low": "compressed value range"},
    "temperature": {"warm": "", "cool": "", "neutral": "", "warm-light-cool-shadow": "", "cool-light-warm-shadow": "",
                    "mixed": "no single temperature logic"},
    "projection": {"side": "side view (platformer, fighter)", "front": "frontal view", "three-quarter":
                   "3/4 top-down (JRPG)", "top-down": "pure overhead", "isometric": "2:1 pixel lines, no vanishing point",
                   "perspective": "vanishing points", "flat-graphic": "no spatial depth (icons, UI, patterns)",
                   "mixed": "", "n/a": ""},
    "outline": {"none": "no contour; shapes separated by value or color", "black": "near-black single-color contour",
                "dark-uniform": "one dark non-black contour color", "colored": "contour is a dark shade of each local color",
                "selective": "contour lightens or breaks on the lit side (selout)",
                "interior-only": "interior lines but no outer contour", "mixed": "different policies per element",
                "n/a": ""},
    "anti_aliasing": {"none": "hard stair-steps everywhere", "manual-sparse": "a few hand-placed in-between pixels on key curves",
                      "manual-heavy": "in-between colors along most edges", "resampled-blur":
                      "in-between colors produced by scaling or filters, uniform halos", "n/a": ""},
    "dithering": {"none": "", "ordered": "regular matrix pattern (Bayer-like) over gradients, often tool-made",
                  "checker-transitions": "hand-placed checkerboard bands at ramp transitions only",
                  "stylized-texture": "deliberate patterns (lines, dots, hatching) as texture or material",
                  "noise": "irregular scattered pixels", "mixed": "", "n/a": ""},
    "shading": {"flat": "one color per area", "cel": "2-3 hard-edged tones per material",
                "ramp": "stepped ramps of 3-6 tones following form", "painterly-clusters": "irregular brush-like clusters of many tones",
                "pillow": "shading follows the outline inward regardless of the light", "dither-based": "tones made mainly by dithering",
                "mixed": "", "n/a": ""},
    "detail_density": {"low": "large flat shapes, few clusters per element", "medium": "",
                       "high": "many small clusters, textures, 1-px features"},
    "confidence": {"high": "", "medium": "", "low": ""},
}
LIST_ENUMS = {"secondary_kinds": "input_kind"}
SCORED = {
    "style_axes": {"detail": "1 minimal .. 5 intricate", "realism": "1 iconic/symbolic .. 5 naturalistic proportions and light",
                   "volume": "1 flat .. 5 strongly modeled form", "painterliness": "1 clean graphic clusters .. 5 brush-like",
                   "stylization": "1 literal .. 5 strongly exaggerated shapes/proportions",
                   "hardware_fidelity": "1 free modern .. 5 obeys a real console's limits"},
    "quality": {"readability": "subject, pose and focal point read at glance size",
                "light_coherence": "consistent light; form and materials read",
                "palette_economy": "every color has a role; ramps clear; no near-duplicates",
                "composition": "placement, balance, focal hierarchy, negative space",
                "technical_cleanliness": "intentional clusters and lines; no unintended noise, banding, jaggies or mixels",
                "expressiveness": "mood, character or story conveyed"},
}
GENERATION_METHODS = {
    "hand-grid": "pixels authored directly as a grid or ASCII map (icons, small sprites, 1-bit, UI)",
    "parametric-spec": "regions + material ramps + a light model rendered by script (the current pxl.py approach)",
    "vector-raster": "shapes drawn on a canvas, rasterized to the grid, then quantized and cleaned",
    "paint-downscale": "painted or composed at high resolution, downscaled, palette-quantized, hand-cleaned",
    "3d-prerender": "3D model rendered at low resolution with palette/toon shading",
    "procedural": "noise, tiles, L-systems or particles generate the content",
    "palette-animation": "color cycling or palette swaps animate or vary the art",
    "frame-by-frame": "hand-keyed animation poses and in-betweens",
}
FIT_VALUES = ["high", "medium", "low", "n/a"]
TECHNIQUES = ("hue-shifted-ramps shared-ramps limited-palette black-outline colored-outline selective-outline "
              "interior-lines manual-aa single-pixel-highlights rim-light bounce-light cast-shadow specular-highlight "
              "ambient-occlusion checker-dither ordered-dither stylized-dither cluster-texture noise-texture "
              "value-grouping silhouette-first shape-language negative-space detail-gradient suggestion-over-rendering "
              "atmospheric-perspective parallax-layers tile-repetition mirrored-symmetry color-cycling palette-swap "
              "subpixel-animation squash-stretch smear-frames held-frames anticipation secondary-motion "
              "downscale-artifacts rotsprite-artifacts gradient-banding mixels").split()
REQUIRED_KEYS = ["schema", "id", "status", "source", "source_sha256", "analyzed_on", "measure_commands",
                 "input_kind", "secondary_kinds", "pixel_art", "attribution", "subject", "purpose", "native_size",
                 "pixel_scale", "grid_confidence", "canvas_class", "main_subject_size", "palette_size",
                 "palette_reliability", "palette_match", "value_key", "contrast", "temperature", "projection",
                 "outline", "anti_aliasing", "dithering", "shading", "light", "detail_density", "style_axes",
                 "mood", "techniques", "likely_process", "generation_fit", "quality", "animation",
                 "confidence", "tags"]
SECTIONS = ["## 1. Intake", "## 2. First read", "## 3. Inventory", "## 4. Measurements", "## 5. Formal analysis",
            "## 6. Pixel craft", "## 7. Motion", "## 8. Interpretation", "## 9. Process reconstruction",
            "## 10. Evaluation", "## 11. Lessons for generation", "## 12. Open questions",
            "## Evidence index"]
KIND_SECTIONS = {"tutorial": "## Tutorial content", "comparison": "## Comparison",
                 "collection": "## Collection system"}
# required subheadings inside a kind's section, in order; tutorials also tag each taught rule's provenance
KIND_SUBSECTIONS = {"tutorial": ["### Steps", "### Rules taught", "### Lesson evaluation"]}
RULE_PROVENANCE = ["taught and shown", "stated only", "shown, not stated", "contradicted"]
VAGUE = ["vibrant", "stunning", "beautiful", "nice", "eye-catching", "masterful", "great use", "well done",
         "amazing", "pops", "gorgeous", "striking", "lovely"]
TAG_RE = re.compile(r"\[(M|O|I|S)(?:\s*[:;]\s*(high|medium|low)\b)?(?:(?:\s*[:;,]|\s)[^\]\n]*)?\]")
BOX_RE = re.compile(r"\bbox\((\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)")
PBOX_RE = re.compile(r"\bpbox\(([\w.\-]+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)")

TEMPLATE = """---
schema: {schema}
id: <collection>/<slug>
status: complete
source: /absolute/path/of/the/input
source_sha256: <metrics.input.sha256>
analyzed_on: YYYY-MM-DD
measure_commands: ["<every measure command you ran, exactly>"]
input_kind: still
secondary_kinds: []
pixel_art: yes
attribution: null            # visible signature, handle or watermark text only
subject: <one sentence>
purpose: illustration
native_size: [w, h]          # null when there is no grid
pixel_scale: 6               # source px per native px; [sx, sy] if they differ; null if no grid
grid_confidence: high
canvas_class: large
main_subject_size: [w, h]    # native px of the main subject's box; for collections the typical item
palette_size: 17             # verified count of real colors
palette_reliability: clustered
palette_match: null          # a known palette from metrics, or null
value_key: low
contrast: high
temperature: warm-light-cool-shadow
projection: front
outline: colored
anti_aliasing: manual-sparse
dithering: none
shading: ramp
light: {{direction: top-left, sources: 1, notes: "<rim light from the right>"}}
detail_density: high
style_axes: {{detail: 4, realism: 3, volume: 4, painterliness: 2, stylization: 3, hardware_fidelity: 1}}
mood: [ominous, regal]
techniques: [hue-shifted-ramps, colored-outline]
likely_process: [silhouette-block-in, flat-colors, ramp-shading, manual-aa, highlights]
generation_fit: {{hand-grid: low, parametric-spec: medium, vector-raster: low, paint-downscale: medium, 3d-prerender: low, procedural: n/a, palette-animation: n/a, frame-by-frame: n/a}}
quality: {{readability: 4, light_coherence: 4, palette_economy: 4, composition: 4, technical_cleanliness: 4, expressiveness: 5}}
animation: null              # or {{distinct_frames: 10, cycle_frames: 14, cycle_ms: 1600, holds_ms: {{"100": 12, "200": 2}}}}
confidence: medium
tags: [portrait, fantasy]
---"""


def schema_cmd(_args):
    out = [TEMPLATE.format(schema=SHEET_SCHEMA), "", "Allowed values (field: value = definition)"]
    for k, vals in ENUMS.items():
        out.append(f"- {k}: " + "; ".join(f"{v}" + (f" = {d}" if d else "") for v, d in vals.items()))
    out.append("- secondary_kinds: list of input_kind values (other kinds that also apply)")
    for k, axes in SCORED.items():
        out.append(f"- {k} (integers 1-5): " + "; ".join(f"{a} = {d}" for a, d in axes.items()))
    out.append("- quality anchors: 1 fails or hurts the piece, 3 competent with clear issues, 5 exemplary reference")
    out.append("- generation_fit (high|medium|low|n/a per method): " +
               "; ".join(f"{m} = {d}" for m, d in GENERATION_METHODS.items()))
    out.append("- techniques: kebab-case; prefer these names, add new ones when none fits: " + ", ".join(TECHNIQUES))
    out.append("")
    out.append("Required headings, in order: " + " | ".join(SECTIONS))
    out.append("Also required when the kind (primary or secondary) applies, placed between "
               "## 4. Measurements and ## 5. Formal analysis: " +
               "; ".join(f"{k} -> {h}" for k, h in KIND_SECTIONS.items()))
    for k, subs in KIND_SUBSECTIONS.items():
        out.append(f"Inside {KIND_SECTIONS[k]}, in order: " + " | ".join(subs) +
                   ("; each numbered rule under ### Rules taught starts with one of " +
                    ", ".join(f"**{pv}**" for pv in RULE_PROVENANCE) if k == "tutorial" else ""))
    out.append("Evidence tags: [M] measured, [O] observed, [I:high|medium|low] inferred, [S:...] speculative.")
    out.append("Boxes: box(x,y,w,h) in native px of derived/native.png; pbox(<part>,x,y,w,h) for parts/<part>/.")
    print("\n".join(out))


def _palette_hexes(d: Path) -> set[str]:
    hexes = set()
    for mj in d.rglob("metrics.json"):
        try:
            rows = json.loads(mj.read_text())["palette"]["colors"]["rows"]
            hexes |= {r[1].lower() for r in rows}
        except Exception:
            pass
    return hexes


def _native_size(d: Path):
    try:
        n = json.loads((d / "metrics.json").read_text())["native"]
        return n["width"], n["height"]
    except Exception:
        return None


def _yaml_bools_to_words(fm: dict) -> dict:
    """YAML 1.1 reads bare yes/no as booleans; the vocabulary means the words."""
    return {k: ("yes" if v is True else "no" if v is False else v) for k, v in fm.items()}


def check_sheet(d: Path):
    """Validate d/sheet.md. Returns (errors, warnings, front matter, summary line)."""
    import yaml
    errors, warns = [], []
    sheet = d / "sheet.md"
    if not sheet.exists():
        return [f"{sheet} not found"], [], {}, "FAIL: no sheet"
    text = sheet.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ["sheet.md must start with a YAML front matter block between --- lines"], [], {}, "FAIL"
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        return [f"front matter is not valid YAML: {e}"], [], {}, "FAIL"
    if not isinstance(fm, dict):
        return ["front matter must be a YAML mapping"], [], {}, "FAIL"
    fm = _yaml_bools_to_words(fm)
    body = text[m.end():]
    for k in REQUIRED_KEYS:
        if k not in fm:
            errors.append(f"front matter: missing key `{k}`")
    if fm.get("schema") != SHEET_SCHEMA:
        errors.append(f"front matter: schema must be `{SHEET_SCHEMA}`")
    for k, allowed in ENUMS.items():
        if k in fm and fm[k] not in allowed:
            errors.append(f"front matter: `{k}: {fm[k]}` not in {list(allowed)}")
    for k, base in LIST_ENUMS.items():
        for v in fm.get(k) or []:
            if v not in ENUMS[base]:
                errors.append(f"front matter: `{k}` value `{v}` not in {list(ENUMS[base])}")
    for k, axes in SCORED.items():
        v = fm.get(k)
        if not isinstance(v, dict) or set(v) != set(axes) or \
                not all(isinstance(x, int) and 1 <= x <= 5 for x in v.values()):
            errors.append(f"front matter: `{k}` must map exactly {list(axes)} to integers 1-5")
    gf = fm.get("generation_fit")
    if not isinstance(gf, dict) or set(gf) != set(GENERATION_METHODS) or \
            not all(x in FIT_VALUES for x in gf.values()):
        errors.append(f"front matter: `generation_fit` must map exactly {list(GENERATION_METHODS)} to {FIT_VALUES}")
    for k in ("measure_commands", "mood", "techniques", "likely_process", "tags"):
        if k in fm and not (isinstance(fm[k], list) and fm[k]):
            errors.append(f"front matter: `{k}` must be a non-empty list")
    # headings
    pos = -1
    for h in SECTIONS:
        mm = re.search(rf"^{re.escape(h)}\b", body, re.M)
        if not mm:
            errors.append(f"missing heading `{h}`")
        elif mm.start() < pos:
            errors.append(f"heading `{h}` is out of order")
        else:
            pos = mm.start()
    kinds = {fm.get("input_kind")} | set(fm.get("secondary_kinds") or [])
    meas = re.search(r"^## 4\. Measurements\b", body, re.M)
    formal = re.search(r"^## 5\. Formal analysis\b", body, re.M)
    for kind, h in KIND_SECTIONS.items():
        mm = re.search(rf"^{re.escape(h)}\b", body, re.M)
        if kind in kinds and not mm:
            errors.append(f"input kind `{kind}` requires the heading `{h}`")
        elif mm and meas and formal and not (meas.start() < mm.start() < formal.start()):
            errors.append(f"`{h}` must sit between `## 4. Measurements` and `## 5. Formal analysis`")
    for kind, subs in KIND_SUBSECTIONS.items():
        mm = re.search(rf"^{re.escape(KIND_SECTIONS[kind])}\b", body, re.M)
        if kind not in kinds or not mm:
            continue
        nxt = re.search(r"^## ", body[mm.end():], re.M)
        sect = body[mm.end(): mm.end() + nxt.start()] if nxt else body[mm.end():]
        spos = -1
        for s in subs:
            sm = re.search(rf"^{re.escape(s)}\b", sect, re.M)
            if not sm:
                errors.append(f"`{KIND_SECTIONS[kind]}` needs the subheading `{s}`")
            elif sm.start() < spos:
                errors.append(f"subheading `{s}` is out of order")
            else:
                spos = sm.start()
        if kind == "tutorial":
            rm = re.search(r"^### Rules taught\b(.*?)(?=^### |\Z)", sect, re.M | re.S)
            items = re.findall(r"^\d+\.\s+(.*)$", rm.group(1), re.M) if rm else []
            if rm and not items:
                errors.append("`### Rules taught` needs a numbered list of rules")
            bad = [i + 1 for i, it in enumerate(items)
                   if not any(re.match(rf"\*\*{re.escape(pv)}\*\*", it.strip(), re.I) for pv in RULE_PROVENANCE)]
            untagged = [i + 1 for i, it in enumerate(items) if not TAG_RE.search(it)]
            if untagged:
                errors.append(f"rules {untagged[:10]} in `### Rules taught` need their own evidence tag")
            if bad:
                errors.append(f"rules {bad[:10]} in `### Rules taught` must start with a bold provenance: "
                              + ", ".join(f"**{pv}**" for pv in RULE_PROVENANCE))
    # colors, boxes, crops
    known = _palette_hexes(d)
    used = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", body)}
    unknown = sorted(used - known)
    if unknown:
        errors.append(f"hex colors not in any measured palette (copy hex from metrics.json or `stats`): {unknown[:12]}")
    size = _native_size(d)
    for bx in BOX_RE.finditer(body):
        x, y, w, h = map(int, bx.groups())
        if size and (x + w > size[0] or y + h > size[1] or w == 0 or h == 0):
            errors.append(f"{bx.group(0)} is outside the native image {size[0]}x{size[1]}")
    for bx in PBOX_RE.finditer(body):
        part, x, y, w, h = bx.group(1), *map(int, bx.groups()[1:])
        ps = _native_size(d / "parts" / part)
        if ps is None:
            errors.append(f"{bx.group(0)}: parts/{part}/metrics.json not found")
        elif x + w > ps[0] or y + h > ps[1]:
            errors.append(f"{bx.group(0)} is outside parts/{part} ({ps[0]}x{ps[1]})")
    refs = set(re.findall(r"(?:parts/[\w.\-]+/)?crops/[\w.\-]+\.png", body))
    for r in sorted(refs):
        if not (d / r).exists():
            errors.append(f"referenced file {r} does not exist")
    for f in sorted((d / "crops").glob("*.png")) if (d / "crops").exists() else []:
        if f"crops/{f.name}" not in refs:
            warns.append(f"crops/{f.name} is not referenced in the sheet")
    # evidence discipline
    tags = TAG_RE.findall(body)
    counts = Counter(t for t, _ in tags)
    if len(tags) < 25:
        errors.append(f"only {len(tags)} evidence tags ([M]/[O]/[I:..]/[S:..]); claims need their basis")
    bare = sum(1 for t, c in tags if t in "IS" and not c)
    if bare:
        warns.append(f"{bare} [I]/[S] tags without a confidence (use [I:medium], [S:low], ...)")
    low = body.lower()
    for w in VAGUE:
        n = len(re.findall(rf"\b{re.escape(w)}\b", low))
        if n:
            warns.append(f"vague word `{w}` x{n}: replace with what is observed and where")
    if fm.get("status") == "partial":
        warns.append("status is partial")
    words = len(re.findall(r"\w+", body))
    long_kinds = {"tutorial", "comparison", "collection"}
    ceiling = 8000 if (kinds & long_kinds or (d / "parts").is_dir()) else 6500
    if words > ceiling:
        warns.append(f"{words} words: over the {ceiling:,}-word ceiling for this input; readers compare many "
                     "sheets, so cut repetition")
    errors = list(dict.fromkeys(errors))
    line = (f"{'FAIL' if errors else 'PASS'}: {len(errors)} errors, {len(warns)} warnings, {words} words, "
            f"tags M={counts['M']} O={counts['O']} I={counts['I']} S={counts['S']}")
    return errors, warns, fm, line


def check(args):
    errors, warns, _, line = check_sheet(Path(args.dir).expanduser().resolve())
    for e in errors:
        print(f"ERROR {e}")
    for w in warns:
        print(f"WARN  {w}")
    print(line)
    if errors:
        raise SystemExit(1)


MEDIA_EXT = {".png", ".gif", ".jpg", ".jpeg", ".webp", ".bmp", ".tga", ".tif", ".tiff",
             ".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "unnamed"


DEFAULT_ROOT_NAME = "pixel-art-analysis"   # created under the current directory when no root is given


def out_dir_for(path: Path, root: Path) -> Path:
    """<analysis root>/<slug of the input's folder name>/<slug of the file name>/"""
    return root / slugify(path.parent.name) / slugify(path.name)


def is_media(path: Path) -> bool:
    if path.suffix.lower() in MEDIA_EXT:
        return True
    try:
        with Image.open(path):
            return True
    except Exception:
        pass
    if shutil.which("ffprobe"):
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=codec_type", "-of", "csv=p=0", str(path)],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        return r.returncode == 0 and "video" in r.stdout
    return False


def plan(args):
    """One line per input: state, output folder, input. States: complete, partial (folder exists,
    sheet missing or failing check), new, not-media, stale-tool (complete, other tool version)."""
    root = (Path(args.root).expanduser() if args.root else Path.cwd() / DEFAULT_ROOT_NAME).resolve()
    files: list[Path] = []
    for a in args.inputs:
        p = Path(a).expanduser().resolve()
        if p.is_dir():   # the analysis root may sit inside an input folder: never treat its files as inputs
            files += sorted(f for f in p.rglob("*") if f.is_file() and not f.is_relative_to(root))
        elif p.is_file():
            files.append(p)
        else:
            print(f"missing\t-\t{p}")
    counts = Counter()
    for f in files:
        if not is_media(f):
            state, out = "not-media", "-"
        else:
            out = out_dir_for(f, root)
            if not out.exists():
                state = "new"
            else:
                errors, _, fm, _ = check_sheet(out)
                state = "complete" if not errors and fm.get("status") == "complete" else "partial"
                try:
                    ver = json.loads((out / "metrics.json").read_text())["tool"]["version"]
                    if state == "complete" and ver != VERSION:
                        state = "stale-tool"
                except Exception:
                    pass
        counts[state] += 1
        print(f"{state}\t{out}\t{f}")
    print("# " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) + f"  (tool {VERSION}, root {root})")


def index(args):
    """Build <root>/index.jsonl and <root>/INDEX.md from every <root>/<collection>/<slug>/sheet.md."""
    import yaml
    root = Path(args.root).expanduser().resolve()
    rows = []
    for sheet in sorted(root.glob("*/*/sheet.md")):
        m = re.match(r"^---\n(.*?)\n---\n", sheet.read_text(), re.S)
        try:
            fm = yaml.safe_load(m.group(1)) if m else None
        except yaml.YAMLError:
            fm = None
        if not isinstance(fm, dict):
            rows.append({"id": str(sheet.parent.relative_to(root)), "status": "unreadable"})
            continue
        fm = _yaml_bools_to_words(fm)
        fm["sheet"] = str(sheet.relative_to(root))
        rows.append(fm)
    with open(root / "index.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, default=str) + "\n")
    lines = ["# Pixel-art reference sheets", "",
             f"{len(rows)} sheets. Machine-readable copy: `index.jsonl`. Each sheet: `<id>/sheet.md`.", "",
             "| id | kind | subject | native | colors | outline | shading | best methods | status |",
             "|---|---|---|---|---|---|---|---|---|"]
    by_tech: dict[str, list[str]] = {}
    for r in rows:
        gf = r.get("generation_fit") or {}
        best = ", ".join(k for k, v in gf.items() if v == "high") if isinstance(gf, dict) else ""
        size = r.get("native_size")
        size = f"{size[0]}x{size[1]}" if isinstance(size, list) and len(size) == 2 else "-"
        subj = str(r.get("subject", "")).replace("|", "/")[:90]
        lines.append(f"| [{r.get('id')}]({r.get('id')}/sheet.md) | {r.get('input_kind', '-')} | {subj} | {size} | "
                     f"{r.get('palette_size', '-')} | {r.get('outline', '-')} | {r.get('shading', '-')} | {best} | "
                     f"{r.get('status', '-')} |")
        for t in r.get("techniques") or []:
            by_tech.setdefault(str(t), []).append(str(r.get("id")))
    lines += ["", "## Sheets by technique", ""]
    for t, ids in sorted(by_tech.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        lines.append(f"- **{t}** ({len(ids)}): " + ", ".join(ids))
    (root / "INDEX.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {root / 'INDEX.md'} and {root / 'index.jsonl'} ({len(rows)} sheets)")


def _tool(tool, argv, cwd=None):
    """Run a measure_art.py (this one, or --tool PATH for an older copy) and return (code, output)."""
    r = subprocess.run([sys.executable, str(tool)] + [str(a) for a in argv], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, cwd=cwd)
    return r.returncode, r.stdout + r.stderr


def _sprite_frame(w, h, x, y, q, body=(200, 60, 50), bg=(30, 40, 60), stripes=None, scroll=0):
    """Native frame: optional vertical stripes scrolling by `scroll` px, and a 8x10 sprite at (x, y) in
    pose q (0-7: legs and arm swing), wrapped around the canvas width."""
    a = np.zeros((h, w, 3), np.uint8)
    a[:] = bg
    if stripes is not None:
        cols = ((np.arange(w) + scroll) // 3) % 2 == 0
        a[:, cols] = stripes
    put = lambda yy, xx, c: a.__setitem__((slice(yy, yy + 1), (x + xx) % w), c)
    for dy in range(10):
        for dx in range(8):
            put(y + dy, dx, body)
    put(y + 2, 5, (250, 240, 220))
    put(y + 3, 5, (250, 240, 220))
    swing = [0, 1, 2, 3, 3, 2, 1, 0][q]
    for dy in range(4):                                  # legs
        put(y + 10 + dy, 1 + swing, (240, 200, 60))
        put(y + 10 + dy, 6 - swing, (90, 30, 30))
    for dx in range(3):                                  # arm
        put(y + 4 + (swing > 1), 8 + dx - swing, (240, 200, 60))
    return a


def _palette_case(tool, tmp: Path):
    """Entry 9: a small accent close to a large color (#ea4f36 beside #e73d3d, 0.033 OKLab apart)
    must survive the default lossy merge or be flagged in palette.absorbed_visible_colors."""
    a = np.zeros((24, 32, 3), np.uint8)
    a[:] = (40, 30, 60)
    a[4:20, 4:28] = (0xe7, 0x3d, 0x3d)
    a[6:9, 6:9] = (0xea, 0x4f, 0x36)            # 9 px accent, 1.2% of the canvas (apple: 1.3%)
    a[14:18, 20:24] = (250, 230, 200)
    Image.fromarray(np.kron(a, np.ones((6, 6, 1), np.uint8))).save(tmp / "accent.jpg", quality=90)
    out = tmp / "accent"
    _tool(tool, ["measure", tmp / "accent.jpg", "--out", out, "--palettes-dir", "", "--scale", "6"])
    m = json.loads((out / "metrics.json").read_text()) if (out / "metrics.json").exists() else {}
    p = m.get("palette", {})
    kept = any(r[1] == "#ea4f36" or (abs(int(r[1][1:3], 16) - 0xea) <= 6 and abs(int(r[1][3:5], 16) - 0x4f) <= 6
                                     and abs(int(r[1][5:7], 16) - 0x36) <= 6)
               for r in p.get("colors", {}).get("rows", []) if r[2] >= 0.005)
    flagged = [r[0] for r in (p.get("absorbed_visible_colors") or {}).get("rows", [])]
    return [("palette: a 1.2% accent 0.033 OKLab from a large red is kept or flagged", kept or bool(flagged),
             {"kept": kept, "flagged": flagged})]


def _motion_cases(tool, tmp: Path):
    """Known hard cases: lossy resampled video with a known cycle and travel, a sprite
    walking in place over a scrolling background, and more than 120 unique frames."""
    checks = []
    up = lambda a, s: np.kron(a, np.ones((s, s, 1), np.uint8))
    bob = [0, 1, 2, 1, 0, 1, 2, 1]
    # 1. 8 drawings of 80 ms, 3 px travel per drawing (24 px per cycle), bob 2 px, 64 drawings, encoded
    #    as H.264 at 15 fps: the cycle is 9.6 video frames and the video never repeats exactly
    if shutil.which("ffmpeg"):
        frames = [Image.fromarray(up(_sprite_frame(96, 32, 3 * k, 12 - bob[k % 8], k % 8), 4)) for k in range(64)]
        frames[0].save(tmp / "walk.gif", save_all=True, append_images=frames[1:], duration=80, loop=0)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(tmp / "walk.gif"), "-r", "15",
                        "-c:v", "libx264", "-crf", "28", "-pix_fmt", "yuv420p", str(tmp / "walk.mp4")],
                       check=True, stdin=subprocess.DEVNULL)
        out = tmp / "walk"
        _tool(tool, ["measure", tmp / "walk.mp4", "--out", out, "--palettes-dir", ""])
        code, log = _tool(tool, ["track", out, "--box", "0,0,96,32", "--name", "walker"])
        got = None
        if code == 0 and (out / "track.json").exists():
            t = json.loads((out / "track.json").read_text())["walker"]
            got = (t["pose_period_ms"], (t["travel_px_per_cycle"] or {}).get("x"), t["bob_px"]["top"])
        ok = bool(got and got[0] and abs(got[0] - 640) <= 67 and got[1] is not None and abs(got[1] - 24) <= 3
                  and got[2] is not None and abs(got[2] - 2) <= 1)
        checks.append(("track: lossy 15 fps video of an 80 ms walk (period 640 ms, travel 24 px, bob 2 px)",
                       ok, got))
        m = json.loads((out / "metrics.json").read_text()) if (out / "metrics.json").exists() else {}
        cyc = (m.get("animation") or {}).get("repeating_cycle")
        ok = bool(cyc and abs(cyc.get("period_ms", 0) - 2560) <= 67)
        checks.append(("cycle: whole canvas of that video repeats every 2560 ms (32 drawings)", ok,
                       cyc and cyc.get("period_ms")))
    else:
        checks.append(("track on lossy video skipped: ffmpeg not installed", True, None))
    # 2. walking in place over a background scrolling 2 px per frame: travel must read zero
    frames = [Image.fromarray(up(_sprite_frame(48, 32, 20, 12 - bob[k % 8], k % 8, stripes=(60, 70, 90),
                                                 scroll=2 * k), 3))
              for k in range(32)]
    frames[0].save(tmp / "inplace.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    out = tmp / "inplace"
    _tool(tool, ["measure", tmp / "inplace.gif", "--out", out, "--palettes-dir", ""])
    code, log = _tool(tool, ["track", out, "--box", "0,0,48,32", "--name", "inplace"])
    got = None
    if code == 0 and (out / "track.json").exists():
        t = json.loads((out / "track.json").read_text())["inplace"]
        got = ((t["travel_px_per_cycle"] or {}).get("x"), t["bob_px"]["top"], t["pose_period_ms"])
    ok = bool(got and got[0] is not None and abs(got[0]) <= 0.5 and got[1] == 2 and got[2] == 800)
    checks.append(("track: sprite walking in place on a scrolling background (travel 0, bob 2, 800 ms)", ok, got))
    # 3. 130 unique frames: all must be written, and zoom --frame 125 must work
    frames = []
    base = np.random.default_rng(3).integers(0, 4, size=(20, 20))
    pal4 = np.array([[20, 20, 30], [90, 60, 140], [60, 140, 90], [230, 200, 90]], np.uint8)
    for k in range(130):
        a = pal4[base].copy()
        a[k // 20 * 3 % 20, k % 20] = (250, 250, 250)
        frames.append(Image.fromarray(up(a, 2)))
    frames[0].save(tmp / "many.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
    out = tmp / "many"
    _tool(tool, ["measure", tmp / "many.gif", "--out", out, "--palettes-dir", "", "--scale", "2"])
    code, _ = _tool(tool, ["zoom", out, "--box", "0,0,10,10", "--frame", "125"])
    n = len(list((out / "derived" / "frames").glob("*.png"))) if (out / "derived" / "frames").exists() else 0
    checks.append(("frames: 130 unique frames all written, zoom --frame 125 works", n == 130 and code == 0,
                   (n, code)))
    return checks


def selftest(args):
    """Synthetic round trips: known sprite -> upscaled PNG / JPEG / GIF / video -> measure -> compare.
    --tool PATH runs the motion and palette cases against another copy of this script."""
    tool = Path(args.tool).resolve() if getattr(args, "tool", None) else Path(__file__).resolve()
    rng = np.random.default_rng(7)
    pal = np.array([[20, 16, 40], [200, 60, 50], [250, 220, 120], [60, 140, 90], [240, 240, 230]], np.uint8)
    native = rng.integers(0, len(pal), size=(24, 32))
    native[:, :3] = 4                      # flat background band on the left
    rgb = pal[native]
    checks = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        big = np.kron(rgb, np.ones((5, 5, 1), np.uint8))
        canvas = np.full((big.shape[0] + 14, big.shape[1] + 14, 3), 240, np.uint8)
        canvas[7:7 + big.shape[0], 7:7 + big.shape[1]] = big
        Image.fromarray(canvas).save(tmp / "a.png")
        Image.fromarray(canvas).save(tmp / "a.jpg", quality=85)
        frames = [Image.fromarray(np.kron(pal[np.roll(native, k, axis=1)], np.ones((4, 4, 1), np.uint8)))
                  for k in range(3)]
        frames[0].save(tmp / "a.gif", save_all=True, append_images=frames[1:] + frames, duration=100, loop=0)
        # a.jpg is adversarial (random 1-px pattern): the default merge keeps some JPEG noise, which
        # must raise the threshold-sensitivity note; --merge 0.04 must recover the exact 5 colors
        for label, name, want_scale, want_w, want_colors, crop, extra in (
                ("png", "a.png", 5.0, 32, 5, "7,7,160,120", []),
                ("jpg default", "a.jpg", 5.0, 32, None, "7,7,160,120", []),
                ("jpg merge 0.04", "a.jpg", 5.0, 32, 5, "7,7,160,120", ["--merge", "0.04"]),
                ("gif", "a.gif", 4.0, 32, 5, None, [])):
            out = tmp / ("out-" + label.replace(" ", "-"))
            argv = ["measure", str(tmp / name), "--out", str(out), "--palettes-dir", ""] + extra
            if crop:
                argv += ["--crop", crop]
            with open(tmp / "log.txt", "w") as log:
                old = sys.stdout
                sys.stdout = log
                try:
                    main(argv)
                finally:
                    sys.stdout = old
            m = json.loads((out / "metrics.json").read_text())
            got = (m["grid"]["scale_x"], m["native"]["width"], m["palette"]["size_without_rare"])
            ok = abs(got[0] - want_scale) < 0.05 and got[1] == want_w and \
                (got[2] == want_colors if want_colors else
                 any("depends on the merge threshold" in n for n in m["notes"]))
            if name == "a.gif":
                cyc = m["animation"]["repeating_cycle"]
                ok = ok and cyc is not None and cyc["length_frames"] == 3
            checks.append((label, ok, got))
        checks = [(f"{n}: scale, native width, colors", ok, got) for n, ok, got in checks]
        checks += _motion_cases(tool, tmp)
        checks += _palette_case(tool, tmp)
    for name, ok, got in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name} = {got}")
    if not all(ok for _, ok, _ in checks):
        raise SystemExit(1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure", help="measure an image, animation or video")
    m.add_argument("input")
    m.add_argument("--out", required=True, help="analysis folder; metrics.json and derived/ go here")
    m.add_argument("--crop", help="x,y,w,h in SOURCE pixels, applied before grid detection")
    m.add_argument("--scale", help="force the grid: S or Sx,Sy source px per native px")
    m.add_argument("--offset", help="force the grid offset: ox,oy in source px")
    m.add_argument("--merge", type=float, help="OKLab merge distance for the palette (0 = exact)")
    m.add_argument("--key-frame", default="first",
                   help="frame for still metrics: first, last, N (frame N = derived/frames/NNN.png, as in "
                        "the contact sheet) or s:N (file frame N)")
    m.add_argument("--max-frames", type=int, default=600)
    m.add_argument("--palettes-dir", default=str(DEFAULT_PALETTES_DIR),
                   help="folder of palette JSON files ({'colors': ['#rrggbb', ...]}) to match against")
    z = sub.add_parser("zoom", help="enlarged native crop with pixel grid and rulers")
    z.add_argument("dir")
    z.add_argument("--box", required=True, help="x,y,w,h in native px")
    z.add_argument("--frame", help="unique frame number (derived/frames/NNN.png)")
    z.add_argument("--factor", type=int)
    z.add_argument("--name", help="file name under crops/ (no extension)")
    s = sub.add_parser("stats", help="colors and tight bbox inside a native box")
    s.add_argument("dir")
    s.add_argument("--box", required=True, help="x,y,w,h in native px")
    s.add_argument("--frame")
    s.add_argument("--exclude", help="comma-separated hex colors to treat as background")
    s.add_argument("--include", help="comma-separated hex colors: count and box only these")
    s.add_argument("--seed", help="x,y in native px: keep only the 8-connected piece of counted pixels "
                                  "that touches this point (one element among neighbours of the same colors)")
    t = sub.add_parser("track", help="per-frame box, centroid, period, travel and bob of one moving region")
    t.add_argument("dir")
    t.add_argument("--box", required=True, help="x,y,w,h in native px around one moving element or demo")
    t.add_argument("--exclude", help="comma-separated background hexes (default: the box border's most "
                                     "common color)")
    t.add_argument("--exclude-delta", type=float, help="OKLab distance within which a color counts as an "
                                                       "excluded one (default 0.04 lossy, 0 lossless)")
    t.add_argument("--min-component", type=int, help="drop subject specks smaller than this (default 3 "
                                                     "lossy, 1 lossless)")
    t.add_argument("--keep-static", action="store_true",
                   help="keep subject parts that never change (by default left out as decoration)")
    t.add_argument("--name", help="name of this track in track.json and track/ (default from the box)")
    st = sub.add_parser("selftest", help="synthetic round-trip checks of the measurements")
    st.add_argument("--tool", help=argparse.SUPPRESS)
    sub.add_parser("schema", help="print the sheet.md front-matter template, vocabulary and headings")
    c = sub.add_parser("check", help="validate DIR/sheet.md against the contract and the measurements")
    c.add_argument("dir")
    i = sub.add_parser("index", help="build ROOT/INDEX.md and ROOT/index.jsonl from ROOT/*/*/sheet.md")
    i.add_argument("root")
    pl = sub.add_parser("plan", help="output folder and state (new, partial, complete...) of each input")
    pl.add_argument("inputs", nargs="+", help="files or folders (folders are searched recursively)")
    pl.add_argument("--root", help=f"analysis root (default: ./{DEFAULT_ROOT_NAME} under the current directory)")
    args = ap.parse_args(argv)
    {"measure": measure, "zoom": zoom, "stats": stats, "track": track, "selftest": selftest, "schema": schema_cmd,
     "check": check, "index": index, "plan": plan}[args.cmd](args)


if __name__ == "__main__":
    main()
