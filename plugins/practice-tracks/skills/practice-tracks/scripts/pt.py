#!/usr/bin/env python3
"""pt.py: the one entry point of the practice-tracks skill.

Run it in the skill's environment (see SKILL.md):

    pt.py doctor [--fast] [--json]
    pt.py setup-models [--preset six|vocals|all] [--list]
    pt.py test-song <folder> [--bars 8] [--bpm 100]
    pt.py separate <audio|song> [--preset six|vocals] [--estimate] [--force]
    pt.py practice <audio|song> [--without STEM ...|--only STEM ...] [--gain STEM=DB ...]
                   [--speed 0.75] [--semitones -2] [--start 1:20] [--end 1:45] [--loop 4]
                   [--count-in 1 --bpm 100] [--format mp3|wav|flac] [--name NAME]

<audio|song> is the user's audio file or its song folder (./practice-tracks/<name>/).

Results are JSON on stdout, except `doctor` without --json, which prints ok / warn / FAIL lines.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import MODELS, emit  # noqa: E402


def cmd_doctor(a) -> int:
    import doctor
    r = doctor.run(fast=a.fast)
    if a.json:
        emit({"ready": not r.failed, "summary": doctor.summary(r), "checks": r.rows})
    else:
        for row in r.rows:
            print(f"{row['level']:<4} {row['name']}: {row['detail']}")
        print(doctor.summary(r))
    return 1 if r.failed else 0


def cmd_setup_models(a) -> int:
    import models
    if a.list:
        emit(models.status())
        return 0
    presets = list(MODELS) if a.preset == "all" else [a.preset]
    emit([models.download(p) for p in presets])
    return 0


def cmd_test_song(a) -> int:
    from testsong import make_song
    t = make_song(Path(a.folder), a.bars, a.bpm)
    emit({"folder": str(Path(a.folder).resolve()), "truth": t})
    return 0


def cmd_separate(a) -> int:
    import separate
    from song import SONG_FILE, Song
    if a.estimate:
        from practice import media_duration
        p = Path(a.song)
        if not p.exists():
            raise FileNotFoundError(f"no such file or folder: {p}")
        secs = Song.load(p).data["duration"] if (p / SONG_FILE).exists() else media_duration(p)
        emit({"duration": round(secs, 1), **separate.estimate(secs, a.preset)})
        return 0
    emit(separate.separate(Song.resolve(a.song), a.preset, force=a.force))
    return 0


def _gains(items) -> dict:
    out = {}
    for it in items or []:
        stem, _, db = it.partition("=")
        if not db:
            raise SystemExit(f"--gain takes STEM=DB, e.g. guitar=-12 (got {it!r})")
        out[stem] = float(db)
    return out


def cmd_practice(a) -> int:
    import practice
    from song import Song
    emit(practice.build(Song.resolve(a.song), without=a.without, only=a.only, gains=_gains(a.gain), speed=a.speed,
                        semitones=a.semitones, start=a.start, end=a.end, loop=a.loop, count_in=a.count_in,
                        bpm=a.bpm, beats_per_bar=a.beats_per_bar, fmt=a.format, name=a.name, preset=a.preset))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pt.py", description="practice-tracks: practice audio, chord charts and tabs")
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("doctor", help="check that this machine can run the skill")
    d.add_argument("--fast", action="store_true", help="skip the test-song pipeline check")
    d.add_argument("--json", action="store_true")
    d.set_defaults(func=cmd_doctor)

    m = sub.add_parser("setup-models", help="download separation models ahead of time")
    m.add_argument("--preset", choices=[*MODELS, "all"], default="six")
    m.add_argument("--list", action="store_true", help="show which models are present")
    m.set_defaults(func=cmd_setup_models)

    t = sub.add_parser("test-song", help="write the synthetic test song with its known answers")
    t.add_argument("folder")
    t.add_argument("--bars", type=int, default=8)
    t.add_argument("--bpm", type=float, default=100.0)
    t.set_defaults(func=cmd_test_song)

    s = sub.add_parser("separate", help="split a song into stems (cached per song and preset)")
    s.add_argument("song")
    s.add_argument("--preset", choices=list(MODELS), default="six")
    s.add_argument("--estimate", action="store_true", help="only say how long it would take")
    s.add_argument("--force", action="store_true", help="separate again even if stems exist")
    s.set_defaults(func=cmd_separate)

    p = sub.add_parser("practice", help="make a practice track")
    p.add_argument("song")
    p.add_argument("--without", nargs="+", default=[], metavar="STEM")
    p.add_argument("--only", nargs="+", default=[], metavar="STEM")
    p.add_argument("--gain", nargs="+", metavar="STEM=DB", help="e.g. guitar=-12 keeps the guitar, quieter")
    p.add_argument("--preset", choices=list(MODELS), help="which separation to use (default: the best one present)")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--semitones", type=float, default=0.0)
    p.add_argument("--start")
    p.add_argument("--end")
    p.add_argument("--loop", type=int, default=1)
    p.add_argument("--count-in", type=int, default=0, metavar="BARS")
    p.add_argument("--bpm", type=float)
    p.add_argument("--beats-per-bar", type=int)
    p.add_argument("--format", choices=["mp3", "wav", "flac"], default="mp3")
    p.add_argument("--name")
    p.set_defaults(func=cmd_practice)

    a = ap.parse_args(argv)
    try:
        return a.func(a)
    except (ValueError, LookupError, FileNotFoundError, RuntimeError) as e:
        emit({"error": str(e), "kind": type(e).__name__})
        return 2


if __name__ == "__main__":
    sys.exit(main())
