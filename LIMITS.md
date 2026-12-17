# Pass/fail limits

Set before any bin is instrumented: these are acceptance limits for the first university trial,
not results. A logger that fails a line is fixed and the check repeated before its data are used.
`python3 check_run.py SESSION.jsonl --pairs field-log.csv` checks lines 1–4 (exit code 0 = pass).

| # | Check | Pass when |
|---|---|---|
| 1 | Missed readings | at most **1 %** of the readings the device numbered are missing from a session |
| 2 | Device restarts | **0** within a session (a restart means power or USB trouble; find the cause) |
| 3 | Surface temperature, thermal pixel against the IR reference over the same patch | mean absolute error **≤ 2.0 °C** and largest error **≤ 4.0 °C**, over **≥ 10** pairs on **≥ 3** days |
| 4 | Gross mass against an independent weigh-in with the same bin contents | every pair within **±0.1 kg or ±0.5 %** of the reference, whichever is larger, over **≥ 5** pairs |
| 5 | Zero return and corners (README step 4) | back to zero within **±0.05 kg** after unloading; a check weight at each corner within **±0.1 kg** of the centre reading |
| 6 | Clock | `python3 clockcheck.py` passes, and the host clock is within **±2 s** of an independent clock at the start and end of each session |
| 7 | Restart after a power cut | the `bsf-pulse` service is logging to a new file within **2 minutes** of power returning |

The temperature limits allow for the MLX90640's own accuracy (about ±1–1.5 °C at bedding
temperatures) plus the mismatch between a pixel and the IR thermometer's spot. Report the
signed differences too: a steady offset can be corrected, scatter cannot.
