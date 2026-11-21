"""
Phys 39 Module 8: the retained Angstrom windows, in one place.
Naidu / Cohen

Each window is one settled stretch of one run, fitted by angstrom_fit.py
(output data/module_08/angstrom_fit_<run>_PI_<P>s.csv). Used by
characteristic_lengths.py, part2_parameters.py, angstrom_noT2_check.py and
a5_naidu_figures.py.

    label, fit file, settled cycles kept, room temperature (C)

Room temperature is the mean of T1 to T5 (calibration offsets applied) over
the run's own idle baseline, except where noted:
  16 Nov 090538: idle mean 22.24 C (note says 22.2 C).
  16 Nov 111935: no baseline note; idle mean before the run, 22.77 C, while
                 the rod was still cooling 0.05 C/min after the morning run.
  18 Nov 104629: the note says 24.9 C, but the rod was still cooling from the
                 aborted attempts that morning (0.06 to 0.27 C/min, 2.2 C above
                 the 09:30 baseline). The 09:30 baseline of the same room,
                 22.70 C, is used instead.
Windows (settling rule: every sensor's amplitude within 3 % and phase within
0.05 rad of the previous cycle, no steady trend):
  16 Nov 100 s: cycles 7 to 12 of the 100 s step. Settings were re-sent at
                1032 s (cycle 5), so cycles 5 and 6 are disturbed. One step
                outside the rule: T5 amplitude +3.4 % (0.018 C at 0.53 C) from
                cycle 8 to 9; strictly cycles 9 to 12 (4) pass.
  16 Nov 200 s: cycles 2 to 7 (no hold before the run, cycle 1 is start-up).
  16 Nov 480 s: cycles 2 to 8.
  18 Nov 400 s: cycles 4 to 8, the last five, with a 22 s burst on T3 in
                cycle 4 masked (sammy_angstrom_live_20261118_104629_mask.csv).
                T5 steps -3.9 % and +3.1 % between cycles 5, 6 and 7 (about
                0.09 C), so strictly only cycles 2 to 5 (4) pass. Finite-rod
                kappa of the other 5-cycle windows: cycles 2 to 6 9.45 +/- 0.23,
                3 to 7 9.42 +/- 0.24, 4 to 8 9.29 +/- 0.25 (1e-5 m2/s).
  17 Nov 400 s: cross-check only (cycles 3 to 7; cycle 6 drops 3 to 4 % on
                T2 to T4, strictly 4 cycles pass).
"""

WINDOWS = [
    ("2 Nov 100 s", "angstrom_fit_angstrom_live_20261102_094506_PI_100s.csv", 5, 22.53),
    ("10 Nov 100 s", "angstrom_fit_sammy_angstrom_live_20261110_164057_PI_100s.csv", 3, 24.28),
    ("16 Nov 100 s", "angstrom_fit_sammy_angstrom_live_20261116_090538_PI_100s.csv", 6, 22.24),
    ("4 Nov 180 s", "angstrom_fit_angstrom_live_20261104_092527_PI_180s.csv", 5, 27.10),
    ("16 Nov 200 s", "angstrom_fit_sammy_angstrom_live_20261116_111935_PI_200s.csv", 6, 22.77),
    ("4 Nov 240 s", "angstrom_fit_angstrom_live_20261104_092527_PI_240s.csv", 5, 27.10),
    ("10 Nov 240 s", "angstrom_fit_sammy_angstrom_live_20261110_164057_PI_240s.csv", 6, 24.28),
    ("4 Nov 300 s", "angstrom_fit_angstrom_live_20261104_110306_PI_300s.csv", 6, 27.10),
    ("18 Nov 400 s", "angstrom_fit_sammy_angstrom_live_20261118_104629_PI_400s.csv", 5, 22.70),
    ("2 Nov 480 s", "angstrom_fit_angstrom_live_20261102_094506_PI_480s.csv", 5, 22.53),
    ("10 Nov 480 s", "angstrom_fit_sammy_angstrom_live_20261110_164057_PI_480s.csv", 3, 24.28),
    ("11 Nov 480 s", "angstrom_fit_angstrom_live_20261111_094735_PI_480s.csv", 6, 24.37),
    ("16 Nov 480 s", "angstrom_fit_sammy_angstrom_live_20261116_090538_PI_480s.csv", 7, 22.24),
]

CROSS_CHECK = [
    ("17 Nov 400 s", "angstrom_fit_sammy_angstrom_live_20261117_162612_PI_400s.csv", 5, 22.37),
]
