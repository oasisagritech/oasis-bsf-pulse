"""How the logger's whole-frame summaries (peak_c = max of 768 pixels, mean_c = mean of 768 pixels)
relate to the bedding surface, for modelled MLX90640 noise and framing.

    python sim/frame_mc.py

Surface temperatures, pixel noise and framing are assumptions (see sim/README.md).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from logger import calibrate  # noqa: E402
import emulate  # noqa: E402


def summaries(noise_c, rim_share, frames, seed):
    """Mean error of peak_c (against the true hottest pixel) and of mean_c (against the true
    bedding mean), over `frames` frames through the logger's own calibrate()."""
    b = emulate.Bin(seed=seed, pixel_noise_c=noise_c, rim_share=rim_share)
    bedding = emulate.Bin(seed=seed, pixel_noise_c=0, rim_share=0).true_field
    peak_err, mean_err = [], []
    for _ in range(frames):
        rec = calibrate({"counts": b.counts(), "surface_c": [round(float(v), 2) for v in b.frame()]},
                        b.zero_counts, b.counts_per_kg)
        peak_err.append(rec["peak_c"] - bedding.max())
        mean_err.append(rec["mean_c"] - bedding.mean())
    return float(np.mean(peak_err)), float(np.mean(mean_err))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--frames", type=int, default=300)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "frame_mc.json")
    args = parser.parse_args(argv)
    report = {"note": "Predicted from an assumed surface and noise; not measured.", "peak_bias_c": {}, "mean_bias_c": {}}
    print("peak_c minus the true hottest spot (pixel noise only)")
    for noise in (0.1, 0.25, 0.5):
        p, _ = summaries(noise, 0.0, args.frames, 1)
        report["peak_bias_c"][f"noise {noise}"] = p
        print(f"  pixel noise {noise:4.2f} degC   peak reads {p:+.2f} degC")
    print("mean_c minus the bedding mean, when the bin rim (24 degC) is in the frame")
    for rim in (0.0, 0.125, 0.25):
        _, m = summaries(0.25, rim, args.frames, 2)
        report["mean_bias_c"][f"rim {rim}"] = m
        print(f"  {rim:4.0%} of the frame on the rim   mean reads {m:+.2f} degC")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
