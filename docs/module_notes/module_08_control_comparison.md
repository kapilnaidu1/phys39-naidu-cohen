# Module 8, S18.3 and S18.5 to S18.8: boundary control

Naidu / Cohen. Numbers from `python3 python/analysis/angstrom_tracking.py`
(output `data/module_08/angstrom_tracking.txt` and `.csv`). Every fit is the
course's common time fit T = a + B cos(ωt + φ) on a settled window, fundamental
only, no drift term; lag = φ_reference − φ_response. TEC and T1 have the
calibration offsets applied. Requested drive in every controller run:
T_set = 40 + 16 sin(2πt/τ) °C.

Units: Kp in PWM counts per °C, Ki in PWM counts per (°C s). The controller
updates once per record; the measured record interval is 0.54 s in every run
(nominal 500 ms).

## S18.3 zero-centred raw PWM (Sammy, 11 Nov)

Run `data/module_08_sammy/sammy_angstrom_live_20261111_122227.csv`, u = 50 sin ωt,
no feedback. Windows are Sammy's settled cycles. Room = mean of T1 to T5 over his
idle baseline = 24.21 °C. Ours is the common fit refitted on the raw TEC channel;
his is from `s183_analysis_20261111_122227/s183_by_period.csv` (3-harmonic fit with
drift, mean measured from the TEC's own idle reading of 24.45 °C).

| Period (s) | Cycles | (1) Mean minus room (°C) | (2) Amplitude (°C) | (3) Phase lag behind PWM (°) | Residual amplitude (°C) | Sammy: mean − TEC idle, amplitude, lag |
|---|---|---|---|---|---|---|
| 100 | 3 | 4.43 | 3.81 | 82.8 | 0.43 | 4.13, 3.81, 82.6 |
| 200 | 3 | 4.61 | 6.60 | 64.1 | 0.76 | 4.31, 6.60, 64.2 |
| 500 | 2 | 4.58 | 10.88 | 39.5 | 1.55 | 4.28, 10.88, 39.5 |

The page asks for 300 s; Sammy ran 500 s. The one-lump model fitted to this run
puts 300 s between 200 and 500 s on the same smooth curves
(`docs/figures/module_08/s183_300s_vs_500s.png`, `module_08_gap_analysis.md`).
The mean-minus-room column depends on the reference: 4.4 to 4.6 °C against the
rod mean, 4.1 to 4.3 °C against the TEC's own idle reading (the TEC read 0.24 °C
above the rod sensors before anything was switched on, 0.18 °C after its
offset).

Answers. Holding the PWM amplitude fixed did not give a fixed temperature
amplitude: 3.8, 6.6 and 10.9 °C at 100, 200 and 500 s, because the plate is a
low-pass filter (one-lump τ = 64.3 s from Sammy's fit). The lag behind the PWM
falls from 83° to 40° as the period grows, for the same reason. The mean rose
about 4.5 °C above room although the PWM averaged zero, and the residual (mostly
a second harmonic) grows with the period: heating is stronger than cooling
(fitted χh 0.417, χc 0.149 °C per count), so the |sin| part of the forcing
adds a mean and even harmonics.

Course one-lump simulator (room 22 °C, τ_th 80 s, χh 0.46, ub 50; section A of
`data/module_08/simulator/README.md`): with χc = 0.23 the mean rises 3.66 °C
and the residual is 0.24, 0.47 and 0.70 °C at 100, 200 and 300 s; with χc = χh
= 0.46 the mean shift and residual vanish (0.000 to 0.005 °C) and the amplitude
is the boxed χ ub/√(1 + (ωτ)²) (4.49, 8.50, 11.79 °C). So the mean shift and
the second harmonic come from χh ≠ χc, and the period dependence of amplitude
and lag from the plate's time constant. With Sammy's fitted χh, χc and τ the
simulator gives 3.41 °C and 76° at 100 s against the measured 3.81 °C and 83°
(section C).

## S18.5 and S18.6 feedforward at 100 s (2 Nov)

Run `data/module_08/angstrom_live_20261102_094506.csv`, OL mode, last 3 complete
cycles before the switch to P (778.9 to 1078.9 s). Room 22.53 °C.

The 2 Nov open-loop command was built the way the earlier page asked, by
inverting the Module 4 steady-state curve. The whole setpoint is above room, so
only the heating branch was used, and that branch is almost a straight line.
The logged command equals the new S18.5 formula
u = ua + ub sin ωt with ua = (Ta − T_room)/χh = 34.85 and ub = Tb/χh = 31.92
(χh = 0.50127 °C per count) to within 0.08 counts (rms 0.04 counts). So this
run is the S18.6 trial as the page now defines it.

| 100 s case | ua (PWM) | ub (PWM) | Mean TEC (°C) | Amplitude (°C) | Phase lag behind setpoint (°) |
|---|---|---|---|---|---|
| S18.5 steady-state prediction | 34.85 | 31.92 | 40.00 | 16.0 | 0 |
| S18.6 measured | 34.86 (fitted from the logged command) | 31.96 | 39.02 | 3.78 | 81.3 |

The calibration predicts the mean well (−0.98 °C) but not the swing: 24 % of
the requested amplitude and 81° late. A first-order plate with τ ≈ 64 s gives
1/√(1 + (ωτ)²) = 0.24 and arctan(ωτ) = 76° at 100 s, so the steady-state
calibration is right and the shortfall is the plate's time response. T1 swung
0.78 °C (B_T1/Tb = 0.049), 127° behind the setpoint.

## S18.7 trial log

Our numerical tolerances (stated before comparing): |mean error| < 1 °C,
amplitude ratio 0.9 to 1.1, lag behind the setpoint < 15°.

| Period (s) | Trial | Kp | Ki | Interval (s) | Mean TEC (°C) | Amplitude ratio | Phase lag (°) | RMS error (°C) | PWM saturation | Run and notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 100 | P only | 12 | 0 | 0.54 | 37.37 | 0.764 | 31.7 | 6.56 | 14 records at −255 at 1080 to 1087 s, just after the switch from OL; none in the window | 2 Nov `094506`, 1290.9 to 1590.9 s (3 cycles). Fails mean and amplitude. |
| 100 | Initial PI | 12 (same) | 0.2 | 0.54 | 39.94 | 0.868 | 35.7 | 6.63 | none (−217 to 156) | 2 Nov `094506`, 2125.9 to 2625.9 s (5 cycles). Selected (kept after the trials). Meets mean only. |
| 100 | PI tuning trial 1 | 20 | 0.2 | 0.54 | 40.07 | 0.927 | 24.9 | 4.76 | 12 of 919 records at ±255 in the window, 13 more at the start of the step | 18 Nov Sammy `122006` (phase 1), cycles 3 to 7, 626.6 to 1126.6 s. Meets mean and amplitude; misses lag. Best tracking at 100 s, but touches the clamp. |
| 100 | PI tuning trial 2 | 12 | 0.5 | 0.54 | 40.95 | 1.029 | 39.3 | 7.79 | 13 of 917 records at ±255 in the window | 18 Nov Sammy `122006` (phase 2), cycles 3 to 7, 1633.2 to 2133.2 s. Meets mean (just) and amplitude; lag worse. |
| 100 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.862 | 35.6 | 6.60 | none (−225 to 152) | 10 Nov Sammy, 6309.8 to 6609.8 s (3 cycles). Same as 2 Nov. |
| 100 | PI repeat | 12 | 0.2 | 0.54 | 39.89 | 0.853 | 37.5 | 6.92 | none (−221 to 164) | 16 Nov Sammy `090538`, 1192.7 to 1792.7 s (6 cycles). Same as 2 Nov. |
| 180 | PI, same gains | 12 | 0.2 | 0.54 | 39.95 | 0.928 | 22.2 | 4.28 | none | 4 Nov `092527`, 3437 to 4337 s. Fails lag. |
| 200 | PI with the 100 s gains | 12 | 0.2 | 0.54 | 39.95 | 0.939 | 21.1 | 4.07 | none (−106 to 120) | 16 Nov Sammy `111935`, 442.7 to 1642.7 s (6 cycles). Meets mean and amplitude; misses lag by 6°. Not retuned. |
| 240 | PI, same gains | 12 | 0.2 | 0.54 | 39.94 | 0.954 | 17.4 | 3.38 | none | 4 Nov `092527`, 1877 to 3077 s. Fails lag by 2°. |
| 240 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.957 | 17.2 | 3.34 | none | 10 Nov Sammy, 4469.4 to 5909.4 s. |
| 300 | PI with the selected gains | 12 | 0.2 | 0.54 | 39.94 | 0.970 | 14.4 | 2.81 | none | 4 Nov `110306`, 887.2 to 2687.2 s (6 cycles). Meets all three. No retuning needed. |
| 400 | PI, same gains | 12 | 0.2 | 0.54 | 39.94 | 0.988 | 11.5 | 2.26 | none | 18 Nov Sammy `104629`, 2326.4 to 4326.4 s (5 cycles). Meets all three. (17 Nov repeat, cross-check: 0.985, 11.3°.) |
| 480 | PI, same gains | 12 | 0.2 | 0.54 | 39.95 | 0.991 | 9.1 | 1.79 | none | 2 Nov `094506`, 3107.2 to 5507.2 s. Meets all three. |
| 480 | PI repeat | 12 | 0.2 | 0.54 | 39.92 | 0.992 | 9.0 | 1.78 | none | 10 Nov Sammy, 2788.9 to 4228.9 s. |
| 480 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.992 | 9.3 | 1.82 | none | 11 Nov `094735`, 1133.8 to 4013.8 s. |
| 480 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.992 | 9.5 | 1.88 | none | 16 Nov Sammy `090538`, 2273.1 to 5633.1 s (7 cycles). |

The TEC lag in seconds is nearly the same at every period (about 10 s at
100 s, 11 to 13 s at 180 to 480 s), so in degrees it shrinks as the period
grows. That is why the same gains pass at 300, 400 and 480 s and fail the lag
tolerance at 100 to 240 s.

Gains. Kp 12, Ki 0.2 were set from the Module 6 plate model before S18 and used
for every rod run at every period. The two 18 Nov trials at 100 s test the
page's tuning step: raising Kp to 20 brings the amplitude into tolerance (0.93)
and cuts the lag from 36° to 25° and the RMS error from 6.6 to 4.8 °C, but the
command now reaches the ±255 clamp for about 1 % of the records each cycle;
raising Ki to 0.5 instead overshoots the amplitude (1.03), leaves a +0.95 °C
mean error and makes the lag worse (39°). Kp 20, Ki 0.2 is the better tracker
at 100 s by our tolerances, but it still misses the lag tolerance and touches
the clamp, so the selected pair stays Kp 12, Ki 0.2 at every period (the one
all rod runs used). No further retuning was done. At 200 and 300 s the 100 s
gains were kept: 200 s misses the lag tolerance, 300 s meets all three. The rod runs keep Kp 12, Ki 0.2 throughout; the Angstrom fits use the
measured T1, so the gains change the size of the T1 swing but not q and q′.

## S18.8 comparison at 100 s

Waveform shape, raw PWM:

| 100 s waveform-shape trial | Run | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|
| Zero-centred PWM (S18.3) | `sammy_angstrom_live_20261111_122227`, 461.7 to 761.7 s | 3.81 | 0.43 |
| Positive-only PWM (S18.4), ua 38, ub 36 | Sammy 16 Nov `111935` (phase 2), 1748.4 to 2548.4 s (cycles 2 to 9) | 3.99 | 0.24 |

Tracking, same requested setpoint (40 ± 16 °C, 100 s):

| 100 s tracking trial | Run | Mean error (°C) | Fitted / requested amplitude | Phase lag behind setpoint (°) | RMS tracking error (°C) |
|---|---|---|---|---|---|
| Feedforward (S18.6) | 2 Nov `094506`, 778.9 to 1078.9 s | −0.98 | 0.236 | 81.3 | 11.27 |
| P only (S18.7) | 2 Nov `094506`, 1290.9 to 1590.9 s | −2.63 | 0.764 | 31.7 | 6.56 |
| Selected PI (S18.7) | 2 Nov `094506`, 2125.9 to 2625.9 s | −0.06 | 0.868 | 35.7 | 6.63 |

Residual amplitudes of the TEC in the tracking trials: 0.14 °C (feedforward),
0.18 °C (P), 0.27 °C (PI). At 200, 300 and 400 s see the trial log above.

Course six-sensor simulator, same comparison at 100 s with our gains converted
to its units (section D of `data/module_08/simulator/README.md`; its PID acts
on the rod-base sensor and has no cooling multiplier): P only 0.74 amplitude
ratio, −3.48 °C mean error, 16° lag; PI 0.79, 0.00 °C, 19°; PI with Kp doubled
0.88, 0.00 °C, 10°. Like the bench, integral action removes the mean error but
not the amplitude and lag shortfall, and more Kp is what helps.

Course one-lump simulator, same drives with Sammy's fitted χh, χc and τ
(section B of `data/module_08/simulator/README.md`): zero-centred 3.41 °C
fundamental, 0.35 °C residual; positive-only 3.61 °C fundamental, 0.002 °C
residual.

**Did sinusoidal PWM produce a sinusoidal TEC temperature?** Not with PWM
swinging through zero: at 100 s the fundamental is 3.81 °C, the residual 0.43 °C
(11 % of it), mostly a second harmonic (B2/B1 0.10), and the mean sits 4.4 °C
above room. Both come from the unequal heating and cooling responses. Staying
on the heating branch fixes the shape: the positive-only trial (PWM 2 to 74
counts) has B2/B1 = 0.002 and a residual of 0.24 °C, 6 % of its 3.99 °C
fundamental; that residual is the thermistor noise and a slow drift, not a
harmonic (the second harmonic is 0.009 °C). The simulator agrees: the residual
drops from 0.35 to 0.002 °C when the PWM stops changing sign. The measured
fundamental is 11 % above the simulator's (3.99 against 3.61 °C) and the mean
39.38 °C against 40.31 °C predicted, so the one-lump χh fitted to the
zero-centred run is a little off on the heating branch alone.

**How closely did the TEC follow the request?** Feedforward got the mean right
(−0.98 °C) but only 24 % of the amplitude and 81° of lag: the plate's ~64 s
time constant filters a 100 s drive, and an open-loop command cannot make up
for it. P-only raised the amplitude to 76 % and cut the lag to 32°, but left a
2.6 °C droop: holding the mean needs about 35 counts, and P only delivers that
with an error of 35/12 ≈ 2.9 °C. PI's integral removed the droop (−0.06 °C) and
raised the amplitude to 87 %, with 36° of lag at 100 s. At 100 s PI still misses
our amplitude and lag tolerances. The cooling command already reached −217 of
−255 counts (negative commands are multiplied by r = 2.771), so more gain hits
the clamp: the 18 Nov trial with Kp 20 met the amplitude tolerance (0.93) and
cut the lag to 25°, at the cost of about 1 % of records at ±255. With Kp 12,
Ki 0.2 PI meets all three tolerances at 300, 400 and 480 s. For the Angstrom analysis the boundary is the
measured T1, not the setpoint, so this tracking shortfall changes the size of
the T1 swing (B_T1/Tb 0.18 to 0.23 at 100 s, 0.40 at 300 s) but not the fitted q and q′.
