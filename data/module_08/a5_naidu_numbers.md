# A5 numbers (Naidu), Module 8

Every number below is copied from a generated file in this repository; the
source is named with each block. Offsets from
`calibration_rod_run_20261026_112627.csv` are applied in every fit (TEC +0.0605,
T1 +0.0564, T2 −0.2211, T3 +0.0655, T4 −0.0347, T5 +0.1338 °C subtracted).
Rod: L = 281.9 ± 1.3 mm (T1 hole to tip), D = 12.757 ± 0.006 mm, sensors at
x = 0, 25.4, 50.8, 76.2, 101.6 mm (± 1 mm for T2 to T5). Setpoint 40 + 16 cos ωt °C
in every PI run.

Figures: `docs/figures/module_08/a5_naidu_fig1_control.png` to
`a5_naidu_fig4_matched.png`, made by `python3 python/analysis/a5_naidu_figures.py`
(numbers drawn on them: `data/module_08/a5_naidu_figures.txt`).

## 1. Boundary control (Fig 1)

Source: `data/module_08/angstrom_tracking.txt`. Common time fit
T = a + B cos(ωt + φ); lag = TEC behind the setpoint.

| Mode, period | Run file, window (s) | Cycles | Mean TEC (°C) | B_TEC/Tb | Lag (s) | RMS error (°C) | PWM range | T1 B/Tb |
|---|---|---|---|---|---|---|---|---|
| Feedforward, 100 s | `module_08/angstrom_live_20261102_094506.csv`, 778.9 to 1078.9 | 3 | 39.02 | 0.236 | 22.6 | 11.27 | 3 to 67 | 0.049 |
| P, Kp 12, 100 s | same file, 1290.9 to 1590.9 | 3 | 37.37 | 0.764 | 8.8 | 6.56 | −195 to 134 | 0.155 |
| PI, Kp 12, Ki 0.2, 100 s | same file, 2125.9 to 2625.9 | 5 | 39.94 | 0.868 | 9.9 | 6.63 | −217 to 156 | 0.179 |
| PI, 200 s | `module_08_sammy/sammy_angstrom_live_20261116_111935.csv`, 442.7 to 1642.7 | 6 | 39.95 | 0.939 | 11.7 | 4.07 | −106 to 120 | 0.329 |
| PI, 300 s | `module_08/angstrom_live_20261104_110306.csv`, 887.2 to 2687.2 | 6 | 39.94 | 0.970 | 12.0 | 2.81 | −95 to 88 | 0.403 |
| PI, 400 s | `module_08_sammy/sammy_angstrom_live_20261118_104629.csv`, 2326.4 to 4326.4 | 5 | 39.94 | 0.988 | 12.8 | 2.26 | −55 to 94 | 0.390 |
| PI, 480 s | `module_08_sammy/sammy_angstrom_live_20261116_090538.csv`, 2273.1 to 5633.1 | 7 | 39.94 | 0.992 | 12.7 | 1.88 | −34 to 92 | 0.478 |
| Trial Kp 20, Ki 0.2, 100 s | `module_08_sammy/sammy_angstrom_live_20261118_122006_phase1_pi_kp_20_ki_0_2_100s.csv`, 626.6 to 1126.6 | 5 | 40.07 | 0.927 | 6.9 | 4.76 | −255 to 179 | 0.204 |
| Trial Kp 12, Ki 0.5, 100 s | `..._phase2_pi_kp_12_ki_0_5_100s.csv`, 1633.2 to 2133.2 | 5 | 40.95 | 1.029 | 10.9 | 7.79 | −255 to 203 | 0.227 |

Fig 1 draws the last 3 cycles of the first five rows (PI 100 s 2325.9 to
2625.9 s, PI 200 s 1042.7 to 1642.7 s, PI 300 s 1787.2 to 2687.2 s).

- Mean error: feedforward −0.98 °C, P −2.63 °C (droop), PI −0.05 to −0.06 °C.
- The Kp 20 trial tracks better (B/Tb 0.93, lag 6.9 s) but hit the ±255 clamp
  in 12 of 919 records in the window; the Ki 0.5 trial overshoots (B/Tb 1.03,
  mean +0.95 °C) and also clamps. Selected pair stays Kp 12, Ki 0.2.
- Feedforward command: 34.86 + 31.96 sin ωt counts, against the page formula
  34.85 + 31.92 (χh 0.50127 °C per count, room 22.53 °C).

Raw PWM (same file):

- S18.3 zero-centred, u = 50 sin ωt, Sammy 11 Nov
  (`sammy_angstrom_live_20261111_122227.csv`): TEC amplitude 3.811, 6.602,
  10.876 °C at 100, 200, 500 s; lag behind PWM 82.8°, 64.1°, 39.5°; mean
  above room 4.37, 4.55, 4.52 °C (room 24.21 °C).
- S18.4 positive-only, u = 38 + 36 sin ωt, 100 s, Sammy 16 Nov
  (`sammy_angstrom_live_20261116_111935_phase2_raw100s.csv`, 1748.4 to
  2548.4 s, 8 cycles): TEC mean 39.38 °C, fundamental 3.994 °C, lag 81.3°,
  residual amplitude 0.239 °C, 2nd harmonic / fundamental 0.0022.
  Course simulator, same command: fundamental 3.61 °C, mean 40.31 °C
  (`data/module_08/simulator/README.md`).

## 2. Diffusivity, heat loss and derived quantities

Sources: `data/module_08/characteristic_lengths.txt`,
`data/module_08/part2_parameters.txt` (finite insulated-tip fits, 1 mm
position error on T2 to T5, Monte Carlo 2000 draws, seed 1).

| Quantity | Value | Note |
|---|---|---|
| κ | (9.26 ± 0.05 stat ± 0.14 common) × 10⁻⁵ m²/s = 9.26 ± 0.15 | 13 windows, χ² 7.5 for 12 |
| κ, 11 windows with ≥ 5 cycles | 9.26 ± 0.06 stat | |
| ν | (1.76 ± 0.12) × 10⁻³ s⁻¹ | χ² 7.2 for 12 |
| k = κρc | 224 ± 1 stat, ± 4 total W/(m K) | ρ 2700 kg/m³, c 896 J/(kg K) |
| k / handbook 167 | 1.341 (+34 %), 15σ above the 166 to 172 range | |
| h = νρcR/2 | 13.6 ± 0.9 W/(m² K) | R = 6.3785 mm |
| m = √(ν/κ) | 4.37 ± 0.15 m⁻¹, 1/m = 229 mm | |
| m from mean profiles | 4.32 ± 0.07 m⁻¹ (χ² 91 for 12, error scaled; sd 0.33), 1/m = 231 mm | without T2 |
| κm² from mean profiles | 1.73 × 10⁻³ s⁻¹, +0.3σ from ν | |
| Module 7 m | 4.117 ± 0.07 m⁻¹, 1/m = 243 mm; 1.5σ from the pair | |
| mL | 1.232 ± 0.042 | |
| Transverse Biot (ν/κ)R²/4 | 1.94 × 10⁻⁴ | per window 1.2 to 4.2 × 10⁻⁴ |
| Weighting check | measurement-only weights give κ 9.171, ν 1.895 (0.9 % lower κ) | `part2_parameters_measurement.txt` |

By period (weighted over days):

| Period | Windows | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | k (W/(m K)) | κ − mean |
|---|---|---|---|---|---|
| 100 s | 3 | 9.34 ± 0.10 | 2.52 ± 0.69 | 226 ± 2 | +0.8σ |
| 180 s | 1 | 9.19 ± 0.20 | 1.73 ± 0.77 | 222 ± 5 | −0.3σ |
| 200 s | 1 | 9.15 ± 0.15 | 1.12 ± 0.52 | 221 ± 4 | −0.7σ |
| 240 s | 2 | 9.21 ± 0.11 | 1.87 ± 0.31 | 223 ± 3 | −0.5σ |
| 300 s | 1 | 9.33 ± 0.15 | 1.32 ± 0.35 | 226 ± 4 | +0.4σ |
| 400 s | 1 | 9.29 ± 0.25 | 1.68 ± 0.43 | 225 ± 6 | +0.1σ |
| 480 s | 4 | 9.25 ± 0.11 | 1.86 ± 0.16 | 224 ± 3 | −0.1σ |

Per window (finite-rod fit): `characteristic_lengths.txt` Step 2 and
`part2_parameters.txt`. The 17 Nov 400 s run is a cross-check only
(κ 9.05 ± 0.17, `angstrom_finite_sammy_angstrom_live_20261117_162612.txt`).

## 3. Characteristic lengths (Fig 2)

Source: `characteristic_lengths.txt` ("Curves at the chosen pair") and
`characteristic_lengths.csv` (fitted points).

| Period | 1/q (mm) | 1/q′ (mm) | 1/m (mm) | qL | q′L | Ω = ω/ν |
|---|---|---|---|---|---|---|
| 100 s | 53.5 | 55.0 | 229 | 5.27 | 5.12 | 35.6 |
| 200 s | 74.6 | 79.0 | 229 | 3.78 | 3.57 | 17.8 |
| 300 s | 90.1 | 98.1 | 229 | 3.13 | 2.87 | 11.9 |
| 400 s | 102.6 | 114.8 | 229 | 2.75 | 2.46 | 8.9 |
| 500 s | 113.2 | 130.2 | 229 | 2.49 | 2.17 | 7.1 |

Measured 1/q runs from 53.3 mm (100 s) to 110.9 mm (480 s); 1/q′ from 54.9 to
129.5 mm. 1/q < 1/q′ < 1/m at every period. Finite-length effect at T5: 0.13 %
(100 s), 0.86 % (200 s), 2.08 % (300 s), 3.24 % (400 s), 4.07 % (480 s).

## 4. Spatial decay at each production period (Fig 3)

Sources: `angstrom_fit_*.txt` (T5 rows) and `a5_naidu_figures.txt`; prediction
from the chosen pair, finite insulated tip.

| Period | Run file, window (s) | Cycles | B5/B1 measured | predicted | T5 lag behind T1 (rad) | predicted |
|---|---|---|---|---|---|---|
| 100 s | `sammy_angstrom_live_20261116_090538.csv`, 1192.7 to 1792.7 | 6 | 0.146 | 0.150 | 1.856 | 1.846 |
| 200 s | `sammy_angstrom_live_20261116_111935.csv`, 442.7 to 1642.7 | 6 | 0.256 | 0.256 | 1.304 | 1.279 |
| 300 s | `angstrom_live_20261104_110306.csv`, 887.2 to 2687.2 | 6 | 0.321 | 0.318 | 1.043 | 1.028 |
| 400 s | `sammy_angstrom_live_20261118_104629.csv`, 2326.4 to 4326.4, T3 mask | 5 | 0.359 | 0.360 | 0.902 | 0.889 |
| 480 s | `sammy_angstrom_live_20261116_090538.csv`, 2273.1 to 5633.1 | 7 | 0.382 | 0.387 | 0.824 | 0.817 |

Fig 3 right panel: finite-rod κ of all 13 windows (`characteristic_lengths.csv`)
with the combined value.

## 5. Matched 300 s comparison (Fig 4)

Sources: `stage6_300s.txt` (theory), `stage6_300s_sim.txt` (simulator),
`a5_naidu_figures.txt`. Measured: `angstrom_live_20261104_110306.csv`,
887.2 to 2687.2 s (cycles 2 to 7), room 27.10 °C. Simulator:
`simulator/stage6_E300_PI_kp4.71_ki0.0784.csv`, 2700 to 4200 s (cycles 10 to
14), its built-in aluminium values. Lag = behind the requested setpoint.

| Sensor | x (mm) | B measured (°C) | B theory | B simulator | lag measured (s) | theory | simulator |
|---|---|---|---|---|---|---|---|
| T1 | 0.0 | 6.46 | 6.46 | 14.05 | 38.4 | 38.4 | 8.1 |
| T2 | 25.4 | 5.03 | 4.87 | 10.22 | 49.8 | 50.7 | 22.4 |
| T3 | 50.8 | 3.72 | 3.67 | 7.43 | 63.0 | 62.9 | 36.6 |
| T4 | 76.2 | 2.78 | 2.75 | 5.39 | 75.3 | 75.1 | 50.8 |
| T5 | 101.6 | 2.08 | 2.06 | 3.89 | 88.4 | 87.5 | 64.9 |

- Theory (driven by the measured T1, nothing fitted) matches T3 to T5 within
  0.8 to 1.3 % in amplitude and 0.02 rad in phase; T2 is 3.3 % high and
  0.018 rad early. Means sit +0.19 to +0.49 °C above the model.
- The simulator's rod base swings 0.88 of Tb, 8 s behind the setpoint; our T1
  swings 0.40 of Tb, 38 s behind. Its semi-infinite κ over the sensor span is
  7.08 × 10⁻⁵ m²/s against 8.98 × 10⁻⁵ from ours (same unweighted fit).

## 6. Judgement calls to state in A5

- 480 s runs stand in for 500 s (the page changed after the runs).
- 18 Nov room temperature: 22.70 °C (09:30 baseline), not the 24.9 °C note; the
  rod was still cooling. Mean-profile m is 3.91 with 22.70 and 4.53 with 24.9.
- 16 Nov 200 s room temperature: idle mean 22.77 °C (no note; rod cooling
  0.05 °C/min). The run had no hold, so its mean-profile m (5.09) is the weakest.
- 400 s window: cycles 4 to 8 with a 22 s burst on T3 masked; strictly 4
  cycles pass. Other 5-cycle choices give κ 9.45 and 9.42 against 9.29.
  Leaving the window out does not change the combined κ (9.26).
- 16 Nov 100 s: cycles 7 to 12 (settings re-sent in cycle 5); one T5 step of
  +3.4 % is just outside the 3 % rule.
- κ is 34 % above the handbook value at every period; the cause is not found
  (`docs/assessments/final_thermal_transport_analysis.md`, systematics).
