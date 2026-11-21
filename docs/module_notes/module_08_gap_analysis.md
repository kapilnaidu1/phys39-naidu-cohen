# Module 8 Part I: what the updated page asks for and what is left

Naidu / Cohen, updated 21 November. Compared against the course page
(<https://sethfraden.github.io/Phys39F26-course/labs/lab-09/>).

## Short version

Bench work is complete. Sammy's 16 to 18 November runs filled the rows that
were missing on 16 November (PI at 200 and 400 s, the positive-only PWM run,
a second 100 s repeat and two gain trials). Every period on the rewritten page
now has a settled window: 100, 200, 300 and 400 s, and 480 s for 500 s. The
combined set is 13 windows, κ = (9.26 ± 0.15) × 10⁻⁵ m²/s with χ² 7.5 for 12.
What is left is writing and a few Part II checks, listed at the end.

## Requirement by requirement

| Page item | What the page asks for | What we have | Status |
|---|---|---|---|
| Stage 1 (S18.1, S18.2) | Sensor map, limits, live GUI, saved record | All of it, since 2 Nov | Done |
| S18.3 raw PWM, zero-centred | u = 50 sin ωt at 300, 200, 100 s | Sammy, 11 Nov: 100, 200, 500 s | Done: 500 s in place of 300 s (see below) |
| S18.3 one-lump simulator table | 6 runs in the course simulator | `data/module_08/simulator/README.md` | Done |
| S18.4 raw PWM, positive only | 100 s, PWM stays positive, mean TEC near 40 °C | Sammy 16 Nov `111935` phase 2, 8 cycles; TEC mean 39.38 °C, fundamental 3.99 °C | Done |
| S18.5, S18.6 feedforward | ua = (Ta − Troom)/χh, ub = Tb/χh | 2 Nov open loop; logged command matches the formula to 0.08 counts | Done |
| S18.7 P vs PI, same Kp, 100 s | P and PI at the same Kp, then tuning trials | 2 Nov P and PI at Kp 12; 18 Nov trials Kp 20 and Ki 0.5 | Done: selected pair stays Kp 12, Ki 0.2 |
| S18.7 PI at 200 and 300 s | Start with the 100 s gains | 200 s 16 Nov, 300 s 4 Nov, both Kp 12, Ki 0.2 | Done |
| S18.8 tracking tables | Mean error, amplitude ratio, lag, RMS error | `angstrom_tracking.txt`, `module_08_control_comparison.md` | Done |
| Focused 100 s P/PI simulation | Course six-sensor simulator | `data/module_08/simulator/README.md` | Done |
| S18.9 pilot at 100 s | ≥ 5 settled cycles, ≥ 3 sensors | 2 Nov (5 cycles), 16 Nov (6 cycles) | Done |
| S18.10 pilot at 200 s | Same, at 200 s | 16 Nov, 6 cycles, all 5 sensors | Done |
| Stage 5, 100 / 200 / 300 / 400 / 500 s | ≥ 5 settled cycles each | 3 / 1 / 1 / 1 / 4 windows (480 s for 500 s); plus 180 and 240 s | Done |
| Stage 6 fits and plots | q, q′, κ, ν, m, characteristic lengths, matched 300 s | `characteristic_lengths.png`, `stage6_300s_*` | Done, rerun 21 Nov with all 13 windows |
| S18 evidence table | One row per step | `module_08_s18_evidence_table.md` | Done |
| A5 | 4 questions, about 4 to 6 pages, Mon 23 Nov 9:05 | Figures and numbers ready: `docs/figures/module_08/a5_naidu_fig*.png`, `data/module_08/a5_naidu_numbers.md` | Writing left |

## Departures we keep

**480 s for 500 s.** Four 480 s windows (2, 10, 11 and 16 Nov). The page moved
to 500 s after these runs. A 4 % shorter period changes q and q′ by about 2 %,
and κ at 480 s (9.25 ± 0.11) matches the 13-window mean.

**Raw sweep at 500 s instead of 300 s (S18.3).** The one-lump model fitted to
Sammy's run (χh 0.417, χc 0.149 °C per count, τ 64.3 s;
`python/analysis/s183_300s_check.py`, `docs/figures/module_08/s183_300s_vs_500s.png`):

| Period | Mean shift (°C) | Amplitude (°C) | Lag behind PWM (rad) | 2nd harmonic / fundamental |
|---|---|---|---|---|
| 200 s measured | 4.31 | 6.60 | 1.12 | 0.110 |
| 300 s predicted | 4.27 | 8.45 | 0.93 | 0.117 |
| 500 s measured | 4.28 | 10.88 | 0.69 | 0.138 |

A 300 s run would land between the two measured points on the same curve. The
500 s fit used 2 complete cycles, one short of the 3 asked for in the control
comparisons.

**Open-loop method (S18.5, S18.6).** The 2 Nov trial inverted the full Module 4
curve, but the setpoint never goes below room, so only the nearly straight
heating branch was used. The logged command equals the new heating-only
formula, 34.85 + 31.92 sin ωt counts, to within 0.08 counts.

**400 s window.** Cycles 4 to 8 of the 18 Nov run with a 22 s burst on T3
masked (`data/module_08/sammy_angstrom_live_20261118_104629_mask.csv`; raw file
unchanged). Strictly only 4 consecutive cycles pass the settling rule. The
evidence table leaves this window out of the shared mean and applies no mask
(κ 9.30 ± 0.26); our combined set includes it with the mask (9.29 ± 0.25).
Either way the combined κ is 9.26.

## What is left (no bench time)

1. A5 rewrite in the new 4-question format, due Mon 23 Nov 9:05.
2. Agree with Sammy on the 400 s window (mask and in the mean, or out). It
   does not change the combined κ.
3. Part II items in `docs/assessments/final_thermal_transport_analysis.md`
   ("Still to do before freezing"): an uncertainty for ρ and c, a direct check
   of the Lienhard values, the thin-cylinder curvature correction to h for the
   vertical rod, then freeze, record the commit and export the PDF.
4. Push the 21 Nov commits.
