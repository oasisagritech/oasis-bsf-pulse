"""Pass/fail check of a logged session against the limits in LIMITS.md.

    python3 check_run.py session.jsonl
    python3 check_run.py session.jsonl --pairs field-log.csv

The session check counts missed readings (gaps in the device's reading numbers) and device
restarts (a new boot ID). With --pairs, every field-log row whose frame_timestamp matches a
logged `timestamp` is compared with the reference: the thermal pixel at surface_patch_x_px,
surface_patch_y_px against ir_reference_c, and the logged gross mass against gross_scale_kg.
Exit code 0 = every limit met, 1 = at least one failed.
"""
import argparse
import csv
import json
import sys

MAX_MISSED_SHARE = 0.01     # missed readings / readings expected from the reading numbers
MAX_RESTARTS = 0            # device restarts within one session
TEMP_MAE_C = 2.0            # mean absolute surface temperature error against the IR reference
TEMP_MAX_C = 4.0            # largest absolute surface temperature error
MASS_ABS_KG = 0.1           # every mass pair within this, or MASS_REL of the reference, whichever is larger
MASS_REL = 0.005
MIN_TEMP_PAIRS = 10
MIN_MASS_PAIRS = 5


def load(path):
    with open(path, encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def session_checks(rows):
    missed = restarts = 0
    for a, b in zip(rows, rows[1:]):
        if b.get("boot_id") != a.get("boot_id"):
            restarts += 1
        elif isinstance(a.get("seq"), int) and isinstance(b.get("seq"), int) and b["seq"] > a["seq"] + 1:
            missed += b["seq"] - a["seq"] - 1
    expected = len(rows) + missed
    share = missed / expected if expected else 1.0
    return [
        ("PASS" if rows else "FAIL", "logged readings", str(len(rows)), "> 0"),
        ("PASS" if share <= MAX_MISSED_SHARE else "FAIL", "missed readings", f"{missed} ({share:.1%})",
         f"<= {MAX_MISSED_SHARE:.0%}"),
        ("PASS" if restarts <= MAX_RESTARTS else "FAIL", "device restarts", str(restarts), f"<= {MAX_RESTARTS}"),
    ]


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def pair_checks(rows, pairs):
    by_time = {r.get("timestamp"): r for r in rows}
    temps, masses = [], []
    for p in pairs:
        row = by_time.get(p.get("frame_timestamp"))
        if row is None:
            continue
        x, y, ref = number(p.get("surface_patch_x_px")), number(p.get("surface_patch_y_px")), number(p.get("ir_reference_c"))
        if None not in (x, y, ref) and 0 <= x < 32 and 0 <= y < 24:
            temps.append(row["surface_c"][int(y) * 32 + int(x)] - ref)
        weighed = number(p.get("gross_scale_kg"))
        if weighed is not None:
            masses.append((row["mass_kg"] - weighed, weighed))
    results = []
    if len(temps) >= MIN_TEMP_PAIRS:
        mae = sum(map(abs, temps)) / len(temps)
        worst = max(map(abs, temps))
        results.append(("PASS" if mae <= TEMP_MAE_C else "FAIL", "surface temperature mean abs. error",
                        f"{mae:.2f} °C over {len(temps)} pairs", f"<= {TEMP_MAE_C} °C"))
        results.append(("PASS" if worst <= TEMP_MAX_C else "FAIL", "surface temperature largest error",
                        f"{worst:.2f} °C", f"<= {TEMP_MAX_C} °C"))
    else:
        results.append(("FAIL", "temperature pairs", str(len(temps)), f">= {MIN_TEMP_PAIRS}"))
    if len(masses) >= MIN_MASS_PAIRS:
        bad = sum(abs(err) > max(MASS_ABS_KG, MASS_REL * abs(ref)) for err, ref in masses)
        worst = max(abs(err) for err, _ in masses)
        results.append(("PASS" if bad == 0 else "FAIL", "gross mass pairs outside limit",
                        f"{bad} of {len(masses)} (largest {worst:.3f} kg)",
                        f"0; each within {MASS_ABS_KG} kg or {MASS_REL:.1%}"))
    else:
        results.append(("FAIL", "mass pairs", str(len(masses)), f">= {MIN_MASS_PAIRS}"))
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("session")
    parser.add_argument("--pairs", help="field-log.csv with reference readings")
    args = parser.parse_args(argv)
    rows = load(args.session)
    results = session_checks(rows)
    if args.pairs:
        with open(args.pairs, newline="", encoding="utf-8-sig") as stream:
            results += pair_checks(rows, list(csv.DictReader(stream)))
    for status, name, value, limit in results:
        print(f"{status}  {name}: {value}  (limit {limit})")
    failed = sum(r[0] == "FAIL" for r in results)
    print("RESULT: " + ("FAIL" if failed else "PASS"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
