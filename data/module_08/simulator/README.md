# Course simulator runs (Module 8)

Simulator: <https://sethfraden.github.io/Phys39F26-course/simulators/angstrom-six-sensor/>
(one-lump mode with `?s18=3`). Runs done 16 November in Chrome.

How the numbers were taken. Settings were typed into the simulator's own
inputs and applied with its **Apply / Reset** button. With the simulator
paused, time was advanced by calling its own `advance()` function (the same
code the **Run** button uses), which is faster than real time. The readout
values below are copied from the simulator's **Settled response** line and the
residual panel label ("Residual · Amplitude … · RMS …"). The time series were
read from the same simulator state that its **Save CSV** button writes (TEC
temperature, setpoint, PWM, T0 to T5) and saved here at reduced time
resolution. The plots in this folder are redrawn from those series; they are
not screenshots.

## A. S18.3 one-lump table (course settings)

Room and initial 22 °C, τ_th 80 s, χh 0.46 °C/PWM, ua 0, ub 50 counts.
Readout uses the last complete cycle after five time constants.

| Period (s) | χc (°C/PWM) | (1) Mean − room (°C) | (2) Amplitude (°C) | (3) Phase lag (°) | (4) Residual amplitude (°C) |
|---|---|---|---|---|---|
| 100 | 0.23 | 3.660 | 3.366 | 78.8 | 0.240 |
| 100 | 0.46 | 0.005 | 4.488 | 78.7 | 0.003 |
| 200 | 0.23 | 3.661 | 6.377 | 68.3 | 0.473 |
| 200 | 0.46 | 0.002 | 8.503 | 68.3 | 0.002 |
| 300 | 0.23 | 3.661 | 8.840 | 59.2 | 0.695 |
| 300 | 0.46 | 0.000 | 11.787 | 59.2 | 0.000 |

Equal-χ 300 s run, simulator's analytical summary line: settled amplitude
11.787 °C, normalized amplitude 0.5125, phase lag 1.0327 rad, time lag 49.31 s.
The numerical and dashed analytical traces agree to 0.001 °C from startup on
(`s183_A300_chic046_startup_numerical_vs_analytical.csv`).

Files: `s183_A300_chic023_settled_cycle.csv`, `s183_A300_chic046_settled_cycle.csv`
(one settled cycle, 900 to 1200 s: PWM, temperature, fitted sinusoid, residual,
every 6th of the 360 readout samples), plots
`sim_s183_300s_aligned_chic023_vs_046.png` (residual repeats twice per PWM cycle
when χh ≠ χc, zero when equal) and
`sim_s183_300s_equal_chi_startup_numerical_vs_analytical.png`.

## B. S18.4 one-lump, both 100 s drives (Sammy's measured values)

Room and initial 24.45 °C, τ 64.3 s, χh 0.4175, χc 0.1494 °C/PWM, period 100 s.

| 100 s drive | ua (PWM) | ub (PWM) | Mean (°C) | Fundamental amplitude (°C) | Phase lag (°) | Residual amplitude (°C) |
|---|---|---|---|---|---|---|
| Zero-centered | 0 | 50 | 28.717 | 3.405 | 76.1 | 0.347 |
| Positive-only | 38 | 36 | 40.312 | 3.611 | 76.1 | 0.002 |

Positive-only PWM stayed between 2 and 74 counts. Files:
`s184_B100_zero_centered_settled_cycle.csv`, `s184_B100_positive_only_settled_cycle.csv`,
plot `sim_s184_100s_zero_vs_positive.png`.

## C. S18.3 model check at 100 s (measured values, ua 0, ub 50)

Same run as the zero-centered row in B: mean − room 4.267 °C, amplitude 3.405 °C,
lag 76.1°, residual amplitude 0.347 °C (RMS 0.248 °C). For comparison, Sammy's
measured 100 s run (11 Nov, `data/module_08_sammy/s183_analysis_20261111_122227/s183_by_period.csv`):
mean shift 4.13 °C, amplitude 3.81 °C, lag 1.442 rad = 82.6°.
Full simulated trace 0 to 600 s every 5 s: `s183_C100_measured_params_trace.csv`.

## D. Stage 3 focused simulation, 100 s, P vs PI

Coupled TEC + rod model. Aluminum 6061, diameter 12.8 mm (slider step 0.1 mm,
12.757 not settable), length 280 mm (slider step 5 mm, our analysis length
281.9 mm), ambient 22 °C (fixed in the simulator, not settable). Setpoint
40 + 16 sin(2πt/100). The simulator's PID acts on rod-base sensor T0, output
in % of full drive, sample interval 0.1 s, D off. It has no cooling multiplier.

Gain conversion from our Arduino (counts on the TEC thermistor):
Kp = 12 counts/°C × 100/255 = **4.71 %/°C**; Ki = 0.2 counts/(°C s) × 100/255 =
**0.0784 %/(°C s)**.

Each run 2000 s; fit window 1700 to 2000 s (3 complete settled cycles), common
time fit a + B cos(ωt + φ) on T0 and the setpoint.

| Run | Kp (%/°C) | Ki (%/(°C s)) | Mean T0 (°C) | Mean error (°C) | Amplitude ratio | Phase lag (°) | RMS tracking error (°C) | PWM range (counts) | Saturation |
|---|---|---|---|---|---|---|---|---|---|
| P only | 4.71 | 0 | 36.52 | −3.48 | 0.736 | 15.7 | 5.30 | −28 to 108 | none |
| PI | 4.71 | 0.0784 | 40.00 | 0.00 | 0.794 | 19.0 | 4.06 | −22 to 121 | none |
| PI, Kp doubled | 9.42 | 0.0784 | 40.00 | 0.00 | 0.876 | 9.8 | 2.29 | −33 to 127 | none in window; 4 one-second samples at the limit during startup |

Integral action removes the 3.5 °C mean error but not the amplitude shortfall
or lag; doubling Kp (the one targeted change) raises the amplitude ratio from
0.79 to 0.88 and halves the lag. Files: `stage3_D100_P_only_kp4.71.csv`,
`stage3_D100_PI_kp4.71_ki0.0784.csv`, `stage3_D100_PI_kp9.42_ki0.0784.csv`
(t, setpoint, PWM, TEC plate, T0 every 2 s), plot `sim_stage3_100s_P_vs_PI.png`.

## E. 300 s, PI (Kp 4.71, Ki 0.0784), for the Stage 6 comparison

Same rod settings as D. Run 4200 s. Amplitudes and phases are the same to
0.001 °C from cycle 9 on; window 2700 to 4200 s (cycles 10 to 14).
T0: mean 40.00 °C, amplitude 14.04 °C (ratio 0.877), lag 12.1°, RMS tracking
error 2.63 °C; PWM −5 to 110 counts, no saturation.

The simulator's sensor positions are fixed fractions (0, 0.12, 0.28, 0.48, 0.72,
0.95) of the rod length and cannot be edited; with L = 280 mm they are 0, 33.6,
78.4, 134.4, 201.6 and 266 mm. The rod temperature at our positions (0, 25.4,
50.8, 76.2, 101.6 mm) was read with the simulator's own `rodTempAt()` function
and saved alongside.

| Channel | Mean (°C) | Amplitude (°C) | Phase φ (rad) |
|---|---|---|---|
| T0 sensor, 0 mm | 40.00 | 14.038 | −1.783 |
| rod, 0 mm | 40.00 | 14.051 | −1.741 |
| rod, 25.4 mm | 38.47 | 10.217 | −2.041 |
| rod, 50.8 mm | 37.13 | 7.426 | −2.339 |
| rod, 76.2 mm | 35.97 | 5.389 | −2.636 |
| rod, 101.6 mm | 34.98 | 3.893 | −2.932 |

(Fits by us on the saved series. The T0 sensor lags the rod node at 0 mm by
0.042 rad, about 2 s.) A spatial fit of these five points gives q = 12.62 1/m,
q′ = 11.72 1/m, so the simulator's aluminum has κ = 7.08 × 10⁻⁵ m²/s and
ν = 1.56 × 10⁻³ 1/s. File: `stage6_E300_PI_kp4.71_ki0.0784.csv` (every 10 s),
plot `sim_stage6_300s_PI.png`.

## What could not be matched

- Sensor positions, ambient temperature and the exact diameter are not settable.
- No CSV file was downloaded; the series were read from the simulator state
  and saved at reduced resolution (one-lump cycles every 6th readout sample,
  rod runs every 2 s or 10 s).
- Screenshots of the simulator canvas could not be saved into the repository,
  so the plots here are redrawn from the saved series.
