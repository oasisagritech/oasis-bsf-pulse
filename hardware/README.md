# BSF-Pulse: 3D-printable parts

Cable saddle screwed to an independent rail.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `cable-saddle.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/cable-saddle.stl` | 33.99 × 12 × 7.4 | 1.5 | 1.2 | 21% |

**Revision 3 (2026-12-18):** waisted foot with rounded screw ends and filleted joins, a 0.6 mm chamfer on the bed edge and a bridge with rounded top edges and corners. The M3 holes, the 4 × 2 mm tie slot, length, width and height are unchanged. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

3D view: https://oasisagritech.org/designs/bsf-pulse/

Licence: CERN-OHL-P-2.0 (hardware).
