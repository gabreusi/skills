import json

import pytest

import doctor
import pt


def test_fast_doctor_has_no_fail():
    r = doctor.run(fast=True)
    fails = [x for x in r.rows if x["level"] == "FAIL"]
    assert not fails, fails
    assert doctor.summary(r).startswith("READY")


def test_doctor_reports_missing_models_as_warn():
    r = doctor.run(fast=True)
    models = [x for x in r.rows if x["name"].startswith("model ")]
    assert models and all(x["level"] == "warn" for x in models)  # isolated, empty home


@pytest.mark.slow
def test_pipeline_check_finds_the_chords():
    r = doctor.run(fast=False)
    rows = {x["name"]: x for x in r.rows}
    assert rows["chord detection"]["level"] == "ok", rows["chord detection"]
    assert rows["note transcription"]["level"] == "ok"


def test_cli_doctor_json(capsys):
    code = pt.main(["doctor", "--fast", "--json"])
    out = json.loads(capsys.readouterr().out)
    assert code == 0 and out["ready"] is True
    assert {c["name"] for c in out["checks"]} >= {"python", "madmom", "basic-pitch", "ffmpeg"}


def test_cli_lists_models(capsys):
    pt.main(["setup-models", "--list"])
    out = json.loads(capsys.readouterr().out)
    assert {m["preset"] for m in out} == {"six", "vocals"}
    assert not any(m["present"] for m in out)
