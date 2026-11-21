# A5: S18 Evidence, Boundary Control and the Angstrom Method

Assessment code: A5 (individual)  
Student: Kapil Naidu (lab partner Samuel Cohen; the measurements are our team's, the analysis and interpretation here are mine)  
Date: 21 November 2026  
Repository: https://github.com/kapilnaidu1/phys39-naidu-cohen, branch main

## Part 1. Evidence that the S18 procedure was followed

- **S18 record.** Our team keeps one evidence table, with a row for each step S18.1 to S18.10 giving the result, the files and any departure: `docs/module_notes/module_08_s18_evidence_table.md` (https://github.com/kapilnaidu1/phys39-naidu-cohen/blob/main/docs/module_notes/module_08_s18_evidence_table.md). The runs I use below are named in Tables 1 and 2 and in the figure captions.
- **Data and code.** Raw GUI files: my runs in `data/module_08/` (https://github.com/kapilnaidu1/phys39-naidu-cohen/tree/e5c0c45/data/module_08) and Sammy's in `data/module_08_sammy/` (https://github.com/kapilnaidu1/phys39-naidu-cohen/tree/e5c0c45/data/module_08_sammy), each with its `_events.txt`, `_notes.csv` and `_meta.json`. No raw file was edited; exclusions are separate mask files read by the analysis. Every number and figure here comes from the scripts in `python/analysis/` at commit e5c0c45 (https://github.com/kapilnaidu1/phys39-naidu-cohen/tree/e5c0c45/python/analysis): `angstrom_fit.py`, `angstrom_finite_fit.py`, `angstrom_tracking.py`, `characteristic_lengths.py`, `stage6_300s.py`, `stage6_300s_sim.py` and `a5_naidu_figures.py`. `data/module_08/a5_naidu_numbers.md` (https://github.com/kapilnaidu1/phys39-naidu-cohen/blob/e5c0c45/data/module_08/a5_naidu_numbers.md) lists each number with its source file. This text and its PDF were committed straight after e5c0c45.
- **Figure sources.** Each caption names the run and the time interval.

Two rules apply throughout. A cycle counts as settled when every sensor's amplitude is within 3 % and its phase within 0.05 rad of the cycle before, with no steady trend; I keep at least 5 settled cycles for rod fits and 3 for control comparisons. Every fit is the common time fit T = a + B cos(ωt + φ) on settled cycles, with the calibration offsets applied in memory. Two departures come from the course page changing after the runs were made: our long period is 480 s, which stands in for 500 s, and the zero-centred raw-PWM sweep was run at 100, 200 and 500 s instead of 300, 200 and 100 s.

## Part 2. Measured boundary control

### Question 1. What made the TEC track the setpoint, and why

The request was T<sub>set</sub> = 40 + 16 sin(2πt/τ) °C. Before comparing, we set three acceptance criteria: mean error within ±1 °C, amplitude ratio B<sub>TEC</sub>/T<sub>b</sub> between 0.9 and 1.1, and a lag behind the setpoint under 15°.

**Raw PWM.** With the PWM swinging through zero, u = 50 sin ωt (Sammy, 11 Nov), the TEC did not oscillate cleanly about room temperature. Its mean rose 4.4 to 4.6 °C above room although the PWM averaged zero, and a second harmonic appeared (B<sub>2</sub>/B<sub>1</sub> = 0.10 at 100 s, a 0.43 °C residual on a 3.81 °C fundamental). Both come from the plate heating harder than it cools (one-lump fit χ<sub>h</sub> = 0.417, χ<sub>c</sub> = 0.149 °C per count): the |sin| part of the forcing adds a mean and even harmonics. The course one-lump simulator shows the same mean shift and residual, and both vanish when χ<sub>c</sub> = χ<sub>h</sub>. A fixed PWM amplitude did not give a fixed temperature amplitude either: 3.81, 6.60 and 10.88 °C at 100, 200 and 500 s, with the lag behind the PWM falling from 83° to 40°, because the plate acts as a low-pass filter with τ ≈ 64 s. Keeping the PWM positive (u = 38 + 36 sin ωt at 100 s, 16 Nov) fixed the shape: B<sub>2</sub>/B<sub>1</sub> dropped to 0.002, and the remaining 0.24 °C residual is sensor noise and drift. Staying on one branch fixes the waveform, but not the amplitude or the lag.

| Run (period) | K<sub>p</sub> (counts/°C) | K<sub>i</sub> (counts/(°C s)) | Mean error (°C) | B<sub>TEC</sub>/T<sub>b</sub> | Lag (°) | RMS error (°C) | PWM at ±255 |
|---|---|---|---|---|---|---|---|
| Feedforward (100 s) | open loop | open loop | −0.98 | 0.236 | 81.3 | 11.27 | no (3 to 67) |
| P only (100 s) | 12 | 0 | −2.63 | 0.764 | 31.7 | 6.56 | none in window |
| PI, initial and selected (100 s) | 12 | 0.2 | −0.06 | 0.868 | 35.7 | 6.63 | no (−217 to 156) |
| PI trial (100 s) | 20 | 0.2 | +0.07 | 0.927 | 24.9 | 4.76 | 12 of 919 records |
| PI trial (100 s) | 12 | 0.5 | +0.95 | 1.029 | 39.3 | 7.79 | 13 of 917 records |
| PI, initial and selected (200 s) | 12 | 0.2 | −0.05 | 0.939 | 21.1 | 4.07 | no |
| PI, initial and selected (300 s) | 12 | 0.2 | −0.06 | 0.970 | 14.4 | 2.81 | no |

*Table 1. Boundary control, common time fit on the TEC thermistor, lag behind the setpoint. The controller acts once per record (0.54 s). Runs and windows: feedforward, P and PI at 100 s from `angstrom_live_20261102_094506` (778.9 to 1078.9 s, 1290.9 to 1590.9 s, 2125.9 to 2625.9 s); the two trials from `sammy_angstrom_live_20261118_122006` (626.6 to 1126.6 s, 1633.2 to 2133.2 s); 200 s from `sammy_angstrom_live_20261116_111935` (442.7 to 1642.7 s); 300 s from `angstrom_live_20261104_110306` (887.2 to 2687.2 s). Source: `data/module_08/angstrom_tracking.txt`.*

Feedforward got the mean right but only 24 % of the swing, 81° late. Its command was the S18.5 straight line (34.9 + 31.9 sin ωt counts, from χ<sub>h</sub> = 0.501 °C per count), so the steady-state calibration is fine. A plate with τ ≈ 64 s simply cannot follow a 100 s drive, and an open-loop command has no way to notice. P-only reacts to the error and raised the swing to 76 % with 32° of lag, but it left a 2.6 °C droop: holding the 40 °C mean takes about 35 counts, and P only supplies that with an error of 35/12 ≈ 2.9 °C. Integral action removed the droop (−0.06 °C) and raised the swing to 87 %, but it did not help the lag (36°), because at 100 s the plate itself trails by about 10 s.

For tuning I tried two changes at 100 s on 18 Nov. Kp 20 met the amplitude criterion (0.93) and cut the lag to 25° and the RMS error from 6.6 to 4.8 °C, but the cooling command (negative commands are multiplied by r = 2.771) hit the ±255 clamp in about 1 % of the records. Ki 0.5 overshot (1.03), left +0.95 °C of mean error and made the lag worse (39°). Neither met all three criteria, and the better one runs into the clamp, so I kept Kp 12, Ki 0.2 for every rod run. At 200 and 300 s I first tested those gains and adopted no retuning: at 300 s they meet all three criteria, and at 200 s they miss only the lag criterion, by 6°. The TEC lag in seconds barely changes with period (about 10 s at 100 s, 12 to 13 s at 200 to 480 s), so in degrees it shrinks as the period grows. That is why the same gains pass at 300, 400 and 480 s and fail at 100 to 240 s. Of the three required periods, only the 300 s drive actually reached 40 + 16 sin within our criteria; at 100 s even the better trial gains stayed outside the lag criterion and already touched the clamp.

The course six-sensor simulator shows the same thing at 100 s. With our gains converted to its units (12 counts/°C = 4.71 %/°C, 0.2 counts/(°C s) = 0.0784 %/(°C s); its controller acts on the rod-base sensor and has no cooling multiplier), P-only left a −3.48 °C mean error with an amplitude ratio of 0.74. PI removed the mean error completely but only raised the ratio to 0.79 (19° lag), and doubling Kp gave 0.88 and 10°. On the bench and in the model, the integral term fixes the mean, proportional gain buys amplitude and phase, and the limit on Kp is saturation.

The Angstrom model needs the temperature of the rod itself at x = 0. The setpoint is only a request, and the TEC thermistor sits in the plate, on the far side of the plate-to-rod contact. Figure 1 shows how much is lost across that contact. At 300 s the TEC swings 0.97 of T<sub>b</sub>, 12 s behind the setpoint, but T1 swings only 0.40 of T<sub>b</sub>, 38 s behind; at 100 s T1 gets 0.18. So I use the measured T1 as the boundary, and the spatial fits use amplitude ratios and phase differences relative to T1. Control quality changes the size of the T1 swing, and so the signal left at T5, but not q and q′.

![Figure 1](../figures/module_08/a5_naidu_fig1_control.png)

**Figure 1.** Boundary control: requested setpoint, TEC thermistor and T1 (top) and the applied PWM (bottom), last three settled cycles of each run. Feedforward 778.9 to 1078.9 s, P 1290.9 to 1590.9 s and PI 2325.9 to 2625.9 s of `angstrom_live_20261102_094506` (100 s); PI 200 s, 1042.7 to 1642.7 s of `sammy_angstrom_live_20261116_111935`; PI 300 s, 1787.2 to 2687.2 s of `angstrom_live_20261104_110306`. Offsets applied.

## Part 3. Experiment, simulation and theory

### Question 2. What the characteristic lengths mean in T(x, t)

I interpret the rod data with the settled-periodic solution of ∂θ/∂t = κ ∂²θ/∂x² − νθ (θ = T − T<sub>∞</sub>). The boundary conditions are the measured T1 at x = 0, T(0, t) = a<sub>0</sub> + B<sub>0</sub> cos(ωt + φ<sub>0</sub>), and an insulated tip, ∂T/∂x = 0 at x = L = 281.9 mm. The equation is linear, so the mean and the oscillation add:

```
T(x,t) = T∞ + (a0 − T∞) cosh[m(L − x)]/cosh(mL)
            + B0 Re{ cosh[s(L − x)]/cosh(sL) · e^(i(ωt + φ0)) }
m² = ν/κ,     s = q + iq′ = √((ν + iω)/κ)
```

Away from the tip the oscillating term becomes B<sub>0</sub> e<sup>−qx</sup> cos(ωt − q′x + φ<sub>0</sub>). The derivation and the four finite-rod checks are in `docs/module_notes/module_08_part1_complete.md`, sections 7.1 to 7.8 (https://github.com/kapilnaidu1/phys39-naidu-cohen/blob/e5c0c45/docs/module_notes/module_08_part1_complete.md). To choose the form I compared the two at T5: replacing the cosh ratio by e<sup>−sx</sup> changes the oscillation by only 0.13 % at 100 s, 2.08 % at 300 s and 4.07 % at 480 s, but changes the mean profile by 10.1 %. So the mean has to use the finite cosh form. For the oscillation the semi-infinite form would be good enough near the base, and I use the finite form anyway because it costs nothing.

Each length controls one part of T(x, t). The cosh term is the time-averaged excess, which falls by a factor of e over ℓ<sub>mean</sub> = 1/m on a long rod. Inside the oscillating term, the size e<sup>−qx</sup> falls by e over ℓ<sub>amp</sub> = 1/q, and the phase q′x grows by one radian over ℓ<sub>phase</sub> = 1/q′. That radian is a time delay of 1/ω, so a sensor at x peaks q′x/ω after T1. With our measured κ = 9.26 × 10<sup>−5</sup> m²/s and ν = 1.76 × 10<sup>−3</sup> s<sup>−1</sup>, ℓ<sub>mean</sub> = 229 mm at every period, ℓ<sub>amp</sub> grows from 53.5 mm at 100 s to 113 mm at 500 s, and ℓ<sub>phase</sub> from 55.0 to 130 mm (Figure 2). Each window's own fitted lengths sit on these curves (1/q from 53.3 to 110.9 mm, 1/q′ from 54.9 to 129.5 mm). The 1/m points scatter more (197 to 264 mm), as the page warned, because all our sensors are within 102 mm of the base, but they average 231 mm.

ℓ<sub>mean</sub> does not depend on the period because the time average of the rod equation has no ∂/∂t term. Only conduction against side loss sets it, ℓ<sub>mean</sub> = √(κ/ν). The oscillation has to diffuse in during each cycle, so when the dimensionless frequency Ω = ω/ν is large (35.6 at 100 s, 7.1 at 500 s) q ≈ q′ ≈ √(ω/2κ), and both lengths grow like √τ. Side loss splits them: q/m = √((1 + √(1 + Ω²))/2) and q′/m = √((−1 + √(1 + Ω²))/2), so ℓ<sub>amp</sub> < ℓ<sub>phase</sub> < ℓ<sub>mean</sub> at every period, and the gap widens as Ω falls. Compared with the rod, mL = 1.23, so the mean profile still feels the tip, but qL is 2.5 to 5.3, so the oscillation has largely died before reaching it.

This sets the signal quality and explains the 1-inch layout. The sensors span 101.6 mm, about two amplitude lengths at 100 s and one at 480 s. At 100 s T5 still swings 0.54 °C against 3.71 °C at T1 (B5/B1 = 0.146); at 480 s B5/B1 = 0.38, about the course's 1/e target. The lag across the array runs from 1.86 rad at 100 s to 0.82 rad at 480 s, inside the 0.5 to 2 rad target at every period. A much shorter period would push T5 into the noise, and a much longer one would leave too little phase change to measure. The 300 s histories in Figure 4 show all three lengths at once. From T1 to T5 (1.1 ℓ<sub>amp</sub>) the swing drops from 6.46 to 2.08 °C. The peak arrives 50 s later (1.05 rad), which is about one ℓ<sub>phase</sub> (98 mm), so a full radian of lag is resolved right at T5, where the swing is still 2.1 °C against a 0.06 °C fit residual. The mean falls only 2.2 °C (36.67 to 34.43 °C), because 229 mm is much longer than the span.

![Figure 2](../figures/module_08/a5_naidu_fig2_lengths.png)

**Figure 2.** Characteristic lengths against forcing period. Curves: 1/q, 1/q′ and 1/m from one pair κ = (9.26 ± 0.15) × 10<sup>−5</sup> m²/s, ν = (1.76 ± 0.12) × 10<sup>−3</sup> s<sup>−1</sup>, bands 1σ. Points: each settled window's own finite-rod fit (13 windows, 2 to 18 Nov; open symbols have fewer than 5 cycles). The 480 s windows stand in for 500 s. Sources: `data/module_08/characteristic_lengths.txt` and `.csv`.

### Question 3. How the measurements determine diffusivity and heat loss

For each sensor the common time fit gives a<sub>i</sub>, B<sub>i</sub> and φ<sub>i</sub>. Along the rod, ln B<sub>i</sub> falls with slope −q and the unwrapped phase with slope −q′ (Figure 3). Since s² = (ν + iω)/κ, the imaginary part gives 2qq′ = ω/κ and the real part q² − q′² = ν/κ, so

```
κ = ω / (2 q q′)          units: (rad/s)/(1/m²) = m²/s
ν = κ (q² − q′²)          units: (m²/s)(1/m²) = 1/s
```

At 300 s, for example, q = 10.94 m<sup>−1</sup>, q′ = 10.27 m<sup>−1</sup> and ω = 0.02094 rad/s give κ = 9.33 × 10<sup>−5</sup> m²/s and ν = 1.32 × 10<sup>−3</sup> s<sup>−1</sup>. The fits use the finite insulated-tip form, with a 1 mm position error on T2 to T5.

| Period | Run, window (s) | Cycles | q (m<sup>−1</sup>) | q′ (m<sup>−1</sup>) | κ (10<sup>−5</sup> m²/s) | ν (10<sup>−3</sup> s<sup>−1</sup>) |
|---|---|---|---|---|---|---|
| 100 s | 16 Nov `090538`, 1192.7 to 1792.7 | 6 | 18.76 ± 0.24 | 18.21 ± 0.23 | 9.20 ± 0.16 | 1.84 ± 1.11 |
| 200 s | 16 Nov `111935`, 442.7 to 1642.7 | 6 | 13.34 ± 0.16 | 12.87 ± 0.15 | 9.15 ± 0.15 | 1.12 ± 0.52 |
| 300 s | 4 Nov `110306`, 887.2 to 2687.2 | 6 | 10.94 ± 0.12 | 10.27 ± 0.12 | 9.33 ± 0.15 | 1.32 ± 0.35 |
| 400 s | 18 Nov `104629`, 2326.4 to 4326.4 | 5 | 9.70 ± 0.19 | 8.72 ± 0.16 | 9.29 ± 0.25 | 1.68 ± 0.43 |
| 480 s (for 500 s) | 16 Nov `090538`, 2273.1 to 5633.1 | 7 | 9.02 ± 0.13 | 7.90 ± 0.11 | 9.19 ± 0.18 | 1.74 ± 0.26 |
| All 13 windows | 2 to 18 Nov | | | | 9.26 ± 0.15 | 1.76 ± 0.12 |

*Table 2. Finite-rod fits of the five production windows (Sammy's run files in `data/module_08_sammy/`, and `angstrom_live_20261104_110306.csv` in `data/module_08/`) and the combined pair. The combined κ error is ± 0.05 statistical and ± 0.14 common to all windows (sensor positions, L, D). Sources: `data/module_08/characteristic_lengths.txt`, `part2_parameters.txt`.*

The 400 s window is cycles 4 to 8 of the 18 Nov run, with a 22 s burst on T3 in cycle 4 masked. Strictly, only 4 of those cycles pass our settling test, and the other 5-cycle choices give κ = 9.45 and 9.42; the 17 Nov 400 s run (9.05 ± 0.17) is kept as a cross-check only. Leaving the window out does not change the combined κ.

κ is the same at every period. All 13 settled windows (the five above, repeats on other days, and the extra 180 and 240 s periods) give χ² = 7.5 for 12 degrees of freedom. Combining the days for each period, the one that departs most is 100 s (κ = 9.34 ± 0.10), +0.8σ from the mean, well inside its uncertainty. ν is much less certain at short periods, because there q and q′ are nearly equal and q² − q′² is a small difference of two large numbers: ±60 % at 100 s against ±15 % at 480 s in Table 2.

The mean profile gives a check on ν that is independent of the oscillation. Fitting the a<sub>i</sub> to the cosh form gives m = 4.32 ± 0.07 m<sup>−1</sup>, against √(ν/κ) = 4.37 ± 0.15 m<sup>−1</sup> from q and q′. The heat loss the mean implies, κm² = 1.73 × 10<sup>−3</sup> s<sup>−1</sup>, agrees with ν within 0.3σ, and Module 7's full-length profile (m = 4.117 ± 0.07 m<sup>−1</sup>) is 1.5σ lower. With κ and ν fixed and the measured T1 as input, the model matches the amplitudes at T3 to T5 within 0.97 to 1.02 and the phases within −0.04 to +0.07 rad over all 13 windows. T2 is the odd one out: 2 to 6 % high and 0.01 to 0.09 rad early on every day, and its mean was off on 10 and 11 Nov, so the mean-profile fits leave T2 out. Dropping T2 from the oscillation fits changes κ by −0.2 %, so I keep all five sensors. The finite-length effect at T5 is at most 4.1 % and is fitted anyway, and the transverse Biot number (ν/κ)R²/4 is 1.9 × 10<sup>−4</sup> (1.2 to 4.2 × 10<sup>−4</sup> per window), far below 0.1. The retained sensors therefore support the one-dimensional model.

Detailed fit outputs: the combined fits and per-period values in `data/module_08/characteristic_lengths.txt` (https://github.com/kapilnaidu1/phys39-naidu-cohen/blob/e5c0c45/data/module_08/characteristic_lengths.txt), the per-window finite-rod fits in `data/module_08/angstrom_finite_*.txt`, and the per-sensor fits and cycle-by-cycle settling tables in `data/module_08/angstrom_fit_*.txt` (https://github.com/kapilnaidu1/phys39-naidu-cohen/tree/e5c0c45/data/module_08). The inverse relations and their units are worked through in section 7.8 of the study note linked under Question 2.

The main limitation is the absolute scale of κ. With the handbook ρ = 2700 kg/m³ and c = 896 J/(kg K) (ASM/MatWeb 6061-T6 typical values), k = κρc = 224 ± 4 W/(m K). That is 34 % above the 167 W/(m K) quoted for 6061-T6 and closer to pure aluminium (237 W/(m K), Lienhard Table A.1, as in my A4). The frequency and residual tests cannot catch this, because anything that scales κ for every period shifts all of them together: the sensor positions (κ ∝ Δx²), the assumed ρc, or the alloy itself. The calipers gave 25.4 mm spacing on 10 Nov (Sammy found the same on 18 Nov), and a 34 % error would need the spacing off by about 16 % (4 mm), so the hole spacing is not the cause. The weighting choice is a smaller effect: measurement-only weights give κ 0.9 % lower.

![Figure 3](../figures/module_08/a5_naidu_fig3_spatial.png)

**Figure 3.** Spatial fits. Left and middle: ln(B/B<sub>1</sub>) and unwrapped phase lag behind T1 at the five production periods (windows in Table 2), with the lines from the one combined κ, ν pair. Right: finite-rod κ of all 13 windows against period, with the combined value (band: total and statistical error); the cross is the 17 Nov 400 s cross-check. Source: `data/module_08/a5_naidu_figures.txt`.

### Question 4. How well theory, experiment and simulation agree

Figure 4 compares the settled 300 s run (4 Nov, cycles 2 to 7) with two predictions. The analytical curve is the finite-rod solution above, driven by the measured T1 (a<sub>0</sub> = 36.67 °C, B<sub>0</sub> = 6.46 °C, φ<sub>0</sub> from the fit), with the measured positions, L and T<sub>∞</sub> = 27.10 °C (that day's 09:30 baseline), and κ and ν from the 13-window fit; the insulated tip, linear side loss and one temperature per cross-section are assumed. Since κ and ν were fitted to data that include this window, the analytical curve is a consistency check, not an independent test. The course TEC-rod simulator is an independent test: its own aluminium, a fixed 22 °C room, a 280 mm rod, and our PI gains converted to its units acting on its rod-base sensor. I read its rod temperature at our five positions and aligned each data set on its own requested setpoint.

![Figure 4](../figures/module_08/a5_naidu_fig4_matched.png)

**Figure 4.** Matched 300 s comparison. Measured: `angstrom_live_20261104_110306`, 887.2 to 2687.2 s (cycles 2 to 7). Theory: finite insulated-tip solution driven by the measured T1, κ and ν from Table 2, T<sub>∞</sub> = 27.10 °C. Simulator: course TEC-rod simulator, PI 4.71 %/°C and 0.0784 %/(°C s) on its rod-base sensor, 2700 to 4200 s of `data/module_08/simulator/stage6_E300_PI_kp4.71_ki0.0784.csv` (cycles 10 to 14). Sources: `data/module_08/stage6_300s.txt`, `stage6_300s_sim.txt`.

**Agreement.** The analytical curve reproduces the measured histories at T3 to T5 within 0.8 to 1.3 % in amplitude and 0.02 rad in phase. At T5 it predicts 2.06 °C and 49.1 s behind T1, against a measured 2.08 °C and 50.0 s.

**A meaningful discrepancy.** The simulator differs in two separate ways.

- **Boundary control.** The simulator's rod base swings 14.05 °C (0.88 of T<sub>b</sub>), 8 s behind the setpoint; our T1 swings 6.46 °C (0.40), 38 s behind, although our TEC reaches 0.97 of T<sub>b</sub>, 12 s behind. The simulator controls its rod base directly, while our controller holds the plate and about 60 % of the swing is lost between the plate and the first hole. That is boundary control, not heat transport in the rod.
- **Heat transport.** From its own base, the simulator's oscillation decays faster and lags more: B5/B1 = 0.277 against our 0.322, and 1.19 against 1.05 rad at T5. The same unweighted semi-infinite fit gives κ = 7.08 × 10<sup>−5</sup> m²/s for its built-in aluminium, close to the handbook value, and 8.98 × 10<sup>−5</sup> m²/s for our rod. This is our κ excess seen from the other side.

The analytical means are the weak point: at T2 to T5 they sit 0.19 to 0.49 °C below the measured ones, most likely because T<sub>∞</sub> came from the 09:30 baseline while the rod mean was still creeping up.

**Conclusion.** The rod behaves like a one-dimensional fin with axial diffusion and linear side loss. One pair, κ = (9.26 ± 0.15) × 10<sup>−5</sup> m²/s and ν = (1.76 ± 0.12) × 10<sup>−3</sup> s<sup>−1</sup>, describes the amplitude decay and phase lag at five sensors and seven periods (χ² = 7.5 for 12), the mean profile implies the same heat loss, and the 300 s histories are reproduced to about 1 % and 0.02 rad. The limit is the absolute scale: k = 224 ± 4 W/(m K) is 34 % above the 6061-T6 handbook value, and no frequency or residual test can tell a material difference from a common bias. The next measurement I would make is a second rod of certified alloy and known k in the same rig, with the same holes and analysis. If it also reads about 34 % high, the bias is in our apparatus (bead depth and contact in the holes, or ρc); if it reads right, our rod is not the alloy we assumed.
