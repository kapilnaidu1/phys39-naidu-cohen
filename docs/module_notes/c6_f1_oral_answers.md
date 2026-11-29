# C6 / F1 oral questions: our answers

The nine announced questions (course assessment page, "C6 Oral Questions",
also the question bank for F1), answered for our rod. Numbers are from
`data/module_08/part2_parameters.txt`, `characteristic_lengths.txt`,
`stage6_300s.txt` and the fit outputs. Full detail is in
`docs/assessments/final_thermal_transport_analysis.md`.

## 1. How are q and q′ obtained from the measured amplitudes and phases?

Two stages.

- **Per sensor, in time.** For each window, `angstrom_fit.py` fits every
  thermistor with T = a + B cos(ωt + φ) (plus drift and two harmonics) at the
  known forcing ω. That gives an amplitude B and a phase φ for T1 to T5.
- **Along the rod.** ln(Bᵢ/B₁) falls with x and the lag φ₁ − φᵢ grows with x.
  On a semi-infinite rod they are straight lines with slopes −q and +q′. Our
  rod is finite, so we fit both together to cosh(s(L − x))/cosh(sL) with
  s = q + iq′. Each point carries its cycle-to-cycle error plus 1 mm of
  position error.
- Example, 4 Nov 300 s: q = 10.94 ± 0.12 1/m, q′ = 10.27 ± 0.12 1/m.

## 2. Why are both amplitude decay and phase lag needed to separate diffusivity from side heat loss?

From the rod equation, q² − q′² = ν/κ and 2qq′ = ω/κ. Two unknowns (κ and ν)
need two measured numbers. Amplitude alone mixes diffusion and loss: a fast
decay could mean low κ or high ν. The phase lag adds the second equation. With
no side loss q = q′; the loss is what makes amplitude fall faster than phase
builds (q > q′). The steady fin (Module 7) only gives m² = ν/κ, so it cannot
separate k from h; the oscillation can.

## 3. Derive or explain κ = ω/(2qq′) and ν = κ(q² − q′²), including units

- Rod equation: ∂θ/∂t = κ ∂²θ/∂x² − νθ.
- Put in θ = Re[B₀ e^(−sx) e^(iωt)]: iω = κs² − ν, so κs² = ν + iω.
- With s = q + iq′, s² = (q² − q′²) + 2iqq′. Real part: κ(q² − q′²) = ν.
  Imaginary part: 2κqq′ = ω.
- So κ = ω/(2qq′) and ν = κ(q² − q′²).
- Units: ω in s⁻¹, q and q′ in m⁻¹, so κ is s⁻¹/m⁻² = m²/s. ν is
  m²/s · m⁻² = s⁻¹.
- Our values: κ = (9.26 ± 0.15) × 10⁻⁵ m²/s, ν = (1.76 ± 0.12) × 10⁻³ s⁻¹
  (13 windows, χ² 7.5 and 7.2 for 12 dof).

## 4. How are κ and ν converted into aluminium conductivity k and side heat-transfer coefficient h?

- κ = k/(ρc), so k = κρc. With ρ = 2700 kg/m³ and c = 896 J/(kg K) (6061-T6
  handbook values): k = 9.257 × 10⁻⁵ × 2700 × 896 = 224 W/(m K).
  Units: m²/s · kg/m³ · J/(kg K) = W/(m K).
- ν = hP/(ρcA), so h = νρcA/P = νρcR/2. With A/P = R/2 = 3.189 mm:
  h = 1.764 × 10⁻³ × 2700 × 896 × 3.189 × 10⁻³ = 13.6 W/(m² K).
  Units: s⁻¹ · kg/m³ · J/(kg K) · m = W/(m² K).
- Uncertainties: k = 224 ± 4 (fit and geometry 3.6, ρ and c 2.5); h = 13.6 ± 0.9.

## 5. Point to one residual plot or frequency-consistency check. What model failure would it reveal?

- **Residuals:** `docs/figures/module_08/model_compare_sammy_angstrom_live_20261116_090538_480s.png`.
  The model is driven by the measured T1 with κ and ν fixed, nothing fitted.
  T3 to T5 stay within about ±0.15 °C. T2 has a periodic 0.3 °C residual every
  cycle, so T2 behaves as if it were closer to T1 or better coupled. A
  residual that oscillates at the forcing period means a wrong amplitude or
  phase (wrong κ or ν, or a sensor problem); a slow drift means the room
  temperature or the mean heat input is off.
- **Frequency consistency:** κ per window against period (Figure 2, right).
  χ² 7.5 for 12 dof, no trend; 100 s is furthest at +0.8σ. A trend of κ with
  period would reveal a sensor time lag (extra phase growing with ω), an h
  that depends on frequency, or a wrong finite-length treatment.

## 6. Which systematic uncertainty most limits your reported k or h, and why?

- **k:** the common sensor-position error. A common spacing error f scales κ as
  f², so it is the largest assigned part of k's error (about 3.3 of the 4.3
  W/(m K); ρ and c give 2.5, the fit 1.2). The bigger issue is that k is 34 % above the
  6061-T6 handbook value (167), 13σ, and no assigned systematic covers it.
  Spacing would have to be about 22 mm instead of 25.4 mm to explain it; the
  calipers say 25.4. Next suspects: the rod is not 6061-T6, or the effective
  sensor positions are not the hole centres.
- **h:** statistical. ν comes from q² − q′², a small difference of two similar
  numbers, especially at 100 to 200 s. The common position error does not
  affect ν at all (q and q′ scale together). Physically, h is set by the
  airflow around the rod: 13.6 is 1.8 to 2.3 times the still-air estimate
  (6.0 to 7.6), which we put down to the radiator fans next to the TEC.

## 7. How did you quantify the error caused by treating the finite rod as semi-infinite? Why can the answer depend on sensor position?

- Compare the finite insulated-top form cosh(s(L − x))/cosh(sL) with the
  semi-infinite e^(−sx) at each sensor, using the fitted s:
  |finite − semi| / |finite|.
- At T5 (101.6 mm): 0.13 % at 100 s rising to 4.07 % at 480 s. For the mean
  profile (s = m = 4.37 1/m) it is 10.1 %. So we fit with the finite form.
- It depends on position because the finite solution is the direct wave plus
  a wave reflected from the top. Relative to the direct wave the reflection
  is about e^(−2q(L − x)), so it matters more for sensors closer to the top
  and at long periods (small q). At 300 s with our pair: T2 0.20 %, T3 0.52 %,
  T4 1.06 %, T5 1.93 %.

## 8. Define the transverse Biot number for the circular rod. What physical approximation does a small value justify?

- Bi = h(A/P)/k = hR/(2k), the resistance to conduction across the rod over
  the resistance to convection off its surface (Lienhard uses A/P as the
  length). With our numbers it is also (ν/κ)R²/4 = 1.9 × 10⁻⁴.
- Small Bi means the temperature across a cross-section is nearly uniform
  (differences about Bi times the surface-to-air difference, millikelvin here).
  That justifies the one-dimensional model T(x, t) and lets a thermistor in a
  hole stand for the whole slice.

## 9. What phase convention did you use? Why must the phases be unwrapped before fitting q′?

- Each channel is fitted as B cos(ωt + φ). The lag of sensor i is φ₁ − φᵢ,
  positive behind T1, and is unwrapped from T1 outward: add 2π whenever the
  lag would jump down.
- Fitted phases come back in (−π, π]. Example, 4 Nov 300 s:
  φ(T1) = −2.103, φ(T5) = +3.138. The raw difference is −5.24 rad; adding 2π
  gives 1.043 rad, which continues the line from T4 (0.771 rad). Without
  unwrapping, the slope q′ would be wrong by a 2π jump and κ would be garbage.
- Our largest lag is 1.86 rad (T5 at 100 s), under 2π, so the unwrap is not
  ambiguous.

## Short follow-ups

- **H-bridge.** BTS7960. Pin 9 goes to RPWM, pin 10 to LPWM, both enables at
  5 V. The sign of the command picks which input gets PWM and the other is
  held LOW, never both; pin 10 heats on our bench. The bridge switches the
  12 V supply across the TEC.
- **PWM.** `analogWrite` duty 0 to 255 on pins 9 and 10 (about 490 Hz; one
  count is 8 µs of high time). The TEC responds to the average power; its
  thermal time is far longer than the 2 ms PWM period. The command is clamped
  to ±255.
- **Thermistor divider and conversion.** 5 V, 100 kΩ, analog pin, thermistor
  to ground (thermistor is the lower leg). V = ADC × 5/1023,
  R = 100 kΩ × V/(5 − V), then 1/T = 1/298.15 K + ln(R/100 kΩ)/4540 K. The
  sketch averages 500 readings per rod channel (1000 for the TEC) and throws
  away the first 4 after switching channel. Calibration offsets (−0.22 to
  +0.13 °C, common bath 26 Oct) are subtracted in the analysis, not on the
  Arduino.
- **PI anti-windup.** Conditional integration: the integral is updated only if
  the new command would not saturate past ±255 in the direction the error is
  pushing. P mode sets the integral to 0, and changing mode resets it.
- **r.** Cooling commands are multiplied by r = χ_h/χ_c = 0.50127/0.18091 =
  2.771 (Module 4 steady-state °C per PWM count, heating over cooling). The TEC
  cools less per count than it heats, so this makes the loop gain about the
  same in both directions.
- **GUI file checks.** `python3 python/angstrom_gui.py --check-file <run.csv>`
  parses the saved file with the live parser: a record must have exactly 18
  fields, a valid run_state and control mode. It counts valid, malformed and
  duplicated records, missing records (gaps longer than 1.5 × 500 ms),
  restarts (time going backwards) and BOOT lines, and lists the segments.
- **Why T1 and not the setpoint or TEC?** The boundary condition of the rod
  equation is the measured temperature at x = 0. T1 lags the TEC by 26 s and
  swings only 0.40 of the requested amplitude at 300 s, so the setpoint would
  give wrong q and q′. Everything is referenced to T1.
- **Reproducibility.** `python3 python/analysis/reproduce_c6.py` reruns every
  fit and figure from the raw files in about 2 minutes and reports any output
  that differs from the commit; on a fresh clone nothing differs.
