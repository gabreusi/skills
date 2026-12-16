"""doctor.py: can this machine make practice tracks? Run by /practice-tracks:setup and `pt.py doctor`.

Prints one line per check, `ok`, `warn` or `FAIL`, then a summary line, and exits 1 when a FAIL is
there. Unless `--fast`, it also makes a two-bar test song in a temporary folder and runs chord
detection and note transcription on it, so a broken install shows here and not in the middle of a
request. Nothing is written outside the temporary folder.
"""
from __future__ import annotations

import importlib
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from common import MODELS, home, models_dir, quiet_libraries

LIBRARIES = [
    ("torch", "torch"), ("audio_separator", "audio-separator"), ("madmom", "madmom"),
    ("basic_pitch", "basic-pitch"), ("onnxruntime", "onnxruntime"), ("librosa", "librosa"),
    ("soundfile", "soundfile"), ("music21", "music21"), ("guitarpro", "pyguitarpro"), ("numpy", "numpy"),
]


class Report:
    def __init__(self):
        self.rows: list[dict] = []

    def add(self, level: str, name: str, detail: str):
        self.rows.append({"level": level, "name": name, "detail": detail})

    @property
    def failed(self) -> bool:
        return any(r["level"] == "FAIL" for r in self.rows)


def _version(module, pkg: str) -> str:
    from importlib.metadata import PackageNotFoundError, version
    for dist in (pkg, module.__name__):
        try:
            return version(dist)
        except PackageNotFoundError:
            continue
    return getattr(module, "__version__", "installed")


def check_python(r: Report):
    v = sys.version_info
    ok = (3, 11) <= v[:2] <= (3, 13)
    r.add("ok" if ok else "FAIL", "python", f"{v.major}.{v.minor}.{v.micro} on {platform.system()} {platform.machine()}"
          + ("" if ok else " (3.11 to 3.13 is needed)"))


def check_libraries(r: Report):
    for mod, pkg in LIBRARIES:
        try:
            m = importlib.import_module(mod)
            r.add("ok", pkg, _version(m, pkg))
        except Exception as e:  # an import can fail with more than ImportError (broken binary, numpy ABI)
            r.add("FAIL", pkg, f"does not import: {type(e).__name__}: {str(e).splitlines()[0][:160]}")


def check_ffmpeg(r: Report):
    exe = shutil.which("ffmpeg")
    if not exe:
        r.add("FAIL", "ffmpeg", "not found: install it (https://ffmpeg.org/download.html); it reads and writes the audio")
        return
    first = subprocess.run([exe, "-hide_banner", "-version"], capture_output=True, text=True).stdout.splitlines()
    r.add("ok", "ffmpeg", (first[0] if first else exe)[:100])
    filters = subprocess.run([exe, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if " rubberband " in filters:
        r.add("ok", "ffmpeg rubberband", "high-quality slow-down and transpose")
    else:
        r.add("warn", "ffmpeg rubberband", "missing: slow-down and transpose fall back to atempo/asetrate, which "
              "sound worse; an ffmpeg built with librubberband fixes it")


def check_hardware(r: Report):
    cpus = os.cpu_count() or 1
    ram = ""
    try:
        ram = f", {os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2**30:.0f} GB RAM"
    except (ValueError, AttributeError, OSError):
        pass
    try:
        import torch
        if torch.cuda.is_available():
            r.add("ok", "accelerator", f"CUDA: {torch.cuda.get_device_name(0)}; every separation preset is practical")
        elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            r.add("ok", "accelerator", "Apple MPS; every separation preset is practical")
        else:
            r.add("warn", "accelerator", f"CPU only ({cpus} cores{ram}): the default preset takes about 0.7x the song's "
                  "length; the 'vocals' preset (BS-RoFormer) is too slow without a GPU")
    except Exception:
        r.add("warn", "accelerator", f"unknown (torch did not load); {cpus} cores{ram}")


def check_storage(r: Report):
    h = home()
    probe = h
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    free = shutil.disk_usage(probe).free / 2**30
    writable = os.access(probe, os.W_OK)
    level = "FAIL" if not writable else ("warn" if free < 2 else "ok")
    r.add(level, "data folder", f"{h} ({free:.0f} GB free{'' if writable else ', NOT writable'})")
    for preset, m in MODELS.items():
        present = (models_dir() / m["file"]).exists()
        if present:
            r.add("ok", f"model '{preset}'", m["file"])
        else:
            r.add("warn", f"model '{preset}'", f"not downloaded ({m['size_mb']} MB, fetched on first use or with "
                  f"`pt.py setup-models --preset {preset}`)")


def check_pipeline(r: Report):
    """Two-bar test song: madmom must find Am then F, and Basic Pitch must find notes."""
    quiet_libraries()
    from testsong import make_song
    with tempfile.TemporaryDirectory() as tmp:
        t0 = time.time()
        try:
            truth = make_song(Path(tmp), bars=2, bpm=100)
            wav = str(Path(tmp) / "mix.wav")
        except Exception as e:
            r.add("FAIL", "test song", f"{type(e).__name__}: {e}")
            return
        try:
            from madmom.features.chords import CNNChordFeatureProcessor, CRFChordRecognitionProcessor
            found = [str(c[2]) for c in CRFChordRecognitionProcessor()(CNNChordFeatureProcessor()(wav)) if str(c[2]) != "N"]
            want = [c["label"] for c in truth["chords"]]
            r.add("ok" if found == want else "warn", "chord detection",
                  f"found {found}, expected {want}" if found != want else f"{' '.join(found)} as expected")
        except Exception as e:
            r.add("FAIL", "chord detection", f"{type(e).__name__}: {str(e)[:160]}")
        try:
            import contextlib
            import io
            from basic_pitch import FilenameSuffix, build_icassp_2022_model_path
            from basic_pitch.inference import predict
            with contextlib.redirect_stdout(io.StringIO()):
                _, _, notes = predict(wav, build_icassp_2022_model_path(FilenameSuffix.onnx))
            r.add("ok" if notes else "warn", "note transcription", f"{len(notes)} notes (ONNX)")
        except Exception as e:
            r.add("FAIL", "note transcription", f"{type(e).__name__}: {str(e)[:160]}")
        r.add("ok", "pipeline time", f"{time.time() - t0:.1f}s for a {truth['duration']:.1f}s test song")


def run(fast: bool = False) -> Report:
    quiet_libraries()
    r = Report()
    check_python(r)
    check_libraries(r)
    check_ffmpeg(r)
    check_hardware(r)
    check_storage(r)
    if not fast and not r.failed:
        check_pipeline(r)
    return r


def summary(r: Report) -> str:
    fails = sum(x["level"] == "FAIL" for x in r.rows)
    warns = sum(x["level"] == "warn" for x in r.rows)
    if fails:
        return f"NOT READY: {fails} FAIL, {warns} warn"
    return f"READY: {warns} warn" if warns else "READY"
