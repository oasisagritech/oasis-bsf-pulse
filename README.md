# BSF-Pulse
An Oasis Agritech single-bin black soldier fly monitoring prototype for a future university pilot in Egypt. The university, bin geometry, budget and study dates remain open. The software demonstration uses synthetic data. Physical assembly and field validation are pending.

[Project page](https://oasisagritech.org/products/bsf-pulse/) · [Project repository](https://github.com/oasisagritech/oasis-bsf-pulse) · [Virtual build](sim/README.md)

## Start offline
Unzip the kit and open index.html in a browser. Change warming, feed, evaporation or harvest. Each of the 768 cells represents one simulated surface reading. The mass display applies an event balance to a starting gross mass of 8 kg. Temperature and mass controls are independent. Save field data separately in field-log.csv.

## Build choices and cost
Use a Raspberry Pi 5 for the first logger. The Jetson Orin Nano Super runs the same acquisition program and can replay frames for later image-analysis experiments. Either host connects by USB to one Pico 2 sensor interface. BOM.csv lists retail references in US dollars. The host plus thermal array and HX711 subtotal is **about $240 for the Pi** or **about $723 for Jetson** before tax, shipping, import costs, site-specific mechanics, Pico and reference instruments. These are partial planning prices. The Jetson listing showed sold out. Check availability before ordering. Gas monitoring is an optional separate study.

## Assemble the instrument
Measure maximum gross bin mass, support footprint, clearance above the exposed surface and available power. Choose a single-point load cell rated for gross bin plus platform, expected handling loads and the manufacturer's allowed platform dimensions. Bolt its fixed end to the base and live end to a rigid platform with the specified spacers and free travel. Ensure that legs, drains and cables cannot bypass the scale. Anchor the camera to an independent upright. Frame the exposed bedding and mark a repeatable patch. A closed opaque lid blocks the view. Check for condensation and direct sunlight. Keep the electronics dry during cleaning.

### Wiring on the sensor board
With power off, connect Pico 2 **3V3 OUT** to Pimoroni breakout VIN and SparkFun HX711 VCC and VDD. Connect all grounds. Pico GP4 goes to thermal SDA, GP5 to SCL, GP6 to HX711 DAT and GP7 to CLK. Use the sensor manufacturer's bridge assignments to connect excitation +/− and signal +/− to E+/E− and A+/A−. Verify labels on the purchased boards. The Pi or Jetson connects only by USB data cable. Use a short I²C cable. The editable cable saddle under hardware holds the cable jacket with a small tie. Measure the cable and tie and test print before installation. Keep it off the weighing platform.

### Install and calibrate
1. Install the CircuitPython build for Raspberry Pi Pico 2. From the matching CircuitPython library bundle, copy adafruit_mlx90640, adafruit_hx711 and dependencies including adafruit_bus_device into CIRCUITPY/lib. Copy firmware/boot.py and firmware/code.py to CIRCUITPY, then power cycle. On the host install Python 3 and pyserial, or stage a pyserial wheel before going offline.
2. Find the Pico USB CDC **data** port in /dev/serial/by-id. In a serial terminal open that port and read the counts field. Leave the platform installed but remove the bin. Average a series of stable counts for zero. Apply an independently known mass and average again. Counts per kg = (loaded mean − zero mean) / applied kg. Preserve sign. Close the terminal.
3. Run `python3 logger.py PORT session01.jsonl --zero ZERO --counts-per-kg FACTOR`, substituting measured values. Stop with Ctrl+C. Each line stores the UTC time the host received it, a random ID the device picks at each power-up, its reading number and its own clock at the reading (so gaps, restarts, repeats and USB delays can be told apart), the 32 × 24 row-major surface frame, peak, mean, raw counts, calibration and gross bin mass. Use a fresh file for each run. Confirm the host clock first. Console messages report missing samples, skipped readings (a corrupt frame, or a gross mass above 200 kg or below −2 kg, the zero noise allowed with no bin on the scale; change with `--max-kg` and `--min-kg`) and device restarts; none of them stops the logger. A device disconnect requires a new session.
4. Check zero return and at least two extra known loads across the expected range, centrally and at the corners. Repeat after repositioning or warming the instrument. Archive the calibration observations, board variants and firmware versions.

## First university trial
Before collection record bin dimensions, tare, lid state, camera height and angle, surface coverage, scale capacity, reference instrument IDs and accuracies, timing tolerance, and the error tolerances that would change a real husbandry decision. Assign a bin ID. Choose a sampling schedule staff can repeat.
- At each paired observation record time, a marked surface patch and its thermal pixel coordinates. Take an IR reference over the same footprint and near the same time. Record spot size, emissivity setting, distance and any disturbed bedding. Pair a separate depth probe with its depth if used.
- During stable periods compare the instrument gross mass to an independent gross weigh-in with the same bin contents. Log every addition or removal with measured mass and time. Mark handling and missing frames. Take repeated pairs over multiple days including before and after feeding.
- Calculate paired sensor minus reference differences separately in °C and kg. Report sample counts, missing pairs, mean signed error, mean absolute error and largest absolute error. Inspect by day, position and load. Compare with the predefined tolerances. Whole-bin peak is a different measurement from a single spot.
- For each interval reconcile start mass + feed + water − drainage − harvest − removed residue − end mass. The residual includes evaporation, other exchanges and error. Estimate evaporation separately, e.g. with a matched control weighed alongside the bin, documenting differences in airflow and moisture. Retain unexplained mass explicitly.
- For a separate conversion trial measure initial larval biomass, harvested and remaining larval biomass, feed supplied and representative dry-matter fractions. Define the denominator (feed offered or consumed) in advance. Separate residual feed when reporting consumption. Report uncertainties and replicate across bins before generalizing.

## Hardware sources
Consult the [thermal breakout listing](https://www.pishop.ca/product/mlx90640-thermal-camera-breakout/), [SparkFun amplifier listing](https://www.pishop.ca/product/sparkfun-load-cell-amplifier-hx711/) and [CircuitPython HX711 example](https://docs.circuitpython.org/projects/hx711/en/latest/examples.html).

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list, [BOM.csv](BOM.csv)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/`](hardware/). [Turn them in 3D](https://oasisagritech.org/designs/bsf-pulse/). CAD only: not yet sliced, printed or fit-checked.
