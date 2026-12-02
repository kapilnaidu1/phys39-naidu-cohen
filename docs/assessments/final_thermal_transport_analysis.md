# Thermal conductivity and side heat loss of a 6061-T6 rod by the Angstrom method

Kapil Naidu and Samuel Cohen, Phys 39 (Fall 2026), Module 8 Part II: final thermal-transport analysis
Repository: https://github.com/kapilnaidu1/phys39-naidu-cohen
Frozen commit: FROZEN_COMMIT
Reproduce every number and figure: `python3 python/analysis/reproduce_c6.py` (from the repository root, about 2 minutes)

## Summary

We drove the base of a vertical 6061-T6 rod with a sinusoidal temperature (periods 100 to 480 s) and recorded five thermistors along it. From the amplitude decay q and phase slope q′ of 13 settled windows on six days:

| Quantity | Result | Uncertainty (total) | Unit |
|---|---|---|---|
| Thermal diffusivity κ = ω/(2qq′) | 9.26 × 10⁻⁵ | 0.15 (0.05 stat, 0.14 common position, L and D) | m²/s |
| Side-loss rate ν = κ(q² − q′²) | 1.76 × 10⁻³ | 0.12 | 1/s |
| Conductivity k = κρc | 224 | 4 (fit and geometry 3.6, ρ and c 2.5) | W/(m K) |
| Heat-transfer coefficient h = νρcA/P | 13.6 | 0.9 (fit and geometry 0.92, ρ and c 0.15) | W/(m² K) |

- The values agree across periods and days (χ² 7.5 for κ and 7.2 for ν, 12 degrees of freedom).
- The rod equation with this one κ, ν pair, driven by the measured base temperature T1 and with nothing fitted, reproduces the oscillation at T3 to T5 within 3 % in amplitude and 0.07 rad in phase in all 13 windows.
- k is 34 % above the handbook value for 6061-T6 (167 W/(m K)), 13σ away. We have not found the cause. It is the main limit on the k result.
- h is 1.8 to 2.3 times the still-air estimate for natural convection plus radiation from a vertical rod (6.0 to 7.6 W/(m² K)). We attribute this to the radiator fans on the bench.

## 1. Question

What are the thermal conductivity k of the rod and the side heat-transfer coefficient h to the room air, and does the one-dimensional heat equation with those values reproduce the measured T(x, t)?

## 2. Apparatus: making a measured boundary condition

- **Rod.** 6061-T6 aluminium, vertical, D = 12.757 ± 0.006 mm (calipers, three readings), overall length 304.8 mm. The analysis length L = 281.9 ± 1.3 mm runs from the first sensor hole to the top. Thermistors T1 to T5 sit in holes at x = 0, 25.4, 50.8, 76.2 and 101.6 mm (±1 mm for T2 to T5; T1 defines x = 0).
- **Thermistors.** 100 kΩ NTC (TDK B57861S0104F040V24, B = 4540 K), each the lower leg of a divider with a 100 kΩ resistor from 5 V. The sketch averages 500 ADC readings per rod channel (1000 for the TEC thermistor), converts to resistance and then to temperature with the beta equation. Our common-bath run (26 Oct) gave offsets of −0.22 to +0.13 °C. We subtract them in the analysis and never change the raw files.
- **TEC and H-bridge.** The bottom of the rod is in thermal contact with the TEC plate, whose other side is liquid-cooled (radiator with two fans). The Arduino sends PWM on pin 9 or pin 10 to the RPWM or LPWM input of a BTS7960 H-bridge; which pin carries the PWM sets the current direction (heat or cool), and the other is held LOW.
- **PI control on the Arduino.** The sketch computes the setpoint 40 + 16 sin(2πt/τ) °C and the command u = Kp e + Ki ∫e dt on the TEC thermistor, with Kp = 12 PWM counts/°C and Ki = 0.2 counts/(°C s). Cooling commands are multiplied by r = 2.771, the ratio of the measured heating and cooling susceptibilities from Module 4, then the command is clamped to ±255. The integral stops growing while the output is saturated and the error would push it further (conditional integration). Safety latches stop the output at 56 °C on T1 or 65 °C on the TEC.
- **Python GUI.** Our GUI, `python/angstrom_gui.py`, sends settings and schedules, plots all six temperatures live, and saves every valid 18-field record (one every 500 ms) unchanged, with an events file, a notes file and a metadata file.

We do not use the setpoint or the TEC temperature as the boundary condition. Our boundary condition is the measured T1(t) at x = 0, in the rod above the TEC plate. We reference everything in the analysis to T1, so imperfect tracking of the setpoint does not bias κ or ν.

![Boundary control](../figures/module_08/a5_naidu_fig1_control.png)

**Figure 1.** Requested setpoint, measured TEC and T1 over three settled cycles, with the applied PWM. Feedforward alone (2 Nov, 100 s) reaches only 0.24 of the requested amplitude; P alone (Kp 12) reaches 0.76 with a −2.63 °C mean error; PI (Kp 12, Ki 0.2) removes the mean error and reaches 0.87, 0.94 and 0.97 of the amplitude at 100, 200 and 300 s. Under PI, T1 swings 0.18, 0.33 and 0.40 of the requested amplitude at those periods. Runs and windows: 2 Nov 778.9 to 1078.9 s, 1290.9 to 1590.9 s, 2325.9 to 2625.9 s; 16 Nov 1042.7 to 1642.7 s; 4 Nov 1787.2 to 2687.2 s (`data/module_08/a5_naidu_figures.txt`).

## 3. Model

We start from an energy balance on a slice of length dx: the change in stored energy equals the net conducted heat (Fourier's law, q = −k ∂T/∂x) minus the heat lost from the side (Newton cooling, h P dx θ). With θ = T − T∞:

ρcA ∂θ/∂t = kA ∂²θ/∂x² − hPθ, so ∂θ/∂t = κ ∂²θ/∂x² − νθ, with κ = k/(ρc) and ν = hP/(ρcA).

For a periodic base, θ(0, t) = B₀ cos ωt, we try θ = Re[B₀ e^(−sx) e^(iωt)]. Substituting gives iω = κs² − ν, so s² = (ν + iω)/κ. Writing s = q + iq′:

q² − q′² = ν/κ and 2qq′ = ω/κ, so κ = ω/(2qq′) and ν = κ(q² − q′²).

On a semi-infinite rod the amplitude falls as e^(−qx) and the phase lags by q′x. Then k = κρc and h = νρcA/P = νρcR/2.

Units: ω/(qq′) is s⁻¹/m⁻² = m²/s. ν = κ(q² − q′²) is m²/s · m⁻² = s⁻¹. κρc is m²/s · kg/m³ · J/(kg K) = W/(m K). νρcR is s⁻¹ · kg/m³ · J/(kg K) · m = W/(m² K).

The rod is not long enough to be semi-infinite at long periods (section 9), so our primary fit uses a finite rod with an insulated top, θ(x)/θ(0) = cosh(s(L − x))/cosh(sL), fitted jointly to ln B and to the unwrapped phase of T1 to T5.

## 4. Data and settled windows

Each window is a settled stretch of one of our PI runs. Settled means every sensor's amplitude stays within 3 % and its phase within 0.05 rad of the previous cycle, with no steady trend; we keep at least 5 such cycles where the run allows. The window list is in `python/analysis/angstrom_windows.py`.

| Window | Run file | Cycles kept | Room T∞ (°C) |
|---|---|---|---|
| 2 Nov 100 s | `angstrom_live_20261102_094506` | 5 | 22.53 |
| 2 Nov 480 s | same | 5 | 22.53 |
| 4 Nov 180 s | `angstrom_live_20261104_092527` | 5 | 27.10 |
| 4 Nov 240 s | same | 5 | 27.10 |
| 4 Nov 300 s | `angstrom_live_20261104_110306` | 6 | 27.10 |
| 10 Nov 100 s | `sammy_angstrom_live_20261110_164057` | 3 (below the minimum, flagged) | 24.28 |
| 10 Nov 240 s | same | 6 | 24.28 |
| 10 Nov 480 s | same | 3 (below the minimum, flagged) | 24.28 |
| 11 Nov 480 s | `angstrom_live_20261111_094735` | 6 | 24.37 |
| 16 Nov 100 s | `sammy_angstrom_live_20261116_090538` | 6 (cycles 7 to 12) | 22.24 |
| 16 Nov 480 s | same | 7 (cycles 2 to 8) | 22.24 |
| 16 Nov 200 s | `sammy_angstrom_live_20261116_111935` | 6 (cycles 2 to 7) | 22.77 |
| 18 Nov 400 s | `sammy_angstrom_live_20261118_104629` | 5 (cycles 4 to 8, T3 burst masked) | 22.70 |

The raw files are in `data/module_08/` and `data/module_08_sammy/`. We mask bad stretches in memory with mask files and leave the raw files untouched: on 10 Nov, lead handling before the run (T3 to T5) and two stretches where T5 read 1 to 4 °C above the T3/T4 prediction; on 18 Nov, a 22 s burst on T3. We use the 480 s runs in place of the course page's 500 s period.

Three judgement calls:

- **18 Nov 400 s.** T5 steps −3.9 % and +3.1 % between cycles 5, 6 and 7 (about 0.09 °C), so strictly only cycles 2 to 5 pass. The other 5-cycle choices give κ = 9.45 ± 0.23 (cycles 2 to 6) and 9.42 ± 0.24 (3 to 7) against 9.29 ± 0.25 (4 to 8, used), all within one error bar. The run's note says 24.9 °C room, but the rod was still cooling from that morning's aborted attempts (0.06 to 0.27 °C/min), so we use the 09:30 baseline of the same room, 22.70 °C. T∞ matters only for the mean profile (m = 3.91 1/m with 22.70 °C, 4.53 with 24.9 °C).
- **16 Nov 100 s.** Settings were re-sent at 1032 s, disturbing cycles 5 and 6. From cycle 8 to 9 T5's amplitude rose 3.4 % (0.018 °C on 0.53 °C); strictly cycles 9 to 12 pass.
- **17 Nov 400 s.** We keep it only as a cross-check (κ = 9.05 ± 0.17) because cycle 6 drops 3 to 4 % on T2 to T4.

## 5. From temperatures to q and q′

- **Per-sensor fit.** We fit each channel over the whole window with `angstrom_fit.py`: T = a + B cos(ωt + φ), plus a linear drift and the 2nd and 3rd harmonics. The errors come from the cycle-to-cycle scatter of B and φ.
- **Phase convention.** We define the lag of sensor i behind T1 as φ₁ − φᵢ and unwrap it from T1 outward, adding 2π whenever it would jump. Example, 4 Nov 300 s: φ(T1) = −2.103 rad and φ(T5) = +3.138 rad; the raw difference, about −5.24 rad, becomes 1.043 rad after adding 2π, which continues the steady increase from T4 (0.771 rad). The largest lag in any window is 1.86 rad (T5 at 100 s), well under 2π, so there is no ambiguity.
- **Spatial fit.** We fit ln(Bᵢ/B₁) and the lag jointly with the finite-rod form with s = q + iq′ (`angstrom_finite_fit.py`, the same code inside `part2_parameters.py`). Each point carries its cycle-to-cycle error plus the 1 mm position error of T2 to T5 in quadrature. We scale the parameter errors up by √(χ²/dof) when that exceeds 1.

![Spatial fits](../figures/module_08/a5_naidu_fig3_spatial.png)

**Figure 2.** Left and centre: ln(B/B₁) and the unwrapped phase lag behind T1 against position, one window per period (16 Nov 100, 200 and 480 s; 4 Nov 300 s; 18 Nov 400 s). The lines are the finite-rod prediction from our single κ, ν pair; we did not fit each period separately. Right: κ from each of the 13 windows against period, with the combined value (band: total and statistical error). The cross is the 17 Nov cross-check.

| Window | Cycles | q (1/m) | q′ (1/m) | κ (10⁻⁵ m²/s), stat / total | ν (10⁻³ 1/s) | k (W/(m K)) | h (W/(m² K)) | χ²/dof |
|---|---|---|---|---|---|---|---|---|
| 2 Nov 100 s | 5 | 18.55 ± 0.29 | 17.39 ± 0.31 | 9.74, 0.23 / 0.27 | 4.05 ± 1.48 | 236 | 31.2 ± 11.4 | 25.3/6 |
| 10 Nov 100 s | 3 | 18.75 ± 0.23 | 18.06 ± 0.22 | 9.28, 0.16 / 0.21 | 2.36 ± 1.08 | 224 | 18.2 ± 8.3 | 14.3/6 |
| 16 Nov 100 s | 6 | 18.76 ± 0.24 | 18.21 ± 0.23 | 9.20, 0.16 / 0.21 | 1.84 ± 1.11 | 222 | 14.2 ± 8.6 | 17.3/6 |
| 4 Nov 180 s | 5 | 14.13 ± 0.23 | 13.44 ± 0.20 | 9.19, 0.20 / 0.24 | 1.73 ± 0.77 | 222 | 13.4 ± 6.0 | 11.5/6 |
| 16 Nov 200 s | 6 | 13.34 ± 0.16 | 12.87 ± 0.15 | 9.15, 0.15 / 0.20 | 1.12 ± 0.52 | 221 | 8.6 ± 4.0 | 13.0/6 |
| 4 Nov 240 s | 5 | 12.30 ± 0.15 | 11.37 ± 0.15 | 9.36, 0.17 / 0.22 | 2.06 ± 0.47 | 226 | 15.9 ± 3.6 | 12.2/6 |
| 10 Nov 240 s | 6 | 12.39 ± 0.14 | 11.60 ± 0.12 | 9.10, 0.14 / 0.19 | 1.72 ± 0.41 | 220 | 13.3 ± 3.2 | 11.2/6 |
| 4 Nov 300 s | 6 | 10.94 ± 0.12 | 10.27 ± 0.12 | 9.33, 0.15 / 0.21 | 1.32 ± 0.35 | 226 | 10.2 ± 2.7 | 11.8/6 |
| 18 Nov 400 s | 5 | 9.70 ± 0.19 | 8.72 ± 0.16 | 9.29, 0.25 / 0.29 | 1.68 ± 0.43 | 225 | 12.9 ± 3.3 | 16.2/6 |
| 2 Nov 480 s | 5 | 9.02 ± 0.18 | 7.72 ± 0.13 | 9.40, 0.24 / 0.29 | 2.04 ± 0.36 | 227 | 15.7 ± 2.8 | 11.1/6 |
| 10 Nov 480 s | 3 | 9.05 ± 0.11 | 7.85 ± 0.13 | 9.22, 0.19 / 0.25 | 1.86 ± 0.27 | 223 | 14.4 ± 2.1 | 9.6/6 |
| 11 Nov 480 s | 6 | 9.05 ± 0.26 | 7.80 ± 0.19 | 9.27, 0.35 / 0.38 | 1.96 ± 0.52 | 224 | 15.1 ± 4.0 | 32.9/6 |
| 16 Nov 480 s | 7 | 9.02 ± 0.13 | 7.90 ± 0.11 | 9.19, 0.18 / 0.24 | 1.74 ± 0.26 | 222 | 13.4 ± 2.0 | 14.4/6 |

Per-window finite-rod results (`data/module_08/part2_parameters.txt`). ν is poorly fixed at 100 to 200 s because there q ≈ q′ and ν comes from a small difference.

## 6. Parameter table and uncertainty method

- **Statistical error.** Each window's fit error as above; the combined value is the weighted mean over windows.
- **Common systematic (Monte Carlo, 2000 draws, seed 1).** In each draw we shift T2 to T5 by independent 1 mm (sd) errors, L by 1.3 mm and D by 0.006 mm, the same for every window (same holes on every day), refit all 13 windows and repeat the weighted mean. The spread of the draws is the systematic. A common stretch of the spacing by a factor f scales q and q′ by 1/f, so κ ∝ f² while ν is unchanged; that is why the systematic is 0.14 on κ and essentially zero on ν.
- **ρ and c.** Neither source gives an uncertainty, so we assign ±0.5 % to ρ (both sources give 2.70 g/cm³; covers composition and thermal expansion) and ±1 % to c (sources give 896 and 897 J/(kg K); c of aluminium rises about 0.05 %/K, and the rod runs about 8 K above 25 °C on average). We add these in quadrature to k and h after the Monte Carlo; κ and ν do not depend on them.
- **Method check.** Weighting the points by cycle-to-cycle errors only (`--weighting measurement`) gives κ = 9.17 and ν = 1.90, 0.9 % lower in κ, inside the common systematic. With those weights χ² per window is 36 to 590 for 6 dof, so the scatter of the points is not cycle noise; the 1 mm position error accounts for it.

| Quantity | Value | Uncertainty | Unit | Source |
|---|---|---|---|---|
| Forcing periods | 100, 180, 200, 240, 300, 400, 480 | exact (Arduino clock) | s | run files, `angstrom_tec.ino` |
| ω = 2π/period | 0.0628, 0.0349, 0.0314, 0.0262, 0.0209, 0.0157, 0.0131 | exact | rad/s | from the period |
| Sensor positions T1 to T5 | 0, 25.4, 50.8, 76.2, 101.6 | T1 0 (defines x = 0); T2 to T5 ±1 each | mm | tape 28 Oct, calipers 10 and 18 Nov; `sensor_map.csv` |
| Diameter D | 12.757 | 0.006 | mm | calipers, 3 readings; `rod_geometry.csv` |
| Radius R = D/2 | 6.378 | 0.003 | mm | from D |
| Area A = πR² | 127.82 | 0.12 | mm² | from D |
| Perimeter P = πD | 40.08 | 0.02 | mm | from D |
| A/P = R/2 | 3.1892 | 0.0015 | mm | from D |
| Analysis length L | 281.9 | 1.3 | mm | ruler; `rod_geometry.csv` |
| q, q′ per window | section 5 table | stat | 1/m | finite-rod fits |
| κ, 13 windows | 9.26 × 10⁻⁵ | 0.05 stat, 0.15 total (χ² 7.5/12) | m²/s | derived |
| ν, 13 windows | 1.76 × 10⁻³ | 0.12 stat, 0.12 total (χ² 7.2/12) | 1/s | derived |
| ρ (6061-T6) | 2700 | ±0.5 % (14), assigned | kg/m³ | ASM data sheet [1]: 2.7 g/cc; Lienhard Table A.1 [9]: 2700; Wikipedia [2]: 2.70 g/cm³ |
| c (6061-T6) | 896 | ±1 % (9), assigned | J/(kg K) | ASM [1]: 0.896 J/(g °C); Lienhard Table A.1 [9]: 896; Wikipedia [2]: 897 J/(kg K) |
| k = κρc | 224 | 1 stat, 3.6 with geometry, 4.3 with ρ and c | W/(m K) | derived |
| h = νρcA/P | 13.6 | 0.9 stat, 0.92 with geometry, 0.93 with ρ and c | W/(m² K) | derived |
| k, 6061-T6 literature | 167 typical at 77 °F (ASM) and at 20 °C (Lienhard, 166 at 0 °C to 172 at 100 °C); 151 to 202 over 6061 tempers | | W/(m K) | ASM [1]; Lienhard Table A.1 [9]; Wikipedia [2] |
| k, pure aluminium | 237 at 20 °C | | W/(m K) | Lienhard Table A.1 [9]; Engineering ToolBox [3] |

Our code writes the same table to `data/module_08/part2_parameter_table.md`.

## 7. k and h: frequency consistency and comparisons

| Period | κ (10⁻⁵ m²/s) | k (W/(m K)) | h (W/(m² K)) |
|---|---|---|---|
| 100 s (3 windows) | 9.34 ± 0.10 | 226 ± 2 | 19.5 ± 5.3 |
| 180 s | 9.19 ± 0.20 | 222 ± 5 | 13.4 ± 6.0 |
| 200 s | 9.15 ± 0.15 | 221 ± 4 | 8.6 ± 4.0 |
| 240 s (2) | 9.21 ± 0.11 | 223 ± 3 | 14.4 ± 2.4 |
| 300 s | 9.33 ± 0.15 | 226 ± 4 | 10.2 ± 2.7 |
| 400 s | 9.29 ± 0.25 | 225 ± 6 | 12.9 ± 3.3 |
| 480 s (4) | 9.25 ± 0.11 | 224 ± 3 | 14.4 ± 1.2 |
| all 13 | 9.26 ± 0.15 | 224 ± 4 | 13.6 ± 0.9 |
| 11 with ≥ 5 cycles | 9.26 ± 0.15 | 224 ± 4 | 13.4 ± 1.0 |

Per-period errors are statistical; the combined rows are total.

- **Frequency consistency.** κ and h agree across seven periods and six days (χ² 7.5 and 7.2 for 12 dof). The period furthest from the mean is 100 s, +0.8σ (`characteristic_lengths.txt`). A model failure that scales with frequency, such as a sensor time lag or a frequency-dependent h, would show up here as a trend of κ with period; there is none at this precision.
- **k against the literature.** k = 224 ± 4 W/(m K) is 34 % above the ASM typical value for 6061-T6 (167), 13σ away; 5.0σ above the top of the range for all 6061 tempers (202); and 3.0σ below pure aluminium (237). We did not adjust anything to reduce this. We go through the possible causes in section 10; none of them explains it.
- **h against natural convection and radiation.** The rod is vertical, so the relevant length is its height. We take air properties at 30 °C (film temperature) from Çengel and Cimbala, Table A-9 [4], and estimate the surface excess from the mean T1 excess over room, 8.9 to 13.0 K across the windows, times the rod-average factor tanh(mL)/(mL) = 0.684, giving 6.1 to 8.9 K.
  - With H = 282 mm, Gr_H = 1.7 × 10⁷ to 2.5 × 10⁷ (laminar). A vertical cylinder can be treated as a plate only if D/H ≥ 35/Gr_H^(1/4) [6]; here D/H = 0.045 against 0.50 to 0.54, so the rod is thin and curvature raises h.
  - Churchill and Chu vertical plate [5]: h = 3.06 to 3.41 W/(m² K). Popiel, Wojtkowiak and Bober slender-cylinder factor [6]: ×1.49 to ×1.53, giving 4.68 to 5.07 W/(m² K) (4.66 to 5.04 with the whole 305 mm rod).
  - For laminar natural convection h ∝ ΔT^(1/4), so a small oscillation about the mean sees d(hΔT)/dΔT = 1.25h: 5.8 to 6.3 W/(m² K).
  - Linearised radiation, 4εσT³ = 6.32ε W/(m² K) at 303 K. We did not measure the emissivity; for aluminium surfaces from unoxidized to heavily oxidized, ε = 0.02 to 0.20 [7], adding 0.13 to 1.26.
  - Expected total for the oscillation: 6.0 to 7.6 W/(m² K). Measured: 13.6 ± 0.9, 1.8 to 2.3 times larger. The liquid-cooling radiator on our bench has two fans next to the TEC, and air moving past the rod raises h above the still-air value; a warm plume rising from the TEC stage would do the same. We therefore treat the measured h as a property of this apparatus rather than of still air.
- **Steady against periodic heat loss.** The decay of the mean temperature gives an independent m² = ν/κ.

| Source | m (1/m) | m² (1/m²) |
|---|---|---|
| Module 7 stationary fin, full-length profile | 4.117 ± 0.07 | 16.9 ± 0.6 |
| Module 8 mean profile, cosh fit without T2, weighted over 13 windows (error scaled for χ² 91/12; per window 3.79 to 5.09) | 4.32 ± 0.07 | 18.7 |
| Angstrom √(ν/κ), chosen pair | 4.37 ± 0.15 | 19.1 ± 1.3 |

The heat loss seen by the oscillation (ν = 1.76 × 10⁻³ s⁻¹) and by the Module 8 mean profile (κm² = 1.73 × 10⁻³ s⁻¹) agree, 0.3σ apart. Module 7's profile is 1.5σ below the pair; we took it on a different day with a different sensor map spanning the whole rod.

![Characteristic lengths](../figures/module_08/characteristic_lengths.png)

**Figure 3.** Characteristic lengths against period. Points: 1/q (amplitude e-folding), 1/q′ (one radian of phase) and 1/m (mean decay) fitted in each window (open symbols: fewer than 5 settled cycles). Lines and bands: the same lengths from the single κ, ν pair. 1/q and 1/q′ grow roughly as √τ; 1/m = √(κ/ν) = 229 mm does not depend on period.

## 8. Model against data

We solve the rod equation by Crank-Nicolson with `python/analysis/angstrom_model_compare.py` (dx = 1 mm, dt = 0.5 s, insulated top), holding κ = 9.26 × 10⁻⁵ m²/s and ν = 1.76 × 10⁻³ s⁻¹ fixed. We drive it with the measured T1(t) over the whole run and start it from the measured profile. We fit nothing here, so this tests the shared κ, ν against all 13 windows at once.

| Window | Amplitude ratio meas/model, T3 to T5 | Phase meas − model (rad) | Mean residual (°C) |
|---|---|---|---|
| 2 Nov 100 s | 0.99 to 1.02 | +0.04 to +0.07 | +0.03 to +0.35 |
| 10 Nov 100 s | 0.98 to 1.00 | −0.01 to +0.03 | −0.16 to −0.07 |
| 16 Nov 100 s | 0.97 to 1.00 | −0.04 to +0.02 | +0.02 to +0.06 |
| 4 Nov 180 s | 0.98 to 1.00 | −0.01 to +0.01 | −0.01 to +0.14 |
| 16 Nov 200 s | 0.97 to 1.00 | −0.02 to 0.00 | −0.18 to −0.10 |
| 4 Nov 240 s | 0.99 to 1.01 | 0.00 to +0.01 | +0.07 to +0.19 |
| 10 Nov 240 s | 0.98 to 1.00 | −0.02 to 0.00 | −0.18 to −0.11 |
| 4 Nov 300 s | 1.01 | −0.01 to 0.00 | +0.34 to +0.52 |
| 18 Nov 400 s | 0.99 to 1.01 | −0.01 to +0.01 | +0.35 to +0.49 |
| 2 Nov 480 s | 0.99 to 1.01 | +0.01 | +0.21 to +0.31 |
| 10 Nov 480 s | 0.99 to 1.00 | −0.01 to 0.00 | −0.02 to +0.07 |
| 11 Nov 480 s | 0.99 to 1.01 | 0.00 to +0.01 | +0.14 to +0.25 |
| 16 Nov 480 s | 0.99 to 1.00 | −0.01 to 0.00 | −0.01 to +0.03 |

- **The model reproduces the oscillation** within 3 % in amplitude and 0.07 rad in phase (0.03 rad except the 100 s windows of 2 and 16 Nov), on six days and seven periods.
- **The mean is close but not exact.** At T3 to T5 the measured mean is −0.18 to +0.52 °C from the model. The largest offsets are on 4 Nov at 300 s and 18 Nov at 400 s, both days where we took T∞ from an earlier baseline while the rod was still warm, so T∞ itself is uncertain there.
- **T2 is high on every day.** Its amplitude is 2 to 6 % above the model, its phase leads by 0.01 to 0.09 rad and its mean is +0.08 to +1.21 °C high. That looks like T2 sensing closer to T1 than 25.4 mm, or being better coupled than the others. It carries most of each window's χ². Refitting without T2 changes κ by −0.8 to +0.3 % per window and −0.2 % overall (`angstrom_noT2_check.txt`), so it does not drive the result.

![Measured against modelled, 480 s](../figures/module_08/model_compare_sammy_angstrom_live_20261116_090538_480s.png)

**Figure 4.** 16 Nov, 480 s window (2273.1 to 5633.1 s): measured T1 to T5 (solid) and the model driven by T1 (dashed), with residuals below. T3 to T5 stay within about ±0.15 °C except a slow drift at the end; T2 shows the periodic 0.3 °C residual described above. Every window has the same plot in `docs/figures/module_08/model_compare_*.png`.

**Matched 300 s comparison with the course simulator.** On 4 Nov at 300 s (cycles 2 to 7) the analytic finite-rod prediction driven by T1 matches the measured amplitudes at T3 to T5 within 1.3 % and the lags within 0.02 rad (`stage6_300s.txt`). We ran the course TEC-rod simulator with the same PI gains converted to its units (Kp 4.71 %/°C, Ki 0.0784 %/(°C s)). It controls its rod-base sensor directly, so its x = 0 amplitude is 14.05 °C against our measured T1 of 6.46 °C. The difference comes from control and sensor placement rather than heat transport: our controlled sensor is in the TEC plate and the rod base lags it by 26 s. Its built-in rod gives an unweighted semi-infinite κ of 7.08 × 10⁻⁵ m²/s against 8.98 × 10⁻⁵ from our data with the same fit, so we treat it as an independent comparison rather than a consistency check (`stage6_300s_sim.txt`).

![Matched 300 s comparison](../figures/module_08/a5_naidu_fig4_matched.png)

**Figure 5.** 300 s, two cycles aligned on the requested setpoint: measured temperatures (blue), the analytic finite-rod theory driven by the measured T1 (dashed), and the course simulator (red). Run `angstrom_live_20261104_110306`, 887.2 to 2687.2 s; simulator file `data/module_08/simulator/stage6_E300_PI_kp4.71_ki0.0784.csv`, 2700 to 4200 s.

## 9. Validity checks with the final parameters

- **mL.** m = √(ν/κ) = 4.37 ± 0.15 1/m, so mL = 1.23 ± 0.04 (1.16 with the Module 7 m). The rod is not long compared with 1/m.
- **Finite length.** At T5 the semi-infinite and finite-rod forms differ by |cosh(s(L − x))/cosh(sL) − e^(−sx)| / |cosh(s(L − x))/cosh(sL)|: 0.13, 0.64, 0.86, 1.26, 2.08, 3.24 and 4.07 % at 100, 180, 200, 240, 300, 400 and 480 s. For the mean profile (s = m) it is 10.1 %. With the chosen pair at 300 s, |H_finite/H_semi − 1| grows along the rod: 0.20, 0.52, 1.06 and 1.93 % at T2 to T5 (`stage6_300s.txt`). The reflected wave from the top is smaller than the direct wave by about e^(−2q(L − x)), so the error is largest at the sensor nearest the top and at the longest period. This is why we use the finite-rod fit as our primary fit.
- **Transverse Biot number.** With A/P as the transverse length [8], Bi = h(A/P)/k = hR/(2k) = (ν/κ)R²/4 = 1.9 × 10⁻⁴. Temperature differences across a cross-section are about Bi times the surface-to-air difference, a few millikelvin here, so one temperature per cross-section is a good approximation and a thermistor in a hole reads the slice temperature.
- **Conclusion.** The one-dimensional finite-rod model holds for T1 to T5 at all seven periods.

## 10. Systematic errors

1. **Sensor positions (κ, k).** A common spacing error f scales κ as f² and leaves ν unchanged. We include the 1 mm position errors in the Monte Carlo (0.14 on κ, the largest assigned contribution to k). A spacing that is really shorter than 25.4 mm would make κ too high; explaining the 34 % excess would need about 22 mm, but our caliper readings on 10 and 18 Nov give 25.4 mm.
2. **Thermal contact and effective sensor position.** A thermistor that reads as if it sat closer to T1 (as T2 does) gives too large an amplitude and too small a lag, which lowers q and q′ and raises κ. A sensor that responds more slowly than the others adds lag and lowers κ. A lag common to all sensors cancels because everything is measured relative to T1. T2 moves κ by only −0.2 % overall.
3. **Material properties (k, h).** We use handbook values of ρ and c for 6061-T6 at room temperature and assign them ±0.5 % and ±1 %. If the rod is not 6061-T6, k changes directly; a higher-conductivity alloy would raise k, and we have not verified the alloy. c rises with temperature, so the rod's warmer mean makes k slightly too low, not too high.
4. **Room temperature and drift.** T∞ enters only the mean profile and the convection estimate, not q and q′. A 0.1 °C error in T∞ moves the mean-profile m by 0.02 to 0.04 1/m.
5. **Non-uniform side loss.** Air from the radiator fans and a plume from the TEC stage would make h vary along the rod. ν is then an average over the sensor span, and the measured mean is warmer than the model (section 8).
6. **Finite length and the top boundary.** Our fits assume an insulated top. The real top loses some heat, which only matters at 480 s, where the whole finite-length correction is 4 % at T5.
7. **Base waveform.** The second harmonic of T1 is 0.7 to 2.3 % of the fundamental. We fit the fundamental only, and the model uses the measured T1 directly, so the comparison is not biased.
8. **Too few settled cycles.** Two windows have 3 cycles. Dropping them leaves κ at 9.26 and changes h from 13.6 to 13.4 (section 7).
9. **Phase unwrapping.** We unwrap the lags from T1 outward and they never exceed 1.86 rad, so no 2π error is possible.

## 11. Credibility, limits and next step

The diffusivity and loss rate are internally consistent: one κ, ν pair describes every window and reproduces the measured oscillation with no fitting, and the oscillation and the mean profile give the same heat loss. We trust h for this bench, but it is higher than still air because of airflow. The k value is precise (2 %) but disagrees with the 6061-T6 handbook value by 34 %, and none of the checked systematics explains it. We therefore trust our h result more than our k result.

The next measurement we would make is a repeat run with T2 to T5 moved to different holes (or a second set of holes at a different spacing) on the same day. If κ stays at 9.26, the sensor geometry is not the cause, and we would check the rod's material next (for example by weighing it to test ρ). We would also repeat a run with the radiator fans shielded from the rod to test the airflow explanation of h.

## 12. Reproduction

From a fresh checkout of the frozen commit:

```
python3 python/analysis/reproduce_c6.py
```

It reruns, in order, the per-window sine fits (with masks and calibration offsets), the finite-rod fits, the mean profiles, `part2_parameters.py` (Monte Carlo, 2000 draws, seed 1), `characteristic_lengths.py`, the eight model comparisons, the Stage 6 scripts, the no-T2 check, the tracking tables and the A5 figures. It prints κ, ν, k, h and the per-period table, lists the 46 figures it wrote, and reports any output that differs from the committed files. We tested it on a fresh clone and no file differed. Requirements: Python 3 with numpy, scipy and matplotlib (tested with Python 3.10.12, numpy 2.2.6, scipy 1.15.3, matplotlib 3.10.9). Authoritative outputs: `data/module_08/part2_parameters.txt`, `part2_parameter_table.md`, `characteristic_lengths.txt`, `model_compare_*.txt` and `docs/figures/module_08/`. Sammy's scripts (`python/analysis/sammy_*.py`) are a separate, independent cross-check and are not part of this pipeline.

## 13. AI assistance

We built the setup, ran every bench session and took all the data ourselves, including the calibration bath and the caliper measurements of the rod. We used Claude (Anthropic) as a coding and writing assistant for the analysis scripts, the Monte Carlo, the reproduce script and drafts of this write-up. We decided what the write-up reports and how, including the window choices and judgement calls in section 4 and how we present the k discrepancy, and we reviewed and revised the drafts ourselves. We checked each formula against the course pages and each result against our raw data. Every number here is printed by a script in the repository, and Sammy's separate scripts give an independent cross-check.

## References

1. ASM Material Data Sheet, Aluminum 6061-T6 (MatWeb, asm.matweb.com, ma6061t6; Aluminum Association typical values).
2. Wikipedia, "6061 aluminium alloy", physical properties (accessed 29 Nov 2026).
3. Engineering ToolBox, "Aluminum: Thermophysical Properties".
4. Y. A. Çengel and J. M. Cimbala, *Fluid Mechanics: Fundamentals and Applications*, Table A-9, properties of air at 1 atm.
5. S. W. Churchill and H. H. S. Chu, "Correlating equations for laminar and turbulent free convection from a vertical plate", Int. J. Heat Mass Transfer 18, 1323 (1975).
6. C. O. Popiel, J. Wojtkowiak and K. Bober, "Laminar free convective heat transfer from isothermal vertical slender cylinder", Exp. Therm. Fluid Sci. 32, 607 (2007); correlation, its validity range and the plate criterion D/L ≥ 35/Gr_L^(1/4) as given in the ht library documentation (ht.conv_free_immersed).
7. Engineering ToolBox, "Aluminum: Radiation Heat Emissivity".
8. J. H. Lienhard IV and J. H. Lienhard V, *A Heat Transfer Textbook* (course copy, version 6), Section 4.5 (fin equation) and Eq. 4.27 (transverse Biot number with length A/P).
9. J. H. Lienhard IV and J. H. Lienhard V, *A Heat Transfer Textbook*, 4th ed. (2012), Appendix A, Table A.1, properties of metallic solids at 20 °C: 6061-T6 ρ 2700 kg/m³, c 896 J/(kg K), k 167 W/(m K); pure aluminium k 237 W/(m K).
