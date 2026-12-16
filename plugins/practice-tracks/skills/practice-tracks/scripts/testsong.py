"""testsong.py: a synthetic song whose answers are known, for tests and for `pt.py doctor`.

Plucked-string guitar chords (Karplus-Strong), a bass on the root, a sine "voice" with vibrato and a
kick/snare pattern. One chord per bar, strummed on every beat. Nothing here is copyrighted, so the
tests never need a real recording.

    python testsong.py <folder> [--bars 8] [--bpm 100]

writes mix.wav, gt_guitar.wav, gt_bass.wav, gt_vocals.wav, gt_drums.wav and truth.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import lfilter

SR = 44100

# Open-position voicings, low to high, as MIDI numbers.
VOICINGS = {
    "Am": [45, 52, 57, 60, 64],
    "F": [41, 48, 53, 57, 60, 65],
    "C": [48, 52, 55, 60, 64],
    "G": [43, 47, 50, 55, 59, 67],
}
# madmom writes chords as root:quality.
LABELS = {"Am": "A:min", "F": "F:maj", "C": "C:maj", "G": "G:maj"}
MELODY = {"Am": [69, 72, 71, 69], "F": [69, 65, 67, 69], "C": [67, 64, 67, 72], "G": [71, 67, 74, 71]}
PROGRESSION = ["Am", "F", "C", "G"]


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(freq: float, dur: float, rng: np.random.Generator, decay: float = 0.996) -> np.ndarray:
    """Karplus-Strong string as one IIR filter: y[n] = x[n] + decay/2 * (y[n-p] + y[n-p-1])."""
    n, p = int(SR * dur), max(2, int(round(SR / freq)))
    x = np.zeros(n)
    x[:p] = rng.uniform(-1, 1, min(p, n))
    a = np.zeros(p + 2)
    a[0], a[p], a[p + 1] = 1.0, -decay / 2, -decay / 2
    return lfilter([1.0], a, x)


def make_song(folder: Path, bars: int = 8, bpm: float = 100.0, seed: int = 0) -> dict:
    """Write the song's files to `folder` and return its truth (also saved as truth.json)."""
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    bar = 4 * beat
    chords = [PROGRESSION[i % len(PROGRESSION)] for i in range(bars)]
    n = int(SR * (bars * bar + 1.0))
    gtr, bass, voc, drm = (np.zeros(n) for _ in range(4))

    for ci, name in enumerate(chords):
        t0 = ci * bar
        for b in range(4):
            start = t0 + b * beat
            for k, m in enumerate(VOICINGS[name]):  # strum, 12 ms between strings
                s = int(SR * (start + k * 0.012))
                x = 0.25 * pluck(midi_hz(m), beat * 0.95, rng)
                gtr[s:s + len(x)] += x[: n - s]
            root = VOICINGS[name][0]
            root = root - 12 if root > 44 else root
            s = int(SR * start)
            x = 0.6 * pluck(midi_hz(root), beat * 0.9, rng, decay=0.998)
            bass[s:s + len(x)] += x[: n - s]
            length = int(SR * beat * 0.9)
            t = np.arange(length) / SR
            env = np.minimum(1, t * 20) * np.minimum(1, (beat * 0.9 - t) * 20)
            f = midi_hz(MELODY[name][b])
            v = 0.2 * env * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5.5 * t))
            v += 0.05 * env * np.sin(4 * np.pi * f * t)
            voc[s:s + length] += v
            length = int(SR * 0.15)
            t = np.arange(length) / SR
            if b % 2 == 0:
                d = 0.8 * np.sin(2 * np.pi * (60 + 80 * np.exp(-t * 40)) * t) * np.exp(-t * 25)
            else:
                d = 0.3 * rng.uniform(-1, 1, length) * np.exp(-t * 30)
            drm[s:s + length] += d

    mix = gtr + bass + voc + drm
    scale = 1 / (np.abs(mix).max() * 1.1)
    for name, x in (("mix", mix), ("gt_guitar", gtr), ("gt_bass", bass), ("gt_vocals", voc), ("gt_drums", drm)):
        sf.write(folder / f"{name}.wav", (x * scale).astype(np.float32), SR)

    truth = {
        "bpm": bpm,
        "key": "A minor",
        "relative_key": "C major",
        "time_signature": "4/4",
        "bar_seconds": bar,
        "duration": bars * bar,
        "chords": [{"start": round(i * bar, 3), "end": round((i + 1) * bar, 3), "name": c, "label": LABELS[c]}
                   for i, c in enumerate(chords)],
    }
    (folder / "truth.json").write_text(json.dumps(truth, indent=1))
    return truth


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--bars", type=int, default=8)
    ap.add_argument("--bpm", type=float, default=100.0)
    a = ap.parse_args()
    t = make_song(a.folder, a.bars, a.bpm)
    print(json.dumps({"folder": str(a.folder), "chords": [c["name"] for c in t["chords"]], "bpm": t["bpm"]}))
