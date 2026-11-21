# Module 8 modeling app (formative checkpoint)

Naidu / Cohen. The app is three scripts in `python/analysis/` run in order on
a raw GUI file. Nothing in `data/` is ever edited: calibration offsets, masks
and fitting windows are applied in memory and every output file starts with
the exact command that made it.

## Input

A GUI file `angstrom_live_YYYYMMDD_HHMMSS.csv` (Sammy's copy:
`sammy_angstrom_live_...csv`, same columns), one record about every 0.5 s:

```text
time_ms,run_state,control_mode,step,Ta_C,Tb_C,period_s,setpoint_C,feedforward_pwm,TEC_C,T1_C,T2_C,T3_C,T4_C,T5_C,controller_pwm,heating_to_cooling_ratio,signed_pwm
```

Also used: `data/module_08/sensor_map.csv` (T1 to T5 at 0, 25.4, 50.8, 76.2,
101.6 mm, ±1 mm; T1 defines x = 0), `data/module_08/calibration_rod_run_20261026_112627.csv`
(common-bath offsets) and, for the 10 Nov run, Sammy's mask
`data/module_08_sammy/sammy_angstrom_live_20261110_164057_mask.csv`.

## Sequence of fits

1. **Per-sensor sine fits** (`angstrom_fit.py`). For one period, take N complete
   cycles ending at `--t-end` and fit every channel to
   T = a + B cos(ωt + φ) + drift. Errors of a, B and φ come from fitting each
   cycle on its own (sd/√N). The cycle-by-cycle table is the settling test.
2. **Spatial fits** (same script). ln B against x gives q, unwrapped φ against x
   gives q′; κ = ω/(2qq′), ν = κ(q² − q′²).
3. **Finite rod** (`angstrom_finite_fit.py`). Same B and φ fitted jointly with
   cosh(s(L − x))/cosh(sL), s = q + iq′, L = 281.9 mm. Compared with the
   semi-infinite result, this is the finite-length check.
4. **Mean profile** (`angstrom_mean_profile.py`). The a_i against
   (a0 − T∞) cosh(μ(1 − ξ))/cosh(μ), ξ = x/L, gives μ = mL and m = μ/L, compared
   with Module 7 (4.117 ± 0.07 m⁻¹) and with √(q² − q′²).

Settling rule (fixed in A5 before the fits): a period is settled from the first
cycle after which every rod sensor's B stays within 3 % and φ within 0.05 rad
of the previous cycle, with no steady trend. Keep at least 5 settled cycles.

## Commands

```bash
OFF=data/module_08/calibration_rod_run_20261026_112627.csv
python3 python/analysis/angstrom_fit.py data/module_08/angstrom_live_20261102_094506.csv --mode PI --period 100 --cycles 5 --offsets $OFF
python3 python/analysis/angstrom_fit.py data/module_08/angstrom_live_20261102_094506.csv --mode PI --period 480 --cycles 5 --t-end 5507.21 --offsets $OFF
python3 python/analysis/angstrom_fit.py data/module_08/angstrom_live_20261104_092527.csv --mode PI --period 240 --cycles 5 --t-end 3077 --offsets $OFF
python3 python/analysis/angstrom_fit.py data/module_08/angstrom_live_20261104_092527.csv --mode PI --period 180 --cycles 5 --t-end 4337 --offsets $OFF
python3 python/analysis/angstrom_fit.py data/module_08/angstrom_live_20261104_110306.csv --mode PI --period 300 --cycles 6 --t-end 2687.19 --offsets $OFF
S=data/module_08_sammy/sammy_angstrom_live_20261110_164057
python3 python/analysis/angstrom_fit.py $S.csv --mode PI --period 480 --cycles 3 --t-end 4228.894 --offsets $OFF --mask ${S}_mask.csv
python3 python/analysis/angstrom_fit.py $S.csv --mode PI --period 240 --cycles 6 --t-end 5909.345 --offsets $OFF --mask ${S}_mask.csv
python3 python/analysis/angstrom_fit.py $S.csv --mode PI --period 100 --cycles 3 --t-end 6609.818 --offsets $OFF --mask ${S}_mask.csv
python3 python/analysis/angstrom_fit.py data/module_08/angstrom_live_20261111_094735.csv --mode PI --period 480 --cycles 6 --t-end 4013.8 --offsets $OFF
S=data/module_08_sammy/sammy_angstrom_live_20261116_090538
python3 python/analysis/angstrom_fit.py $S.csv --mode PI --period 100 --cycles 6 --t-end 1792.7 --offsets $OFF
python3 python/analysis/angstrom_fit.py $S.csv --mode PI --period 480 --cycles 7 --t-end 5633.1 --offsets $OFF
python3 python/analysis/angstrom_fit.py data/module_08_sammy/sammy_angstrom_live_20261116_111935.csv --mode PI --period 200 --cycles 6 --t-end 1642.7 --offsets $OFF
python3 python/analysis/angstrom_fit.py data/module_08_sammy/sammy_angstrom_live_20261118_104629.csv --mode PI --period 400 --cycles 5 --t-end 4326.4 --offsets $OFF \
    --mask data/module_08/sammy_angstrom_live_20261118_104629_mask.csv
python3 python/analysis/angstrom_fit.py data/module_08_sammy/sammy_angstrom_live_20261117_162612.csv --mode PI --period 400 --cycles 5 --t-end 4461.2 --offsets $OFF   # cross-check only
# the retained windows and their room temperatures are listed in python/analysis/angstrom_windows.py

python3 python/analysis/angstrom_finite_fit.py data/module_08/angstrom_fit_<run>_PI_<P>s.csv ... --length-mm 281.9 --dx-mm 1
python3 python/analysis/angstrom_mean_profile.py <the 13 fit files of angstrom_windows.py>
python3 python/analysis/angstrom_mean_profile.py <the 13 fit files> --exclude T2 --tag noT2

# Stage 6 and the control comparison (added 16 Nov)
python3 python/analysis/part2_parameters.py --draws 2000 --seed 1   # common systematic (run before the next line)
python3 python/analysis/part2_parameters.py --draws 2000 --seed 1 --weighting measurement   # weighting check
python3 python/analysis/characteristic_lengths.py   # 1/m, 1/q, 1/q' per window, kappa and nu pair, length plot
python3 python/analysis/stage6_300s.py              # theory T(x,t) at 300 s and overlay on the measured traces
python3 python/analysis/stage6_300s_sim.py          # 300 s: measured vs course simulator
python3 python/analysis/angstrom_noT2_check.py      # kappa with and without T2
python3 python/analysis/angstrom_tracking.py        # S18.3, S18.4 and S18.6 to S18.8 tracking numbers
python3 python/analysis/a5_naidu_figures.py         # the four A5 figure groups
```

Outputs: `data/module_08/angstrom_fit_*.txt/.csv`, `angstrom_finite_*.txt`,
`angstrom_mean_profile*.txt`; figures in `docs/figures/module_08/`
(per-sensor fits with ln B and phase panels, and the mean-profile plot).

## Results

All PI, Ta 40 °C, Tb 16 °C. κ in 10⁻⁵ m²/s, ν in 10⁻³ s⁻¹, q and q′ in m⁻¹.

| Run | Period | Cycles kept | q | q′ | κ semi-inf. | κ finite rod | ν finite rod |
|---|---|---|---|---|---|---|---|
| 2 Nov | 100 s | 5 | 18.53 ± 0.26 | 17.37 ± 0.33 | 9.74 ± 0.23 | 9.74 ± 0.23 | 4.1 ± 1.5 |
| 2 Nov | 480 s | 5 (2 to 6) | 9.34 ± 0.18 | 7.84 ± 0.15 | 8.93 ± 0.25 | 9.40 ± 0.24 | 2.0 ± 0.4 |
| 4 Nov | 180 s | 5 (3 to 7) | 14.10 ± 0.26 | 13.39 ± 0.15 | 9.23 ± 0.20 | 9.19 ± 0.20 | 1.7 ± 0.8 |
| 4 Nov | 240 s | 5 (3 to 7) | 12.34 ± 0.19 | 11.29 ± 0.11 | 9.39 ± 0.17 | 9.36 ± 0.17 | 2.1 ± 0.5 |
| 4 Nov | 300 s | 6 (2 to 7) | 11.06 ± 0.15 | 10.17 ± 0.10 | 9.30 ± 0.16 | 9.33 ± 0.15 | 1.3 ± 0.4 |
| 10 Nov | 480 s | 3 (5 to 7) | 9.36 ± 0.14 | 7.95 ± 0.14 | 8.78 ± 0.21 | 9.22 ± 0.19 | 1.9 ± 0.3 |
| 10 Nov | 240 s | 6 (2 to 7) | 12.42 ± 0.15 | 11.52 ± 0.12 | 9.14 ± 0.14 | 9.10 ± 0.14 | 1.7 ± 0.4 |
| 10 Nov | 100 s | 3 (5 to 7) | 18.73 ± 0.23 | 18.06 ± 0.22 | 9.28 ± 0.16 | 9.28 ± 0.16 | 2.4 ± 1.1 |
| 11 Nov | 480 s | 6 (2 to 7) | 9.37 ± 0.25 | 7.90 ± 0.20 | 8.81 ± 0.33 | 9.27 ± 0.35 | 2.0 ± 0.5 |
| 16 Nov | 100 s | 6 (7 to 12) | 18.74 ± 0.24 | 18.21 ± 0.22 | 9.21 ± 0.16 | 9.20 ± 0.16 | 1.8 ± 1.1 |
| 16 Nov | 200 s | 6 (2 to 7) | 13.33 ± 0.16 | 12.80 ± 0.15 | 9.21 ± 0.15 | 9.15 ± 0.15 | 1.1 ± 0.5 |
| 18 Nov | 400 s | 5 (4 to 8, T3 burst masked) | 9.97 ± 0.18 | 8.70 ± 0.18 | 9.05 ± 0.25 | 9.29 ± 0.25 | 1.7 ± 0.4 |
| 16 Nov | 480 s | 7 (2 to 8) | 9.33 ± 0.15 | 7.99 ± 0.11 | 8.78 ± 0.18 | 9.19 ± 0.18 | 1.7 ± 0.3 |
| 17 Nov (cross-check) | 400 s | 5 (3 to 7) | 10.07 ± 0.16 | 8.82 ± 0.10 | 8.84 ± 0.18 | 9.05 ± 0.17 | 1.6 ± 0.3 |

q and q′ are the semi-infinite slopes from `angstrom_fit.py`. The 16 to 18 Nov
runs are Sammy's; the window choices are explained in `angstrom_windows.py`.

- κ, all 13 windows (finite rod, the 17 Nov run left out): weighted mean
  **9.26 ± 0.05** (stat) ± 0.14 (common position systematic), χ² = 7.5 for 12
  degrees of freedom. Only the 11 windows with 5 or more settled cycles: 9.26.
  The periods and days agree. This is 34 % above the handbook 6061-T6 value
  (6.9).
- ν, all 13: **1.76 ± 0.12 × 10⁻³ s⁻¹** (χ² 7.2/12). Single windows have 15 to
  60 % errors: ν is a small difference of two nearly equal numbers.

**Mean profile, m = μ/L (m⁻¹)**, T2 left out of every window (its mean is off
on 10 and 11 Nov), against Module 7 (4.117 ± 0.07) and √(ν/κ) from the
finite-rod fit of the same window (`characteristic_lengths.txt`):

| Run | Period | m, mean profile | χ²/dof | √(ν/κ), same window |
|---|---|---|---|---|
| 2 Nov | 100 s | 4.33 ± 0.20 | 33.0/2 | 6.45 |
| 10 Nov | 100 s | 4.57 ± 0.07 | 5.1/2 | 5.04 |
| 4 Nov | 180 s | 4.29 ± 0.12 | 1.8/2 | 4.34 |
| 4 Nov | 240 s | 4.15 ± 0.10 | 5.1/2 | 4.70 |
| 10 Nov | 240 s | 4.61 ± 0.07 | 2.5/2 | 4.35 |
| 4 Nov | 300 s | 3.79 ± 0.10 | 9.7/2 | 3.76 |
| 2 Nov | 480 s | 4.07 ± 0.21 | 0.5/2 | 4.66 |
| 10 Nov | 480 s | 4.28 ± 0.11 | 1.1/2 | 4.50 |
| 11 Nov | 480 s | 4.21 ± 0.11 | 6.4/2 | 4.60 |
| 16 Nov | 100 s | 4.50 ± 0.12 | 0.1/2 | 4.48 |
| 16 Nov | 200 s | 5.09 ± 0.35 | 0.0/2 | 3.50 |
| 18 Nov | 400 s | 3.91 ± 0.09 | 4.8/2 | 4.25 |
| 16 Nov | 480 s | 4.33 ± 0.04 | 0.5/2 | 4.35 |

- Mean-profile m: weighted 4.32 ± 0.07 (error scaled for χ² 91/12), run-to-run
  sd 0.33, much more scatter than the single-fit errors. Changing T∞ by
  ±0.1 °C moves m by only ±0.03, but a wrong T∞ by a degree or two moves it a
  lot. The lowest values (4 Nov 300 s, 18 Nov 400 s) are runs that started with
  the rod still warm and used an earlier baseline as T∞; with the 18 Nov note
  value (24.9 °C) instead of 22.70 °C that window gives 4.53. The 16 Nov 200 s
  run (5.09) had no hold, so its mean was still rising.
- From the chosen pair, √(ν/κ) = 4.37 ± 0.15. The heat loss the mean profile
  implies, κm² = 1.73 × 10⁻³ s⁻¹, is 0.3σ from ν = 1.76 × 10⁻³ s⁻¹, so the
  oscillation and the mean profile agree. Module 7's 4.117 is 1.5σ below the
  pair. Single-window √(ν/κ) values are weak because q² − q′² is a small
  difference.

**Update, 21 November (13 windows, `characteristic_lengths.txt`).** With
Sammy's 16 and 18 Nov windows added (100, 200, 400 and 480 s), the finite-rod κ
over all 13 windows is 9.26 ± 0.05 (stat), χ² = 7.5 for 12; adding the common
position error from the Part II Monte Carlo gives **κ = 9.26 ± 0.15** and
**ν = 1.76 ± 0.12 × 10⁻³ s⁻¹**.
This is the pair used everywhere: the curves, the 300 s comparison and Part II
(`part2_parameters.py` now uses the same window weights). A common stretch of
the spacing changes κ but cancels in ν, which is why the systematic is 0.14 on
κ and essentially zero on ν. Weighting the points by cycle-to-cycle errors only
(`part2_parameters.py --weighting measurement`) gives 9.17; the difference is
how the spatial points are weighted and lies inside the quoted error. The period that
departs most is 100 s (9.34 ± 0.10, 0.8σ). With the finite-rod q and q′,
m = √(ν/κ) = 4.37 ± 0.15 m⁻¹, which agrees with the mean profiles (4.32 ± 0.07,
T2 left out for every window); semi-infinite slopes give larger values
because the tip lowers q more than q′ at 400 and 480 s. Leaving T2 out
of the amplitude and phase fits changes κ by −0.2 % overall (−0.8 to +0.3 % per
window, `angstrom_noT2_check.txt`) and brings each window's χ² down to 1 to 7
for 4 degrees of freedom, so T2 carries most of the point scatter but does not
bias κ. Characteristic-length plot: `docs/figures/module_08/characteristic_lengths.png`;
300 s theory and overlay: `stage6_300s_theory.png`, `stage6_300s_overlay.png`.

**300 s comparison (`stage6_300s.txt`).** Theory from the pair with the fitted
T1 as boundary (finite tip; the tip changes the oscillation by 0.2 % at T2 to
1.9 % at T5). Agreement: amplitudes at T3 to T5 within 1.3 % and lags within
0.02 rad (1 s) of the measured ones; measured lags behind T1 are 11.4, 24.6,
36.9 and 50.0 s at T2 to T5 against 12.3, 24.5, 36.7 and 49.1 s predicted.
Discrepancy: the measured means at T2 to T5 sit 0.19, 0.37, 0.31 and 0.49 °C
above the predicted mean profile, and the gap grows through the window. This
run's own mean profile has m = 3.79 against 4.36 from the pair; it started with
the rod still warm and used the 09:30 room temperature, so T∞ and the slowly
settling mean (1/ν is about 9 min) are the likely causes, not the oscillation.
One radian of lag is reached at ℓ_phase = 98 mm, just inside T5 (101.6 mm), where
the predicted swing is still 2.1 °C, far above the 0.06 °C fit residual.


## Stage 6 item 5: experiment vs course simulator at 300 s

`python/analysis/stage6_300s_sim.py` → `data/module_08/stage6_300s_sim.txt`,
`docs/figures/module_08/stage6_300s_sim.png`.

![300 s, measured vs course simulator](../figures/module_08/stage6_300s_sim.png)

**What goes in.** Experiment: the 4 Nov 300 s run, cycles 2 to 7, offsets
applied, PI on the TEC thermistor with Kp 12 counts/°C and Ki 0.2
counts/(°C s). Simulator (`data/module_08/simulator/README.md`): the course
TEC-rod model at 300 s, PI on its rod-base sensor T0 with the same gains
converted to its units (12 → 4.71 %/°C, 0.2 → 0.0784 %/(°C s)), cycles 10 to
14. Its rod parameters are its built-in aluminium values, not fitted to our
data; ambient is fixed at 22 °C; its sensor positions cannot be edited, so the
rod temperature was read at our five positions with its own `rodTempAt()`.
Nothing in the simulator was tuned to match us, so this is an independent
comparison, not a consistency check. Both are aligned on their own requested
setpoint, so a difference in boundary lag stays visible.

**Rod boundary first.** The simulator's rod base swings 14.05 °C (0.88 of
Tb) and lags the setpoint by 8 s, because its controller sits on the rod base.
Our TEC thermistor does about as well (0.97 of Tb, 12 s), but our T1 in the
first hole swings only 6.46 °C (0.40 of Tb), 38 s behind the setpoint, and its
mean is 36.7 °C instead of 40. That gap is a boundary-control difference: the
thermal link from the TEC plate to the first hole, which the simulator does not
have. It is not a rod-transport difference, and it is why the Angstrom
analysis uses the measured T1 as the boundary.

**Rod transport, relative to x = 0.**

| | B5/B1 | lag T1 to T5 | q, q′ over 0 to 101.6 mm (1/m) | m = √(q² − q′²) | κ |
|---|---|---|---|---|---|
| Measured, 4 Nov 300 s | 0.322 | 1.047 rad (50.0 s) | 11.27, 10.35 | 4.46 | 8.98 × 10⁻⁵ (unweighted, semi-infinite; 9.33 finite-rod fit) |
| Course simulator | 0.277 | 1.191 rad (56.9 s) | 12.62, 11.72 | 4.68 | 7.08 × 10⁻⁵ (its own aluminium) |

- **Agreement:** the same shape. Both decay exponentially and lag linearly
  with distance, and the ratio of side loss to diffusion is close
  (m = 4.46 against 4.68 m⁻¹, q/q′ = 1.09 against 1.08).
- **Discrepancy:** the simulator's aluminium has κ = 7.08 × 10⁻⁵ m²/s, within
  3 % of the handbook 6.90, and heat spreads more slowly in it: its swing falls
  to 0.277 by 101.6 mm against our 0.322, and it lags 0.14 rad (7 s) more.
  Our rod behaves as if κ were 31 % higher than the simulator's. That is our
  34 % excess over the handbook seen from the other side, and it is far larger
  than the fit errors (κ = 9.33 ± 0.15 at this period).
- **Next measurement that would best resolve it:** run the same apparatus and
  analysis on a second rod of known, certified alloy. If it also comes out
  about 34 % high, the cause is in our sensors or their contact; if it gives its
  handbook value, our rod is not 6061-T6. That separates the two candidates
  with the equipment we already have.

## Approximation checks

- **Finite length.** Finite-rod against semi-infinite κ: under 1 % at 100 to 300 s,
  about 3 % at 400 s and 5 % at 480 s (for example 9.05 to 9.29 at 400 s and
  8.78 to 9.19 at 480 s). The finite-rod value is used.
- **Transverse Biot number.** Bi = (ν/κ)R²/4 with R = 6.378 mm: 1.2 × 10⁻⁴ to
  4.2 × 10⁻⁴ for every window, 1.9 × 10⁻⁴ from the chosen pair. That is far
  below 0.1, so the cross-section is isothermal and the 1-D model holds.
- **Residuals.** The joint amplitude and phase fits have χ² of 9.6 to 32.9 for 6
  degrees of freedom, and errors are scaled up by √(χ²/dof) where that exceeds 1. Mean-profile
  residuals on 2 and 4 Nov are under 0.11 °C except T3 at 2 Nov 100 s (+0.23 °C).

## Exclusions and why

- First cycles after a start or a period change fail the settling rule:
  2 Nov 480 s cycle 1; 4 Nov 240 s and 180 s cycles 1 and 2; 4 Nov 300 s cycle 1;
  10 Nov 240 s cycle 1; 16 Nov 200 s and 480 s cycle 1; 18 Nov 400 s cycle 1.
- **16 Nov, 100 s: cycles 7 to 12.** Settings were re-sent at 1032 s (cycle 5),
  which disturbed cycles 5 and 6. From cycle 8 to 9 T5's amplitude rose 3.4 %
  (0.018 °C at 0.53 °C), just outside the rule; strictly cycles 9 to 12 pass.
- **18 Nov, 400 s: cycles 4 to 8, T3 masked at 2445 to 2467 s**
  (`data/module_08/sammy_angstrom_live_20261118_104629_mask.csv`): a 22 s burst
  of jumps on T3 only, cause unknown. T5 steps −3.9 % and +3.1 % between cycles
  5, 6 and 7 (about 0.09 °C), so strictly only cycles 2 to 5 (4) pass. The other
  5-cycle windows give κ 9.45 ± 0.23 (2 to 6) and 9.42 ± 0.24 (3 to 7) against
  9.29 ± 0.25 (4 to 8). T∞ for this run is the 09:30 baseline, 22.70 °C, not the
  24.9 °C in the run's note, because the rod was still cooling from the
  morning's aborted attempts.
- **17 Nov, 400 s: cross-check only.** Cycle 6 drops 3 to 4 % on T2 to T4;
  strictly 4 cycles pass. Its κ (9.05 ± 0.17) is within 1σ of the 18 Nov value.
- **10 Nov, T5 masked** at 1860 to 2618 s and 3060 to 3141 s (reads 1 to 4 °C
  above its prediction from T3 and T4; Sammy's mask). Also T3 to T5 at 36 to
  200 s (leads handled before the run, outside every fit window). A cycle with
  more than 10 % masked is left out of the error estimate.
- **10 Nov, 480 s: only cycles 5 to 7.** At t = 2598 s the TEC reading jumped
  4.3 °C in one record while T1 kept falling smoothly. The jump is in the TEC
  sensor, not the plate; PI answered with −176 PWM. Afterwards the rod mean
  fell about 1.3 °C and every rod amplitude about 10 %, with the TEC reading's
  mean and amplitude unchanged. That fits a TEC thermistor that now reads warmer
  than the plate (not confirmed). The ratios along the rod did not change, so
  q and q′ are fine. Before the jump only cycles 2 and 3 are settled (κ semi-inf.
  8.61 ± 0.51), so 480 s on 10 Nov has 3 settled cycles, below the minimum.
- **10 Nov, 100 s: only cycles 5 to 7.** Cycles 2 to 5 alternate (T4 amplitude
  ±3 to 5 %, T5 phase ±0.07 to 0.11 rad) with no trend. Under the rule that
  leaves 3 cycles. Cycles 3 to 7 would give κ = 9.41 ± 0.17 (semi-inf.).
- **10 Nov, T2 mean excluded from the mean-profile fit (oscillation kept).**
  T2's mean sits 1.21 to 1.26 °C above the cosh curve through T1, T3, T4 and T5
  in all three periods. On 2 and 4 Nov its residual is +0.02 to +0.07 °C. The
  bias is not there at room temperature: in the 10 Nov idle baseline T2 is within
  0.05 °C of the T1 to T5 mean after offsets. It also changed during the
  480 s step (T2 − T1 from +0.71 to +0.34 °C between cycles 1 and 7). T2's
  amplitude ratio is normal (B2/B1 0.809, 0.752, 0.653 against 0.813, 0.758,
  0.661 on earlier days), so the bias is in the mean only, and a position error
  is ruled out (it would change B2/B1 and the phase too). The cause is not
  known. T2's seating and leads should be checked before the next run.

AI assistance: Claude (Anthropic) helped write the scripts and this note. The
fits, numbers and exclusions were checked against the raw files.
