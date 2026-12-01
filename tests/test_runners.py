import os

import analyze
import pytest
import run_baseline
import run_extension
from prt import integrity


def _sealed_pkg(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("x")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_extension_refuses_without_seal(tmp_path):
    msg = run_extension.preflight(str(tmp_path), str(tmp_path / "out"), str(tmp_path / "results" / "freeze.json"))
    assert msg.startswith("no seal")


def test_extension_refuses_changed_seal(tmp_path):
    pkg = _sealed_pkg(tmp_path)
    (pkg / "PROTOCOL.md").write_text("changed")
    msg = run_extension.preflight(str(pkg), str(pkg / "out"), str(pkg / "results" / "freeze.json"))
    assert msg.startswith("seal check failed")


def test_extension_refuses_overwrite(tmp_path):
    pkg = _sealed_pkg(tmp_path)
    (pkg / "out").mkdir()
    msg = run_extension.preflight(str(pkg), str(pkg / "out"), str(pkg / "results" / "freeze.json"))
    assert msg.startswith("refusing to overwrite")


def test_extension_passes_preflight_when_sealed_and_new(tmp_path):
    pkg = _sealed_pkg(tmp_path)
    assert run_extension.preflight(str(pkg), str(pkg / "out"), str(pkg / "results" / "freeze.json")) is None


def test_seal_cannot_be_replaced(tmp_path):
    pkg = _sealed_pkg(tmp_path)
    with pytest.raises(FileExistsError):
        integrity.seal(str(pkg), ["PROTOCOL.md"])


def test_baseline_refuses_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_baseline, "OUT", str(tmp_path))
    with pytest.raises(SystemExit):
        run_baseline.main()


def test_analyze_classes():
    assert analyze.classify(-0.1, 0.2) == "equivalent to zero"
    assert analyze.classify(-0.9, -0.3) == "below -margin"
    assert analyze.classify(-0.3, 0.1) == "inconclusive"
    assert analyze.classify(0.3, 0.6) == "above +margin"


def test_deltas_use_round_trip_reference():
    rows = [{"idx": 0, "attack": "none", "rate": 0.0, "z": 5.0}, {"idx": 0, "attack": "retok", "rate": 0.0, "z": 4.0},
            {"idx": 0, "attack": "swap", "rate": 0.5, "z": 3.5}]
    assert list(analyze.deltas(rows, "swap", 0.5, "z")) == [-0.5]
    assert list(analyze.deltas(rows, "retok", 0.0, "z", ref="none")) == [-1.0]
