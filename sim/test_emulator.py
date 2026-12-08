"""Run the unchanged firmware/code.py and logger.py against a modelled bin (sim/emulate.py).

    python -m pytest -q sim
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import emulate  # noqa: E402
import frame_mc  # noqa: E402


def log(tmp_path, b, data):
    out = tmp_path / "session01.jsonl"
    printed = emulate.run_logger(data, out, b.zero_counts, b.counts_per_kg)
    return [json.loads(line) for line in out.read_text(encoding="utf8").splitlines()], printed


def test_firmware_stream_is_archived_with_the_right_mass(tmp_path):
    b = emulate.Bin()
    data, console = emulate.run_firmware(b, 60)
    rows, _ = log(tmp_path, b, data)
    assert console == [] and len(rows) >= 25
    assert all(len(r["surface_c"]) == 768 for r in rows)
    assert all(r["mass_kg"] == pytest.approx(8.0, abs=0.01) for r in rows)
    assert all(r["peak_c"] >= r["mean_c"] for r in rows)
    assert len({r["boot_id"] for r in rows}) == 1
    assert [r["seq"] for r in rows] == list(range(rows[0]["seq"], rows[0]["seq"] + len(rows)))


def test_one_record_about_every_two_seconds_and_about_9_mb_an_hour():
    data, _ = emulate.run_firmware(emulate.Bin(), 600)
    n = data.count(b"\n")
    assert 250 <= n <= 320                       # 2 Hz refresh: 1 s per frame, plus the 1 s sleep
    assert 7e6 < len(data) / 600 * 3600 < 12e6


def test_camera_error_skips_a_sample_without_stopping(tmp_path):
    b = emulate.Bin()
    b.camera_fails_at = {3, 4}
    data, console = emulate.run_firmware(b, 30)
    assert console == ["Sample skipped Too many retries"] * 2
    rows, _ = log(tmp_path, b, data)
    assert len(rows) >= 11


def test_nothing_is_queued_while_the_host_is_not_reading():
    b = emulate.Bin()
    b.host_connected = lambda t: t >= 20
    data, _ = emulate.run_firmware(b, 40)
    assert 7 <= data.count(b"\n") <= 11          # only the last 20 s


def test_logger_skips_a_partial_first_line_and_a_garbled_line(tmp_path):
    b = emulate.Bin()
    data, _ = emulate.run_firmware(b, 10)
    first, rest = data.split(b"\n", 1)
    damaged = first[len(first) // 2:] + b"\n" + b"\xff\xfe{not json\n" + rest
    rows, printed = log(tmp_path, b, damaged)
    assert len(rows) == data.count(b"\n") - 1
    assert sum(p.startswith("Skipped incomplete sample") for p in printed) == 2


def test_logger_refuses_a_frame_with_a_missing_pixel(tmp_path):
    b = emulate.Bin()
    data, _ = emulate.run_firmware(b, 6)
    rec = json.loads(data.splitlines()[0])
    rec["surface_c"] = rec["surface_c"][:-1]
    rows, printed = log(tmp_path, b, (json.dumps(rec) + "\n").encode() + data)
    assert any("768" in p for p in printed)
    assert len(rows) == data.count(b"\n")


def test_rim_in_the_frame_pulls_the_mean_down():
    _, clean = frame_mc.summaries(0.25, 0.0, 20, 2)
    _, rim = frame_mc.summaries(0.25, 0.25, 20, 2)
    assert clean == pytest.approx(0, abs=0.1) and rim < -1.5
