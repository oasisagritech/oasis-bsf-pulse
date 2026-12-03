"""Archive USB frames on either Linux host. The output file must be new."""
import argparse
import json
import math
from datetime import datetime, timezone
from statistics import mean

def calibrate(record, zero, counts_per_kg):
    frame = record["surface_c"]
    if len(frame) != 768 or not all(math.isfinite(v) for v in frame):
        raise ValueError("Expected 768 finite temperatures")
    counts = record["counts"]
    if not math.isfinite(counts):
        raise ValueError("Invalid scale counts")
    return dict(record, timestamp=datetime.now(timezone.utc).isoformat(),
                mass_kg=(counts-zero)/counts_per_kg, peak_c=max(frame),
                mean_c=mean(frame), zero_counts=zero, counts_per_kg=counts_per_kg)

def main():
    import serial
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("output")
    parser.add_argument("--zero", type=float, required=True)
    parser.add_argument("--counts-per-kg", type=float, required=True)
    args = parser.parse_args()
    if not all(map(math.isfinite, [args.zero, args.counts_per_kg])) or not args.counts_per_kg:
        parser.error("Supply finite calibration values and a nonzero scale factor")
    with serial.Serial(args.port, timeout=8) as device, open(args.output, "x", encoding="utf8") as log:
        while True:
            line = device.readline()
            if not line:
                print("No sample received", flush=True)
                continue
            try:
                sample = calibrate(json.loads(line), args.zero, args.counts_per_kg)
            except (KeyError, TypeError, ValueError) as error:
                print("Skipped incomplete sample:", error, flush=True)
                continue
            log.write(json.dumps(sample, allow_nan=False)+"\n")
            log.flush()
            print(sample["timestamp"], round(sample["mass_kg"],3), "kg", flush=True)

if __name__ == "__main__":
    main()
