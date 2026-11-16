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
adds a mean and even harmonics. The course one-lump simulator table (6 runs) is
being filled separately, in `data/module_08/simulator/`.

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
| 100 | Initial PI | 12 (same) | 0.2 | 0.54 | 39.94 | 0.868 | 35.7 | 6.63 | none (−217 to 156) | 2 Nov `094506`, 2125.9 to 2625.9 s (5 cycles). Selected. Meets mean only. |
| 100 | PI tuning trial | | | | | | | | | Not run. One gain pair was used in every run. |
| 100 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.862 | 35.6 | 6.60 | none (−225 to 152) | 10 Nov Sammy, 6309.8 to 6609.8 s (3 cycles). Same as 2 Nov. |
| 180 | PI, same gains | 12 | 0.2 | 0.54 | 39.95 | 0.928 | 22.2 | 4.28 | none | 4 Nov `092527`, 3437 to 4337 s. Fails lag. |
| 200 | PI with the 100 s gains | | | | | | | | | Pending (16 Nov run). |
| 240 | PI, same gains | 12 | 0.2 | 0.54 | 39.94 | 0.954 | 17.4 | 3.38 | none | 4 Nov `092527`, 1877 to 3077 s. Fails lag by 2°. |
| 240 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.957 | 17.2 | 3.34 | none | 10 Nov Sammy, 4469.4 to 5909.4 s. |
| 300 | PI with the selected gains | 12 | 0.2 | 0.54 | 39.94 | 0.970 | 14.4 | 2.81 | none | 4 Nov `110306`, 887.2 to 2687.2 s (6 cycles). Meets all three. No retuning needed. |
| 480 | PI, same gains | 12 | 0.2 | 0.54 | 39.95 | 0.991 | 9.1 | 1.79 | none | 2 Nov `094506`, 3107.2 to 5507.2 s. Meets all three. |
| 480 | PI repeat | 12 | 0.2 | 0.54 | 39.92 | 0.992 | 9.0 | 1.78 | none | 10 Nov Sammy, 2788.9 to 4228.9 s. |
| 480 | PI repeat | 12 | 0.2 | 0.54 | 39.94 | 0.992 | 9.3 | 1.82 | none | 11 Nov `094735`, 1133.8 to 4013.8 s. |

The TEC lag in seconds is nearly the same at every period (9.9 s at 100 s,
11 to 12.4 s at 180 to 480 s), so in degrees it shrinks as the period grows.
That is why the same gains pass at 300 and 480 s and fail the lag tolerance at
100 to 240 s.

## S18.8 comparison at 100 s

Waveform shape, raw PWM:

| 100 s waveform-shape trial | Run | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|
| Zero-centred PWM (S18.3) | `sammy_angstrom_live_20261111_122227`, 461.7 to 761.7 s | 3.81 | 0.43 |
| Positive-only PWM (S18.4) | pending (16 Nov run) | | |

Tracking, same requested setpoint (40 ± 16 °C, 100 s):

| 100 s tracking trial | Run | Mean error (°C) | Fitted / requested amplitude | Phase lag behind setpoint (°) | RMS tracking error (°C) |
|---|---|---|---|---|---|
| Feedforward (S18.6) | 2 Nov `094506`, 778.9 to 1078.9 s | −0.98 | 0.236 | 81.3 | 11.27 |
| P only (S18.7) | 2 Nov `094506`, 1290.9 to 1590.9 s | −2.63 | 0.764 | 31.7 | 6.56 |
| Selected PI (S18.7) | 2 Nov `094506`, 2125.9 to 2625.9 s | −0.06 | 0.868 | 35.7 | 6.63 |

Residual amplitudes of the TEC in the tracking trials: 0.14 °C (feedforward),
0.18 °C (P), 0.27 °C (PI). At 200 and 300 s see the trial log above.

**Did sinusoidal PWM produce a sinusoidal TEC temperature?** Nearly, but not
cleanly. With PWM swinging through zero the fundamental at 100 s is 3.81 °C and
the residual 0.43 °C, 11 % of it, mostly a second harmonic, and the mean sits
4.4 °C above room. Both come from the unequal heating and cooling responses.
The positive-only trial, which stays on the heating branch, is still to be run;
the one-lump model predicts the second harmonic disappears there.

**How closely did the TEC follow the request?** Feedforward got the mean right
(−0.98 °C) but only 24 % of the amplitude and 81° of lag: the plate's ~64 s
time constant filters a 100 s drive, and an open-loop command cannot make up
for it. P-only raised the amplitude to 76 % and cut the lag to 32°, but left a
2.6 °C droop: holding the mean needs about 35 counts, and P only delivers that
with an error of 35/12 ≈ 2.9 °C. PI's integral removed the droop (−0.06 °C) and
raised the amplitude to 87 %, with 36° of lag at 100 s. At 100 s PI still misses
our amplitude and lag tolerances. We did not retune: the cooling command already
reached −217 of −255 counts (negative commands are multiplied by r = 2.771), so
more gain would hit the clamp. With the same gains PI meets all three
tolerances at 300 and 480 s. For the Angstrom analysis the boundary is the
measured T1, not the setpoint, so this tracking shortfall changes the size of
the T1 swing (B_T1/Tb 0.18 at 100 s, 0.40 at 300 s) but not the fitted q and q′.
