# BSF-Pulse virtual build

Runs the instrument's own code against a modelled bin before any part is bought.

- `firmware/code.py` runs unchanged under stand-ins for CircuitPython's `board`, `busio`,
  `digitalio`, `usb_cdc`, `adafruit_mlx90640` and `adafruit_hx711`, on a virtual clock. The camera
  sees a 32 × 24 bedding surface with a warm patch and pixel noise; the scale sees an 8 kg bin.
- Everything the firmware writes to the USB data port is fed to the unchanged `logger.py` through
  a stand-in for pyserial, and the archived JSONL is checked.
- `sim/frame_mc.py` asks how the logger's whole-frame `peak_c` and `mean_c` relate to the bedding.

Nothing here is measured.

    python -m pytest -q sim test_logger.py
    python sim/frame_mc.py

## What it found (2026-12-08)

**Firmware and logger: no faults.** The stream is archived with the right mass and all 768 pixels.
A camera read error ("Too many retries") skips one sample and carries on; nothing is queued while
the host is not reading, so no stale frames arrive later; the logger skips a partial first line,
a garbled line and a frame with a missing pixel, and keeps going.

**Data volume.** At the 2 Hz refresh a full frame takes about 1 s, plus the 1 s pause, so there is
one record about every 2 s, each about 5.3 KB. That is roughly 9 MB an hour, 220 MB a day and
6.6 GB a month per bin. Fine for a Pi with a 32 GB card over a pilot, but plan the archive copy.

**Frame the bedding only.** `mean_c` averages all 768 pixels. If the bin rim (here 24 °C, against
32 °C bedding) fills an eighth of the frame, the mean reads 1 °C low; a quarter, 2 °C low. The
README already says to frame the exposed bedding; when pairing with the IR reference, compare the
marked patch's pixels, not `mean_c`.

**`peak_c` is close to the hottest spot.** With pixel noise of 0.1–0.5 °C, the maximum of 768
pixels read 0.0–0.4 °C above the true hottest spot of a broad warm patch. A small, sharp hot spot
would be read lower, since one pixel covers a patch of bedding several centimetres across.

## Assumptions

| Item | Value | Basis |
| --- | --- | --- |
| Camera | 32 × 24 pixels; full frame = two subpages at the 2 Hz refresh; pixel noise 0.1–0.5 °C | MLX90640 datasheet (subpages); noise assumed |
| Surface | 32 °C bedding with a 38 °C warm patch; rim at 24 °C | assumed |
| Scale | one HX711 conversion per record, 30 counts noise, −21,000 counts/kg | assumed |
