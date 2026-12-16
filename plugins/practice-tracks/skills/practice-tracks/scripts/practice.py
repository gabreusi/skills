"""practice.py: make one practice track from a song's stems (or its full mix) with ffmpeg.

Choose what plays (without some stems, only some, or some louder/quieter), then a section, how many
times it repeats, the speed, the key and a count-in. Speed and key use ffmpeg's rubberband filter
when it is there, and atempo/asetrate (worse sound) when it is not.
"""
from __future__ import annotations

import functools
import math
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from song import SR, Song


def parse_time(t: str | float | None) -> float | None:
    """'80', '80.5', '1:20', '1:20.5', '0:01:20' -> seconds."""
    if t is None or t == "":
        return None
    if isinstance(t, (int, float)):
        return float(t)
    parts = str(t).strip().split(":")
    if not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts) or len(parts) > 3:
        raise ValueError(f"not a time: {t!r} (use seconds or m:ss)")
    secs = 0.0
    for p in parts:
        secs = secs * 60 + float(p)
    return secs


def fmt_time(s: float) -> str:
    return f"{int(s // 60)}m{int(round(s % 60)):02d}"


@functools.lru_cache(maxsize=1)
def has_rubberband() -> bool:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return " rubberband " in out


def _atempo_chain(factor: float) -> list[str]:
    """atempo takes 0.5..2.0 per filter; chain it for anything else."""
    chain = []
    while factor < 0.5:
        chain.append("atempo=0.5")
        factor /= 0.5
    while factor > 2.0:
        chain.append("atempo=2.0")
        factor /= 2.0
    chain.append(f"atempo={factor:.6f}")
    return chain


def stretch_filters(speed: float, semitones: float, rubberband: bool | None = None) -> list[str]:
    ratio = 2 ** (semitones / 12)
    if speed == 1 and semitones == 0:
        return []
    if has_rubberband() if rubberband is None else rubberband:
        return [f"rubberband=tempo={speed:.6f}:pitch={ratio:.6f}"]
    out = []
    if semitones:
        out += [f"asetrate={SR * ratio:.3f}", f"aresample={SR}"]
    return out + _atempo_chain(speed / ratio)


def click_track(bpm: float, beats: int, beats_per_bar: int, path: Path) -> float:
    """Write a count-in: a short beep per beat, higher on each bar's first beat. Returns its length."""
    import soundfile as sf
    beat = 60.0 / bpm
    n = int(round(SR * beat * beats))
    out = np.zeros(n)
    t = np.arange(int(SR * 0.04)) / SR
    for b in range(beats):
        f = 1500.0 if b % beats_per_bar == 0 else 1000.0
        blip = 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 80)
        s = int(round(SR * b * beat))
        out[s:s + len(blip)] += blip[: n - s]
    sf.write(str(path), np.stack([out, out], axis=1).astype(np.float32), SR, subtype="PCM_16")
    return n / SR


def media_duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def _name(settings: dict) -> str:
    parts = []
    if settings["only"]:
        parts.append("only-" + "-".join(settings["only"]))
    elif settings["without"]:
        parts.append("no-" + "-".join(settings["without"]))
    for s, g in sorted(settings["gains"].items()):
        parts.append(f"{s}{g:+g}dB")
    if not parts:
        parts.append("full")
    if settings["speed"] != 1:
        parts.append(f"speed{round(settings['speed'] * 100)}")
    if settings["semitones"]:
        parts.append(f"{settings['semitones']:+g}st")
    if settings["start"] > 0 or settings["end"] < settings["duration"]:
        parts.append(f"{fmt_time(settings['start'])}-{fmt_time(settings['end'])}")
    if settings["loop"] > 1:
        parts.append(f"x{settings['loop']}")
    if settings["count_in"]:
        parts.append(f"countin{settings['count_in']}")
    return "_".join(parts)


def build(song: Song, without=(), only=(), gains: dict | None = None, speed: float = 1.0, semitones: float = 0.0,
          start=None, end=None, loop: int = 1, count_in: int = 0, bpm: float | None = None,
          beats_per_bar: int | None = None, fmt: str = "mp3", name: str | None = None, preset: str | None = None) -> dict:
    gains = dict(gains or {})
    without, only = list(without or []), list(only or [])
    if without and only:
        raise ValueError("use --without or --only, not both")
    if not 0.25 <= speed <= 4:
        raise ValueError("speed must be between 0.25 and 4")
    if abs(semitones) > 24:
        raise ValueError("transpose at most 24 semitones")
    if loop < 1 or count_in < 0:
        raise ValueError("loop must be 1 or more, count-in 0 or more")

    # What plays, and how loud
    inputs: list[tuple[Path, float]] = []
    used_preset = None
    if without or only or gains:
        used_preset, stems = song.stems(preset)
        unknown = sorted((set(without) | set(only) | set(gains)) - set(stems))
        if unknown:
            raise ValueError(f"unknown stem(s) {unknown}; this song has {sorted(stems)}")
        for s, p in stems.items():
            if (only and s not in only) or s in without:
                continue
            inputs.append((p, gains.get(s, 0.0)))
        if not inputs:
            raise ValueError("that leaves nothing to play")
    else:
        inputs.append((song.audio, 0.0))

    total = song.data["duration"]
    a, b = parse_time(start) or 0.0, parse_time(end)
    b = total if b is None else min(b, total)
    if not 0 <= a < b:
        raise ValueError(f"the section {a:.2f}-{b:.2f}s is empty or outside the song (0-{total:.2f}s)")

    analysis = song.data.get("analysis", {})
    if count_in:
        bpm = bpm or analysis.get("bpm")
        if not bpm:
            raise ValueError("a count-in needs the tempo: pass --bpm, or analyse the song first")
        beats_per_bar = beats_per_bar or analysis.get("beats_per_bar") or 4

    settings = {"preset": used_preset, "without": without, "only": only, "gains": gains, "speed": speed,
                "semitones": semitones, "start": round(a, 3), "end": round(b, 3), "duration": total, "loop": loop,
                "count_in": count_in, "bpm": bpm, "rubberband": has_rubberband(), "format": fmt}

    out_dir = song.path("practice")
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{name or _name(settings)}.{fmt}"

    # One ffmpeg graph: trim and set the level of each input, mix, loop, stretch, then prepend the click.
    chains = [f"[{i}:a]atrim=start={a:.6f}:end={b:.6f},asetpts=PTS-STARTPTS,volume={g:+.2f}dB[s{i}]"
              for i, (_, g) in enumerate(inputs)]
    head = "".join(f"[s{i}]" for i in range(len(inputs)))
    post = [f"amix=inputs={len(inputs)}:normalize=0:dropout_transition=0"] if len(inputs) > 1 else ["anull"]
    if loop > 1:
        post.append(f"aloop=loop={loop - 1}:size={int(round((b - a) * SR))}")
    post += stretch_filters(speed, semitones)
    if any(g > 0 for g in gains.values()):
        post.append("alimiter=limit=0.97:level=false")
    graph = chains + [head + ",".join(post) + "[main]"]

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for p, _ in inputs:
        cmd += ["-i", str(p)]
    with tempfile.TemporaryDirectory() as tmp:
        if count_in:
            click = Path(tmp) / "click.wav"
            click_track(bpm * speed, count_in * beats_per_bar, beats_per_bar, click)
            cmd += ["-i", str(click)]
            graph.append(f"[{len(inputs)}:a][main]concat=n=2:v=0:a=1[out]")
            label = "[out]"
        else:
            label = "[main]"
        codec = {"mp3": ["-c:a", "libmp3lame", "-b:a", "192k"], "wav": ["-c:a", "pcm_s16le"],
                 "flac": ["-c:a", "flac"]}[fmt]
        cmd += ["-filter_complex", ";".join(graph), "-map", label, "-ar", str(SR), "-ac", "2", *codec, str(out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"ffmpeg failed: {r.stderr.strip()[:400]}")

    entry = {"file": song.rel(out), "seconds": round(media_duration(out), 2), "settings": settings}
    song.data.setdefault("practice", [])
    song.data["practice"] = [e for e in song.data["practice"] if e["file"] != entry["file"]] + [entry]
    song.save()
    return {"song": str(song.folder), **entry, "path": str(out.resolve())}
