"""Archive USB frames on either Linux host. The output file must be new.

Each line keeps the host's UTC time of receipt (`timestamp`) and, from firmware that sends
them, the device's reading number (`seq`) and its own clock at the reading (`uptime_ms`), so
gaps, restarts and USB delays can be seen. A corrupt or impossible reading is skipped with a
console message; it never stops the logger."""
import argparse
import json
import math
from datetime import datetime, timezone
from statistics import mean

MAX_KG = 200.0  # gross mass beyond this (either sign) is a corrupt reading, not a bin


def calibrate(record, zero, counts_per_kg, max_kg=MAX_KG):
    frame = record["surface_c"]
    if len(frame) != 768 or not all(math.isfinite(v) for v in frame):
        raise ValueError("Expected 768 finite temperatures")
    counts = record["counts"]
    if isinstance(counts, bool) or not math.isfinite(counts):
        raise ValueError("Invalid scale counts")
    mass_kg = (counts-zero)/counts_per_kg
    if not math.isfinite(mass_kg) or abs(mass_kg) > max_kg:
        raise ValueError(f"Mass {mass_kg} kg outside the scale range of +/-{max_kg} kg")
    return dict(record, timestamp=datetime.now(timezone.utc).isoformat(),
                mass_kg=mass_kg, peak_c=max(frame),
                mean_c=mean(frame), zero_counts=zero, counts_per_kg=counts_per_kg)

def main():
    import serial
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("output")
    parser.add_argument("--zero", type=float, required=True)
    parser.add_argument("--counts-per-kg", type=float, required=True)
    parser.add_argument("--max-kg", type=float, default=MAX_KG, help="largest believable gross mass")
    args = parser.parse_args()
    if not all(map(math.isfinite, [args.zero, args.counts_per_kg])) or not args.counts_per_kg:
        parser.error("Supply finite calibration values and a nonzero scale factor")
    last_seq = None
    with serial.Serial(args.port, timeout=8) as device, open(args.output, "x", encoding="utf8") as log:
        while True:
            line = device.readline()
            if not line:
                print("No sample received", flush=True)
                continue
            try:
                sample = calibrate(json.loads(line), args.zero, args.counts_per_kg, args.max_kg)
                text = json.dumps(sample, allow_nan=False)
            except (KeyError, TypeError, ValueError, OverflowError, RecursionError) as error:
                print("Skipped incomplete sample:", error, flush=True)
                continue
            seq = sample.get("seq")
            if isinstance(seq, int) and last_seq is not None:
                if seq <= last_seq:
                    print("Device restarted: reading number went back to", seq, flush=True)
                elif seq > last_seq + 1:
                    print("Missed", seq - last_seq - 1, "readings before number", seq, flush=True)
            if isinstance(seq, int):
                last_seq = seq
            log.write(text+"\n")
            log.flush()
            print(sample["timestamp"], round(sample["mass_kg"],3), "kg", flush=True)

if __name__ == "__main__":
    main()
