# Phys 39, Instrumentation Laboratory

**Team:** Kapil Naidu and Samuel Cohen
**Course:** Phys 39, Fall 2026

Team repository for the temperature-control instrument built across the
semester. The instrument measures temperature with an NTC thermistor in a
voltage divider and drives a thermoelectric cooler in either direction through
a BTS7960 H-bridge, first by hand and later under Python control.

---

## Repository layout

```
arduino/module_0N/        authoritative Arduino sketches, grouped by module
code/module_01/           Module 1 sketches, kept at their original paths
data/module_0N/           raw captures, one folder per module
docs/module_notes/        written evidence notes
docs/assessments/         Markdown sources of the A2 and A3 PDFs
docs/A1/A2/A3_Naidu_Cohen.pdf  submitted assessments
docs/images/              photographs, Serial Plotter and oscilloscope captures
docs/figures/module_0N/   figures, one folder per module
python/                   Python programs for Module 3 onward
requirements.txt          Python dependencies
```

Each sketch folder has the same name as the `.ino` inside it, which the Arduino
IDE requires. Grouping those folders under a module directory is fine; the IDE
only cares about the sketch's immediate parent.

The Module 1 sketches stay at `code/module_01/` because the submitted A1 PDF
cites those paths.

---

## Hardware and pin map

Arduino Uno, powered over USB. Actuator power is a separate 12 V supply
(ALITOVE ALT-1210T, 12 V 10 A) feeding the H-bridge `B+` and `B-` directly,
not through the terminal block.

| Arduino pin | Connected to | Notes |
|---|---|---|
| `A0` | thermistor divider midpoint | `5V` - 100 kΩ - `A0` - thermistor - `GND`. Thermistor is the LOWER leg |
| `A1` | trim pot wiper | outer terminals to `5V` and `GND` |
| `11` | SPDT direction switch, common | outer terminals to `5V` and `GND`. Module 3 Part 3 onward |
| `9` | H-bridge `RPWM` | logic-level control input, not a power output |
| `10` | H-bridge `LPWM` | logic-level control input, not a power output |
| `5V` | H-bridge `R_EN`, `L_EN`, logic `VCC` | both enables stay high; direction is chosen by which input gets PWM |
| `GND` | H-bridge logic `GND` | common ground is required for every measurement |

H-bridge `M+` and `M-` are driven power outputs. The load (a small DC motor in
Module 2, the TEC from Module 3) connects there through paired positions on the
barrier strip. `R_IS` and `L_IS` are left unconnected.

**Oscilloscope grounding.** Every probe ground clip goes to Arduino `GND`.
Never to `M+` or `M-`: a ground clip is earth-referenced and both of those are
driven outputs, so grounding either one can short the bridge. Measure `M+` and
`M-` with the probe tip, each relative to Arduino `GND`.

**Sensor part.** TDK/EPCOS **B57861S0104F040V24**, R/T characteristic No. 2014,
R25 = 100.000 kΩ, B25/100 = 4540 K, ±1%, dissipation factor 1.5 mW/K, cooling
time constant about 15 s in air.

---

## Which sketch goes with which program

| Sketch | Module and part | Input | Output | Pair with |
|---|---|---|---|---|
| [`thermistor_serial`](arduino/module_02/thermistor_serial/thermistor_serial.ino) | 2, Parts 1 and 2 | `A0` thermistor | labeled line, or one bare number per line for Serial Plotter | Serial Monitor or Serial Plotter |
| [`trimpot_hbridge`](arduino/module_02/trimpot_hbridge/trimpot_hbridge.ino) | 2, Part 3 | `A1` pot, pin 11 direction | PWM on pin 9 or 10 | Serial Monitor |
| [`tec_manual_fixed_direction`](arduino/module_03/tec_manual_fixed_direction/tec_manual_fixed_direction.ino) | 3, Part 2 | `A0`, `A1` | PWM on pin 10 only, pin 9 held LOW | Serial Monitor |
| [`tec_manual_hardware_direction`](arduino/module_03/tec_manual_hardware_direction/tec_manual_hardware_direction.ino) | 3, Part 3 | `A0`, `A1`, pin 11 switch | PWM on pin 9 or 10 | Serial Monitor |
| [`tec_python_control`](arduino/module_03/tec_python_control/tec_python_control.ino) | 3, Part 6 | `A0` and serial commands | PWM on pin 9 or 10 | [`tec_control_gui.py`](python/tec_control_gui.py) |
| [`tec_open_loop_safety`](arduino/module_04/tec_open_loop_safety/tec_open_loop_safety.ino) | 4 and 5 | `A0` and serial commands | PWM on pin 9 or 10, 60 °C software shutdown | [`tec_control_gui.py`](python/tec_control_gui.py) (Module 4), [`tec_p_control_gui.py`](python/tec_p_control_gui.py) (Module 5) |
| [`tec_pi_safety`](arduino/module_06/tec_pi_safety/tec_pi_safety.ino) | 6 | `A0` (mean of 1000 ADC readings) and serial commands | PWM on pin 9 or 10, 60 °C software shutdown | [`tec_pi_control_gui.py`](python/tec_pi_control_gui.py) |

`thermistor_serial` has a `PLOTTER_MODE` flag: `false` prints the labeled line
for Serial Monitor, `true` prints one bare number per line for Serial Plotter.

The display-only [`tec_temperature_strip_chart.py`](python/tec_temperature_strip_chart.py)
reads the same measurement line as `tec_control_gui.py` but never writes to the
port, so it works with any of the Module 3 sketches.

---

## How to upload and run

Arduino, for any sketch:

1. Open the `.ino` from its folder under `arduino/`.
2. Select the Uno and its port, then Upload.
3. Open Serial Monitor at **9600 baud**. A blank window almost always means the
   baud dropdown does not match `Serial.begin()`.

Python, for Module 3 Parts 4 onward:

```bash
pip install -r requirements.txt
python python/tec_temperature_strip_chart.py     # display only
python python/tec_control_gui.py                 # full manual control (Modules 3, 4)
python python/tec_p_control_gui.py               # P control (Module 5)
python python/tec_pi_control_gui.py              # P and PI control (Module 6)
```

Set `SERIAL_PORT` near the top of whichever program you run. If it is wrong,
the program lists the ports it can see and exits rather than failing silently.

**One serial port, one owner.** The Uno has a single USB serial connection and
access to it is all or nothing. Close Arduino Serial Monitor and Serial Plotter
completely before starting a Python program, and close Python before reopening
either. Because Serial Monitor cannot stay open, both Python programs print
every received line to the terminal.

---

## Serial line formats

Module 2, `thermistor_serial` with `PLOTTER_MODE = false`:

```
time = 156.00 s    average ADC = 450.3    voltage = 2.201 V    resistance = 78.64 kOhm    temperature = 29.8 C    samples = 500
```

Module 3, all three TEC sketches:

```
Temperature (C): 27.73, Time (s): 645.06, PWM: 120, Heat/Cool: 1
```

| Field | Meaning |
|---|---|
| `Temperature (C)` | plate temperature from the averaged divider reading. `---` means the divider reading was not usable, not that it is cold |
| `Time (s)` | Arduino `millis()` since reset, in seconds. The instrument's own clock, not the laptop's |
| `PWM` | commanded duty out of 255. One count is 8.000 µs of high time |
| `Heat/Cool` | `1` means OBSERVED heating, `0` means OBSERVED cooling, assigned from the bench experiment rather than from a pin number |

Lines beginning with `#` are the Arduino's own comments, headings, command
acknowledgements and faults. The Python parsers show them and do not try to
read them as measurements.

Commands from Python to Arduino, one per line:

```
SET PWM 120 DIR HEAT
SET PWM 45 DIR COOL
```

Anything else sets PWM to zero.

### CSV written by the Python programs

Columns carry their units in the names: `time_s`, `temperature_C`, `pwm`,
`heat_cool`. One row per accepted measurement, flushed immediately, so an
unplugged cable costs at most the last row.

---

## Module 1: first contact with the instrument

Evidence note: [`docs/module_notes/module_01_evidence.md`](docs/module_notes/module_01_evidence.md)
Submitted as [`docs/A1_Naidu_Cohen.pdf`](docs/A1_Naidu_Cohen.pdf)

| Sketch | What it does |
|---|---|
| [`adc_raw.ino`](code/module_01/adc_raw.ino) | prints the raw 10-bit integer as `ADC:nnn` |
| [`adc_volts.ino`](code/module_01/adc_volts.ino) | converts each count to a voltage |
| [`averaging_compare.ino`](code/module_01/averaging_compare.ino) | alternates 100 single readings with 100 thousand-reading averages, and times the acquisition loop |
| [`pwm_brightness.ino`](code/module_01/pwm_brightness.ino) | maps the averaged pot voltage to PWM on pin 9 |
| [`blink_ratio.ino`](code/module_01/blink_ratio.ino) | blinks an LED at a chosen HIGH:LOW ratio |

| Quantity | Measured |
|---|---|
| ADC range | 0 to 1023, 1024 codes |
| One-count resolution | 4.88 mV |
| s, 100 single readings | 2.035 mV |
| s, 100 averages of 1000 | 0.0726 mV |
| Measured s₁₀₀₀/s₁ | 0.0357 against a prediction of 0.0316 |
| Effective bits gained | 4.81 against an ideal of 4.98 |
| Time per `analogRead()` | 112.0 µs, so 8,925 conversions per second |
| PWM frequency, pin 9 | 490.421 Hz measured, 490.196 Hz predicted |
| PWM duty at two pot settings | 20.0% and 80.0%, pulse widths 408.1 µs and 1.632 ms |
| Rise time | 3.238 µs |

Hardware: pot into A0, LED on pin 9 through a 3.25 kΩ series resistor. The TEC
supply stayed off for the whole session.

---

## Module 2: first real instrument pieces

Evidence note: [`docs/module_notes/module_02_instrument_pieces.md`](docs/module_notes/module_02_instrument_pieces.md)
This note is the `C2` evidence record and covers all nine required items.

Data: [`data/module_02/part1_part2_thermistor.txt`](data/module_02/part1_part2_thermistor.txt)
and [`data/module_02/part3_hbridge_motor.txt`](data/module_02/part3_hbridge_motor.txt)

| Quantity | Result |
|---|---|
| Baseline plate temperature | 20.9 °C, stable |
| Finger contact | 29.8 °C, decaying back to 21.1 °C about 35 s after release |
| Serial Plotter records | three runs, 571 values total |
| Direction symmetry | verified at duty 85, 197, 216 and 254 of 255 |
| Rotation | pin 11 HIGH gave clockwise, LOW gave counterclockwise |
| PWM timebase | 490.196 Hz, 2040 µs, exactly 8.000 µs per `analogWrite` count |
| Speed sweep | 14 settings from duty 20 to 254 |

The TEC and thermal switch were disconnected for all of Module 2. The only
load driven was a small DC motor.

---

## Module 3: manual TEC and first Python GUI

In progress. Note: `docs/module_notes/module_03_tec_gui.md`

Working so far: the thermistor channel reads a plausible calibrated
temperature through the divider, and both manual sketches drive the H-bridge
from the trim pot with a low-power cap.

Both manual sketches start **disarmed** and force PWM to zero until the trim
pot has been seen at zero, so the pre-power checklist line "PWM starts at zero"
is enforced in hardware terms rather than trusted. All three Module 3 sketches
refuse to report a temperature when the divider reading falls outside ADC 20 to
1000, and print the likely wiring cause instead of a number.

---

## Module 4: open-loop calibration and software safety

Evidence note: [`docs/module_notes/module_04_open_loop_tec.md`](docs/module_notes/module_04_open_loop_tec.md)
Submitted as [`docs/A2_Naidu_Cohen.pdf`](docs/A2_Naidu_Cohen.pdf) (source
[`docs/assessments/a2_open_loop_tec.md`](docs/assessments/a2_open_loop_tec.md))

| Quantity | Result |
|---|---|
| Heating susceptibility χ<sub>h</sub> | 0.501 °C per PWM count |
| Cooling susceptibility χ<sub>c</sub> | 0.181 °C per PWM count |
| Room temperature T<sub>amb</sub> | 21.54 °C |
| Time constant τ | 62.9 ± 5.0 s, fitted to the eight constant-command steps (`python/estimate_tau.py`) |
| Software shutdown | 60 °C latch in the sketch, trip tested (`data/module_04/part1_safety_shutdown_test.txt`) |

Raw data: `data/module_04/full_run.csv`. Figure:
`python3 python/plot_open_loop_calibration.py`.

---

## Module 5: P control

Evidence note: [`docs/module_notes/module_05_p_control.md`](docs/module_notes/module_05_p_control.md)

Sketch `tec_open_loop_safety` (unchanged) with
[`python/tec_p_control_gui.py`](python/tec_p_control_gui.py). Raw data in
`data/module_05/`, figures in `docs/figures/module_05/`
(`python3 python/plot_droop.py`, `python3 python/plot_p_control_traces.py`).

---

## Module 6: PI control and lumped thermal models

Evidence notes:
[`docs/module_notes/module_06_pi_modeling.md`](docs/module_notes/module_06_pi_modeling.md) (Part I)
and [`docs/module_notes/module_06_part2_two_lump.md`](docs/module_notes/module_06_part2_two_lump.md) (Part II).
Submitted as [`docs/A3_Naidu_Cohen.pdf`](docs/A3_Naidu_Cohen.pdf) (source
[`docs/assessments/a3_feedback_model.md`](docs/assessments/a3_feedback_model.md)).

**On the bench.** Upload `arduino/module_06/tec_pi_safety`, quit the Arduino
IDE (it holds the port), then run `python3 python/tec_pi_control_gui.py` from
the repository root. The control law and its anti-windup are all in
`pi_step()`. Each launch writes a new
`data/module_06/pi_run_YYYYMMDD_HHMMSS.csv` and never overwrites one. Columns:

| Column | Meaning |
|---|---|
| `time_s`, `temperature_C`, `pwm`, `heat_cool` | from the Arduino line |
| `setpoint_C`, `error_C` | setpoint and e = T<sub>set</sub> − T |
| `dt_s` | time since the previous accepted reading |
| `q_Cs` | integral state after this update, °C·s |
| `u_P`, `u_I`, `u_req`, `u_applied` | signed PWM counts, + heats and − cools |
| `pwm_sent` | signed integer actually commanded |
| `saturated`, `q_held` | command at the limit; integral step refused by anti-windup |
| `mode`, `kp`, `ki`, `pwm_limit`, `anti_windup`, `control_on`, `run` | settings in force for that row |

The six Goldilocks runs are in `data/module_06/pi_run_20261013_094149.csv`
(Runs 1, 2, 4, 5) and `data/module_06/pi_run_20261014_111720.csv` (Runs 3, 6),
with the bench logs `data/module_06/bench_log_2026-10-13.md` and
`bench_log_2026-10-14.md`. Chosen gains: P, K<sub>p</sub> = 16 PWM/°C; PI,
K<sub>p</sub> = 12 PWM/°C with K<sub>i</sub> = 0.2 PWM/(°C s).

**Simulation.** The course simulator is kept at
[`python/Lab_6_7_modeling_tec.py`](python/Lab_6_7_modeling_tec.py) and run with
`python3 python/Lab_6_7_modeling_tec.py` (needs tkinter and matplotlib).
`Lab_6_7_modeling_tec_v3.py` at the top level is the course's later version,
kept for reference; with the instructor's agreement our results use the
earlier one.

**Reproducing the figures and numbers**, all from the repository root:

```bash
python3 python/simulate_one_lump.py              # Part I one-lump simulations
python3 python/open_loop_course_sim_check.py     # Part I Part 4, course simulator open loop
python3 python/plot_part5_overshoot.py           # Part I Part 5, marked overshoot
python3 python/plot_goldilocks_experiment.py     # six measured runs and step metrics
python3 python/simulate_goldilocks_two_lump.py   # six two-lump simulations, comparison
python3 python/sampling_delay_check.py           # can sampling delay explain Run 3?
python3 python/pi_55c_check.py                   # A3 Q4: 55 C, windup, integral reset
python3 python/insulation_sensitivity.py         # oral review: operating points, foam-removal sensitivity
python3 python/plot_a3_figures.py                # print-size A3 figures
python3 python/build_a3_pdf.py                   # A3 PDF (reportlab, DejaVu fonts)
```

`build_a2_pdf.py` and `build_a3_pdf.py` look for the DejaVu fonts in
`/usr/share/fonts/truetype/dejavu`, the Linux location.

---

## Module 7: rod instrument (C5) and stationary fin

Notes: [`docs/module_notes/module_08_rod_instrument.md`](docs/module_notes/module_08_rod_instrument.md)
(acquisition chain, wiring, procedure, C5 checklist),
[`docs/module_notes/module_08_stationary_fin.md`](docs/module_notes/module_08_stationary_fin.md)
(fit method and results), and the Part I preparation notes
[`docs/theory/theory_bridge_chapter_1_notes.md`](docs/theory/theory_bridge_chapter_1_notes.md).
The `module_08` paths follow the course page.

**Hardware assumptions.** Base thermistor on A0 as in Modules 3 to 6; rod
thermistors on A1 to A5 (edit `rodPins[]`), each the lower leg of its own
divider, 5V - R_fixed - pin - thermistor - GND. The old trim pot must be off A1.

| Sketch | Pair with | Output |
|---|---|---|
| [`rod_tec_multichannel`](arduino/module_08/rod_tec_multichannel/rod_tec_multichannel.ino) | [`python/rod_pi_logger.py`](python/rod_pi_logger.py) | the Module 6 line with `, Rod (C): R1, R2, ...` appended, one time stamp per line |

The Module 6 GUI still works with this sketch (it ignores the rod field).

**Data format.** `data/module_08/rod_run_YYYYMMDD_HHMMSS.csv` has the Module 6
PI columns followed by `T_<channel>_C` for each rod channel (raw beta-equation
values, °C), plus `_meta.json` (units, channels, commit, sensor map) and
`_notes.csv` (timed notes). Channel names and positions:
[`data/module_08/sensor_map.csv`](data/module_08/sensor_map.csv) (fill in the
measured positions before analysis).

```bash
python3 python/rod_pi_logger.py                                   # acquisition with PI base control
python3 python/analysis/rod_calibration.py <run.csv> --t0 S --t1 S # sensor cross-check, offsets
python3 python/analysis/rod_step_response.py <run.csv> --offsets <calibration.csv>
python3 python/analysis/stationary_fin_fit.py <run.csv> --length-mm L --troom T --radius-mm R --offsets <calibration.csv>
```

## Module 8, Part I: Angstrom method

Study note covering the whole course page with every result: [`docs/module_notes/module_08_part1_complete.md`](docs/module_notes/module_08_part1_complete.md).

Notes: [`docs/module_notes/module_08_angstrom.md`](docs/module_notes/module_08_angstrom.md)
(acquisition, run order, P3 predictions, S18 results). Rod geometry:
[`data/module_08/rod_geometry.csv`](data/module_08/rod_geometry.csv).

| Sketch | Pair with | Output |
|---|---|---|
| [`angstrom_tec`](arduino/module_08/angstrom_tec/angstrom_tec.ino) | [`python/angstrom_gui.py`](python/angstrom_gui.py) | one CSV record every 500 ms (format below); setpoint, OL / P / PI control and the cooling multiplier are computed on the Arduino |

```text
time_ms,run_state,control_mode,step,Ta_C,Tb_C,period_s,setpoint_C,feedforward_pwm,TEC_C,T1_C,T2_C,T3_C,T4_C,T5_C,controller_pwm,heating_to_cooling_ratio,signed_pwm
```

`nan` marks a field that does not apply in the selected mode (or an unreadable
channel). Frequency schedules: `SCHED CLEAR`, `SCHED ADD <duration_s> <Ta> <Tb> <period_s>`,
`SCHED LIST`, `SCHED START` (from the GUI's schedule box); `step` and `run_state` 2 mark a
scheduled run. The GUI saves every valid record unchanged to
`data/module_08/angstrom_live_YYYYMMDD_HHMMSS.csv` with `_events.txt`,
`_notes.csv` and `_meta.json`.

```bash
python3 python/angstrom_gui.py                                    # live run
python3 python/angstrom_gui.py --check-file <run.csv>              # record counts for a saved file
python3 python/analysis/angstrom_fit.py <run.csv> --mode PI --period 480 --cycles 5 --offsets <calibration.csv>
python3 python/analysis/angstrom_fit.py <run.csv> --compare --period 100 --cycles 3 --offsets <calibration.csv>
python3 python/analysis/angstrom_actuator.py <run.csv> --tamb 22.53  # feedforward curve, controller vs applied PWM
python3 python/analysis/plot_angstrom_run.py [<run.csv>] [--live]       # whole run, redrawn every 5 s with --live
```

Analysis (the modeling app; full walkthrough and results in
[`docs/module_notes/module_08_modeling_app.md`](docs/module_notes/module_08_modeling_app.md)):

```bash
# 1. per-sensor sine fits and the semi-infinite spatial fits (q, q', kappa, nu)
python3 python/analysis/angstrom_fit.py <run.csv> --mode PI --period <P> --cycles <N> --t-end <s> \
    --offsets data/module_08/calibration_rod_run_20261026_112627.csv [--mask <mask.csv>]
# 2. semi-infinite against finite-rod fits of the same amplitudes and phases
python3 python/analysis/angstrom_finite_fit.py data/module_08/angstrom_fit_<run>_PI_<P>s.csv ... --length-mm 281.9 --dx-mm 1
# 3. mean temperatures against the finite insulated-tip rod (mu = mL, m)
python3 python/analysis/angstrom_mean_profile.py data/module_08/angstrom_fit_<run>_PI_<P>s.csv ... [--exclude T2]
# 4. Stage 6: common systematic, characteristic lengths and the kappa, nu pair;
#    300 s theory, overlay and course-simulator comparison; T2 check
python3 python/analysis/part2_parameters.py --draws 2000 --seed 1
python3 python/analysis/part2_parameters.py --draws 2000 --seed 1 --weighting measurement
python3 python/analysis/characteristic_lengths.py
python3 python/analysis/stage6_300s.py
python3 python/analysis/stage6_300s_sim.py
python3 python/analysis/angstrom_noT2_check.py
# 5. S18.3 and S18.6 to S18.8 tracking numbers (notes: docs/module_notes/module_08_control_comparison.md)
python3 python/analysis/angstrom_tracking.py
```

Part II (k and h; final write-up in
[`docs/assessments/final_thermal_transport_analysis.md`](docs/assessments/final_thermal_transport_analysis.md)):

```bash
# 6. parameter table, k = kappa rho c, h = nu rho c A/P (same window weights as step 4,
#    Monte Carlo for the common position, L and D systematic; rho and c errors in quadrature)
python3 python/analysis/part2_parameters.py --draws 2000 --seed 1
# 7. rod model driven by the measured T1, against T2..T5 (no fitting)
python3 python/analysis/angstrom_model_compare.py <run.csv> --room <T> --window <P>:<t0>:<t1> [--mask <mask.csv>]
```

---

## C6: reproducing the final thermal-transport analysis

Final write-up: [`docs/assessments/final_thermal_transport_analysis.md`](docs/assessments/final_thermal_transport_analysis.md).
Its PDF, `docs/F1_Naidu_Cohen_writeup.pdf`, is built with
`python3 python/build_final_writeup_pdf.py --commit <frozen commit>`, which
writes that commit into the header and the footer of every page.

F1 slides: `docs/F1_Naidu_Cohen_slides.pptx` and `docs/F1_Naidu_Cohen_slides.pdf`
(11 slides, speaker notes on each), built with
`python/f1_slides/build_slides.sh <frozen commit>`. It runs
`node python/f1_slides/build_slides.js <frozen commit>` (needs the npm package
pptxgenjs), which puts the commit on the title slide and in every footer, then
exports the PDF with LibreOffice. In the sandbox it was built in, the export went
through the pptx skill's `soffice.py` wrapper (`PPTX_SKILL_DIR`); elsewhere the
script calls `soffice` directly. LibreOffice substitutes Caladea and Carlito for
Cambria and Calibri, so a PDF saved from PowerPoint will look slightly different.

**One command.** From the repository root of a fresh checkout:

```bash
python3 python/analysis/reproduce_c6.py
```

It reruns the whole Module 8 analysis from the raw run files, in order: the 14
per-window sine fits (calibration offsets and mask files applied in memory),
the 9 finite-rod fits, the 3 mean profiles, `part2_parameters.py` (2000 Monte
Carlo draws, seed 1, and the measurement-weighting check),
`characteristic_lengths.py`, the 8 model comparisons, the Stage 6 scripts, the
no-T2 check, the tracking tables and the A5 figures. It prints κ, ν, k, h and
the per-period table, lists the figures it wrote, and ends with the files that
differ from the committed version. On a fresh clone that list is empty; the run
takes about 2 minutes.

**Dependencies.** Python 3 with numpy, scipy and matplotlib (tested with Python
3.10.12, numpy 2.2.6, scipy 1.15.3, matplotlib 3.10.9). reportlab is needed
only to build the PDF; pyserial, PySide6 and pyqtgraph only for the live GUI.
`pip install -r requirements.txt` installs all of them.

**Hardware assumptions** (needed only to record new data, not to reproduce the
analysis): Arduino Uno running
[`arduino/module_08/angstrom_tec`](arduino/module_08/angstrom_tec/angstrom_tec.ino)
at 9600 baud; BTS7960 H-bridge with pin 9 to `RPWM`, pin 10 to `LPWM`, both
enables at 5 V, powered from the separate 12 V supply; TEC with a
liquid-cooled hot side under the rod base; 100 kΩ NTC thermistors (B = 4540 K)
as the lower leg of 100 kΩ dividers from 5 V, TEC thermistor on `A0` and rod
T1 to T5 on `A1` to `A5`; 6061-T6 rod standing vertically, D = 12.757 mm,
sensors 0, 25.4, 50.8, 76.2 and 101.6 mm from the first hole
([`sensor_map.csv`](data/module_08/sensor_map.csv),
[`rod_geometry.csv`](data/module_08/rod_geometry.csv)).

**Data format.** `python/angstrom_gui.py` saves every valid record unchanged to
`data/module_08/angstrom_live_YYYYMMDD_HHMMSS.csv` (Sammy's runs:
`data/module_08_sammy/sammy_angstrom_live_*.csv`), one record every 500 ms,
18 fields:

| Field | Meaning |
|---|---|
| `time_ms` | Arduino `millis()`, ms |
| `run_state` | 0 idle, 1 running, 2 running a schedule, 9 safety latched |
| `control_mode` | `OL`, `P` or `PI` |
| `step` | schedule step (0 outside a schedule) |
| `Ta_C`, `Tb_C`, `period_s` | setpoint mean and amplitude (°C), period (s) |
| `setpoint_C` | requested setpoint, °C (`nan` while idle) |
| `feedforward_pwm` | open-loop command (`nan` in P and PI) |
| `TEC_C`, `T1_C` to `T5_C` | thermistor temperatures, °C, raw (no calibration offsets) |
| `controller_pwm` | P or PI command before the cooling multiplier and the clamp (`nan` in OL) |
| `heating_to_cooling_ratio` | cooling multiplier r |
| `signed_pwm` | applied PWM, −255 to 255, + heats, − cools |

Each run also has `_events.txt` (every `#` line and command, with wall-clock
time), `_notes.csv` and `_meta.json`. Raw files are never edited: calibration
offsets (`data/module_08/calibration_rod_run_20261026_112627.csv`) and masks
(`*_mask.csv`) are applied in memory by the analysis.
`python3 python/angstrom_gui.py --check-file <run.csv>` reports valid,
malformed, duplicated and missing records for a saved file.

**Authoritative outputs.** `data/module_08/part2_parameters.txt` (κ, ν, k, h,
per window and combined, validity checks, convection estimate),
`data/module_08/part2_parameter_table.md`, `data/module_08/characteristic_lengths.txt`,
`data/module_08/model_compare_*.txt`, `data/module_08/angstrom_fit_*.txt` and
`angstrom_finite_*.txt`, and the figures in `docs/figures/module_08/`. The
retained windows and room temperatures are listed in
`python/analysis/angstrom_windows.py`.

**Sammy's scripts** (`python/analysis/sammy_*.py`) are an independent
cross-check of the Module 7 fin analysis. They are not part of this pipeline
and none of the reported numbers come from them.

---

## Verification performed

- Every value in the Module 1 and Module 2 result tables was measured on the
  bench rather than calculated and assumed.
- Both Module 2 sketches compile with `--warnings all` and produce no warnings
  from our own files.
- The Module 3 thermistor channel was checked against its expected
  room-temperature operating point, near mid scale, and confirmed by the sign
  of its response to warming.
- Both Python programs compile, and the line parser tolerates the additional
  bracketed diagnostics the manual sketches print.

## Open questions

- The B value of the thermistor embedded in the TEC plate, if it is a
  different part from the 100 kΩ breadboard sensor. Near 25 °C all candidate
  beta profiles agree to within half a degree, so the reading is usable while
  this is outstanding.
- How much of the Module 2 beta-model disagreement with the manufacturer's
  R/T table, about 0.5 °C at 15 °C and 35 °C, a Steinhart-Hart fit would
  remove.
- The TEC's thermal time constant, which sets how long a direction test must
  run before its sign is reliable. Not yet measured.
