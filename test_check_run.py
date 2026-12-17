import csv
import json
import os
import tempfile
import unittest

import check_run

FIELDS = ["frame_timestamp", "surface_patch_x_px", "surface_patch_y_px", "ir_reference_c", "gross_scale_kg"]


def session(n=20, skip=(), boot=lambda i: "aa"):
    rows = []
    for i in range(n):
        if i in skip:
            continue
        frame = [25.0] * 768
        frame[5 * 32 + 10] = 31.0
        rows.append({"boot_id": boot(i), "seq": i, "timestamp": f"2026-05-01T10:{i:02d}:00+00:00",
                     "surface_c": frame, "mass_kg": 20.0 + i * 0.01})
    return rows


class LimitTests(unittest.TestCase):
    def run_check(self, rows, pairs=None):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "s.jsonl")
            with open(log, "w", encoding="utf-8") as f:
                f.writelines(json.dumps(r) + "\n" for r in rows)
            argv = [log]
            if pairs is not None:
                path = os.path.join(d, "pairs.csv")
                with open(path, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=FIELDS)
                    w.writeheader()
                    w.writerows(pairs)
                argv += ["--pairs", path]
            return check_run.main(argv)

    def test_complete_session_passes(self):
        self.assertEqual(self.run_check(session()), 0)

    def test_missed_readings_and_restarts_fail(self):
        self.assertEqual(self.run_check(session(skip=range(3, 8))), 1)
        self.assertEqual(self.run_check(session(boot=lambda i: "aa" if i < 10 else "bb")), 1)

    def test_reference_pairs(self):
        rows = session()
        good = [{"frame_timestamp": r["timestamp"], "surface_patch_x_px": 10, "surface_patch_y_px": 5,
                 "ir_reference_c": 30.0, "gross_scale_kg": round(r["mass_kg"] - 0.05, 3)} for r in rows[:12]]
        self.assertEqual(self.run_check(rows, good), 0)
        off = [dict(p, ir_reference_c=25.0) for p in good]   # 6 °C apart
        self.assertEqual(self.run_check(rows, off), 1)
        self.assertEqual(self.run_check(rows, good[:3]), 1)   # too few pairs


if __name__ == "__main__":
    unittest.main()
