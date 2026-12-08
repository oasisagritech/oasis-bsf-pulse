"""Archive USB frames on either Linux host. The output file must be new.

Each line keeps the host's UTC time of receipt (`timestamp`) and, from firmware that sends
them, a random ID chosen at each power-up (`boot_id`), the device's reading number (`seq`)
and its own clock at the reading (`uptime_ms`), so gaps, restarts, repeats and USB delays
can be told apart. A corrupt or impossible reading is skipped with a
console message; it never stops the logger."""
import argparse
import json
import math
from datetime import datetime, timezone
from statistics import mean

MAX_KG = 200.0  # gross mass above this is a corrupt reading, not a bin
MIN_KG = -2.0   # the scale is zeroed with no bin on it, so only small noise may read below zero


def calibrate(record, zero, counts_per_kg, max_kg=MAX_KG, min_kg=MIN_KG):
    frame = record["surface_c"]
    if len(frame) != 768 or not all(math.isfinite(v) for v in frame):
        raise ValueError("Expected 768 finite temperatures")
    counts = record["counts"]
    if isinstance(counts, bool) or not math.isfinite(counts):
        raise ValueError("Invalid scale counts")
    mass_kg = (counts-zero)/counts_per_kg
    if not math.isfinite(mass_kg) or not min_kg <= mass_kg <= max_kg:
        raise ValueError(f"Mass {mass_kg} kg outside the believable range {min_kg} to {max_kg} kg")
    return dict(record, timestamp=datetime.now(timezone.utc).isoformat(),
                mass_kg=mass_kg, peak_c=max(frame),
                mean_c=mean(frame), zero_counts=zero, counts_per_kg=counts_per_kg)

def reading_note(previous, sample):
    """Console note on the reading order, or None. previous is (boot_id, seq) of the last kept
    reading. A new boot_id is a restart; a repeated or lower number within one boot is a
    repeat or out-of-order reading, not a restart. Old firmware without boot_id cannot tell."""
    seq, boot = sample.get("seq"), sample.get("boot_id")
    if previous is None or not isinstance(seq, int) or isinstance(seq, bool):
        return None
    last_boot, last_seq = previous
    if boot is not None and boot != last_boot:
        return f"Device restarted (new boot ID {boot}); reading numbers start again at {seq}"
    if seq <= last_seq:
        if boot is None:
            return f"Reading number went back to {seq}: a restart, a repeat or an out-of-order reading"
        return f"Repeated or out-of-order reading number {seq} (last was {last_seq})"
    if seq > last_seq + 1:
        return f"Missed {seq - last_seq - 1} readings before number {seq}"
    return None

def main():
    import serial
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("output")
    parser.add_argument("--zero", type=float, required=True)
    parser.add_argument("--counts-per-kg", type=float, required=True)
    parser.add_argument("--max-kg", type=float, default=MAX_KG, help="largest believable gross mass")
    parser.add_argument("--min-kg", type=float, default=MIN_KG, help="lowest believable gross mass (zero noise)")
    args = parser.parse_args()
    if not all(map(math.isfinite, [args.zero, args.counts_per_kg])) or not args.counts_per_kg:
        parser.error("Supply finite calibration values and a nonzero scale factor")
    if not math.isfinite(args.max_kg) or args.max_kg <= 0:
        parser.error("--max-kg must be a finite number above zero")
    if not math.isfinite(args.min_kg) or args.min_kg > 0:
        parser.error("--min-kg must be a finite number at or below zero")
    previous = None
    with serial.Serial(args.port, timeout=8) as device, open(args.output, "x", encoding="utf8") as log:
        while True:
            line = device.readline()
            if not line:
                print("No sample received", flush=True)
                continue
            try:
                sample = calibrate(json.loads(line), args.zero, args.counts_per_kg, args.max_kg, args.min_kg)
                text = json.dumps(sample, allow_nan=False)
            except (KeyError, TypeError, ValueError, OverflowError, RecursionError) as error:
                print("Skipped incomplete sample:", error, flush=True)
                continue
            note = reading_note(previous, sample)
            if note:
                print(note, flush=True)
            seq = sample.get("seq")
            if isinstance(seq, int) and not isinstance(seq, bool):
                if previous is None or sample.get("boot_id") != previous[0] or seq > previous[1]:
                    previous = (sample.get("boot_id"), seq)
            log.write(text+"\n")
            log.flush()
            print(sample["timestamp"], round(sample["mass_kg"],3), "kg", flush=True)

if __name__ == "__main__":
    main()
