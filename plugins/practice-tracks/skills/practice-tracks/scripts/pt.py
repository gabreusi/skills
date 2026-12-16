#!/usr/bin/env python3
"""pt.py: the one entry point of the practice-tracks skill.

Run it in the skill's environment (see SKILL.md):

    pt.py doctor [--fast] [--json]
    pt.py setup-models [--preset six|vocals|all] [--list]
    pt.py test-song <folder> [--bars 8] [--bpm 100]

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

    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
