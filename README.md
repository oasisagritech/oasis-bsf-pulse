# BSF-Pulse

**Prototype (TRL 2)** · bench validation pending. This is the stage shown on [oasisagritech.org](https://oasisagritech.org/products/bsf-pulse/).
An Oasis Agritech single-bin black soldier fly monitoring prototype for a future university pilot in Egypt. The university, bin geometry, budget and study dates remain open. The software demonstration uses synthetic data. Physical assembly and field validation are pending.

[Project page](https://oasisagritech.org/products/bsf-pulse/) · [Project repository](https://github.com/oasisagritech/oasis-bsf-pulse) · [Pass/fail limits](LIMITS.md) · [Virtual build](sim/README.md)

## Start offline
Unzip the kit and open index.html in a browser. Change warming, feed, evaporation or harvest. Each of the 768 cells represents one simulated surface reading. The mass display applies an event balance to a starting gross mass of 8 kg. Temperature and mass controls are independent. Save field data separately in field-log.csv.

## Build and cost
Use a Raspberry Pi 5 for the first logger. The Pi connects by USB to one Pico 2 sensor interface. BOM.csv lists exact part numbers and US supplier prices in US dollars (checked December 2026). The host, thermal camera and HX711 come to **about $185–215**; the whole kit with the 100 kg load cell, platform, box, camera support and IR reference thermometer to **about $620–780**, before tax and shipping, with the reference scale borrowed. The load cell price is Rice Lake's US list price, checked 2026-12-17. Gas monitoring is an optional separate study.

## Assemble the instrument
Measure maximum gross bin mass, support footprint, clearance above the exposed surface and available power. Choose a single-point load cell rated for gross bin plus platform, expected handling loads and the manufacturer's allowed platform dimensions. Bolt its fixed end to the base and live end to a rigid platform with the specified spacers and free travel. Ensure that legs, drains and cables cannot bypass the scale. Anchor the camera to an independent upright. Frame the exposed bedding and mark a repeatable patch. A closed opaque lid blocks the view. Check for condensation and direct sunlight. Keep the electronics dry during cleaning.

### Wiring on the sensor board
With power off, connect Pico 2 **3V3 OUT** to the MLX90640 breakout VIN and SparkFun HX711 VCC and VDD. Connect all grounds. Pico GP4 goes to thermal SDA, GP5 to SCL, GP6 to HX711 DAT and GP7 to CLK. Use the sensor manufacturer's bridge assignments to connect excitation +/− and signal +/− to E+/E− and A+/A−. Verify labels on the purchased boards. The Pi connects only by USB data cable. Use a short I²C cable. The editable cable saddle under hardware holds the cable jacket with a small tie. Measure the cable and tie and test print before installation. Keep it off the weighing platform.

### Install and calibrate
1. Install the CircuitPython build for Raspberry Pi Pico 2. From the matching CircuitPython library bundle, copy adafruit_mlx90640, adafruit_hx711 and dependencies including adafruit_bus_device into CIRCUITPY/lib. Copy firmware/boot.py and firmware/code.py to CIRCUITPY, then power cycle. On the host install Python 3 and pyserial, or stage a pyserial wheel before going offline.
2. Find the Pico USB CDC **data** port in /dev/serial/by-id. In a serial terminal open that port and read the counts field. Leave the platform installed but remove the bin. Average a series of stable counts for zero. Apply an independently known mass and average again. Counts per kg = (loaded mean − zero mean) / applied kg. Preserve sign. Close the terminal.
3. Run `python3 logger.py PORT session01.jsonl --zero ZERO --counts-per-kg FACTOR`, substituting measured values. Stop with Ctrl+C. For unattended logging run `sudo ./deploy/install.sh` instead and put the port, bin ID and calibration in `/etc/bsf-pulse/session.env`: the `bsf-pulse` systemd service starts at boot, writes a new file in `/var/lib/bsf-pulse/` at each start, restarts after a USB disconnect or crash (`Restart=on-failure`), and waits while the clock reads before 2026 (`clockcheck.py`). Plug the RTC battery into the Pi 5's BAT socket so times survive power cuts. Each line stores the UTC time the host received it, a random ID the device picks at each power-up, its reading number and its own clock at the reading (so gaps, restarts, repeats and USB delays can be told apart), the 32 × 24 row-major surface frame, peak, mean, raw counts, calibration and gross bin mass. Use a fresh file for each run. Confirm the host clock first. Console messages report missing samples, skipped readings (a corrupt frame, or a gross mass above 200 kg or below −2 kg, the zero noise allowed with no bin on the scale; change with `--max-kg` and `--min-kg`) and device restarts; none of them stops the logger. A device disconnect requires a new session.
4. Check zero return and at least two extra known loads across the expected range, centrally and at the corners. Repeat after repositioning or warming the instrument. Archive the calibration observations, board variants and firmware versions. Compare every result with the [pass/fail limits](LIMITS.md); `python3 check_run.py SESSION.jsonl --pairs field-log.csv` checks the session and the reference pairs.

## First university trial
Before collection record bin dimensions, tare, lid state, camera height and angle, surface coverage, scale capacity, reference instrument IDs and accuracies, timing tolerance, and the error tolerances that would change a real husbandry decision. Assign a bin ID. Choose a sampling schedule staff can repeat.
- At each paired observation record time, a marked surface patch and its thermal pixel coordinates. Take an IR reference over the same footprint and near the same time. Record spot size, emissivity setting, distance and any disturbed bedding. Pair a separate depth probe with its depth if used.
- During stable periods compare the instrument gross mass to an independent gross weigh-in with the same bin contents. Log every addition or removal with measured mass and time. Mark handling and missing frames. Take repeated pairs over multiple days including before and after feeding.
- Calculate paired sensor minus reference differences separately in °C and kg. Report sample counts, missing pairs, mean signed error, mean absolute error and largest absolute error. Inspect by day, position and load. Compare with the predefined tolerances. Whole-bin peak is a different measurement from a single spot.
- For each interval reconcile start mass + feed + water − drainage − harvest − removed residue − end mass. The residual includes evaporation, other exchanges and error. Estimate evaporation separately, e.g. with a matched control weighed alongside the bin, documenting differences in airflow and moisture. Retain unexplained mass explicitly.
- For a separate conversion trial measure initial larval biomass, harvested and remaining larval biomass, feed supplied and representative dry-matter fractions. Define the denominator (feed offered or consumed) in advance. Separate residual feed when reporting consumption. Report uncertainties and replicate across bins before generalizing.

## Hardware sources
Consult the [thermal camera listing](https://www.adafruit.com/product/4407), [SparkFun amplifier listing](https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html) and [CircuitPython HX711 example](https://docs.circuitpython.org/projects/hx711/en/latest/examples.html).

## Cite

Haddad H. (2026). BSF-Pulse v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24847319

This DOI always resolves to the latest archived version.

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

[`okh.toml`](okh.toml) lists where the parts list, build instructions and design files are, in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list, [BOM.csv](BOM.csv)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/`](hardware/). [Turn them in 3D](https://oasisagritech.org/designs/bsf-pulse/). CAD only: not yet sliced, printed or fit-checked.
