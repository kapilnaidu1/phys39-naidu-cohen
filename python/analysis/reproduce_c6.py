#!/usr/bin/env python3
"""
Phys 39 Module 8, C6 reproducibility run. Naidu / Cohen

    python3 python/analysis/reproduce_c6.py            (from the repository root)

Re-runs the whole Module 8 analysis from the raw GUI files, in order:

  1. per-window sine fits of T1..T5 (angstrom_fit.py; calibration offsets and
     mask files are applied in memory, the raw files are never changed)
  2. finite insulated-tip rod fits of q and q' (angstrom_finite_fit.py)
  3. mean-temperature profiles (angstrom_mean_profile.py)
  4. kappa, nu, k, h with the Monte Carlo systematic (part2_parameters.py)
  5. the chosen kappa, nu pair and the characteristic lengths (characteristic_lengths.py)
  6. T(x, t) driven by the measured T1, measured against modelled (angstrom_model_compare.py)
  7. the 300 s matched comparisons (stage6_300s.py, stage6_300s_sim.py)
  8. the no-T2 check and the control tracking tables (angstrom_noT2_check.py, angstrom_tracking.py)
  9. the A5 figure groups (a5_naidu_figures.py)

then prints the principal numbers. Takes about 2 minutes. In a git checkout it
ends by listing any output file that differs from the committed version
(there should be none).

Dependencies: Python 3 with numpy, scipy and matplotlib. Tested with
Python 3.10.12, numpy 2.2.6, scipy 1.15.3, matplotlib 3.10.9 (see README.md).
"""

import glob
import os
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D8 = "data/module_08"
OFF = f"{D8}/calibration_rod_run_20261026_112627.csv"
S10 = "data/module_08_sammy/sammy_angstrom_live_20261110_164057"
S16 = "data/module_08_sammy/sammy_angstrom_live_20261116_090538"
S16B = "data/module_08_sammy/sammy_angstrom_live_20261116_111935"
S17 = "data/module_08_sammy/sammy_angstrom_live_20261117_162612"
S18 = "data/module_08_sammy/sammy_angstrom_live_20261118_104629"
M18 = f"{D8}/sammy_angstrom_live_20261118_104629_mask.csv"
FIT = "python/analysis/angstrom_fit.py"


def fitcmd(run, period, cycles, t_end=None, mask=None):
    c = f"{FIT} {run} --mode PI --period {period} --cycles {cycles}"
    if t_end is not None:
        c += f" --t-end {t_end}"
    c += f" --offsets {OFF}"
    if mask:
        c += f" --mask {mask}"
    return c


def f(run, period):
    name = os.path.basename(run)
    if name.endswith(".csv"):
        name = name[:-4]
    return f"{D8}/angstrom_fit_{name}_PI_{period}s.csv"


R02 = f"{D8}/angstrom_live_20261102_094506.csv"
R04 = f"{D8}/angstrom_live_20261104_092527.csv"
R04B = f"{D8}/angstrom_live_20261104_110306.csv"
R11 = f"{D8}/angstrom_live_20261111_094735.csv"

# 1. The retained windows (python/analysis/angstrom_windows.py) and one cross-check.
FITS = [
    fitcmd(R02, 100, 5),
    fitcmd(S10 + ".csv", 100, 3, 6609.818, S10 + "_mask.csv"),
    fitcmd(S16 + ".csv", 100, 6, 1792.7),
    fitcmd(R04, 180, 5, 4337),
    fitcmd(S16B + ".csv", 200, 6, 1642.7),
    fitcmd(R04, 240, 5, 3077),
    fitcmd(S10 + ".csv", 240, 6, 5909.345, S10 + "_mask.csv"),
    fitcmd(R04B, 300, 6, 2687.19),
    fitcmd(S18 + ".csv", 400, 5, 4326.4, M18),
    fitcmd(R02, 480, 5, 5507.21),
    fitcmd(S10 + ".csv", 480, 3, 4228.894, S10 + "_mask.csv"),
    fitcmd(R11, 480, 6, 4013.8),
    fitcmd(S16 + ".csv", 480, 7, 5633.1),
    fitcmd(S17 + ".csv", 400, 5, 4461.2),            # cross-check only
]

THIRTEEN = [f(R02, 100), f(S10, 100), f(S16, 100), f(R04, 180), f(S16B, 200), f(R04, 240),
            f(S10, 240), f(R04B, 300), f(S18, 400), f(R02, 480), f(S10, 480), f(R11, 480), f(S16, 480)]

FF = "python/analysis/angstrom_finite_fit.py"
FINITE = [
    f"{FF} {f(R02, 100)} {f(R02, 480)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(R04, 240)} {f(R04, 180)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(R04B, 300)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(R11, 480)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(S10, 480)} {f(S10, 240)} {f(S10, 100)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(S16, 100)} {f(S16, 480)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(S16B, 200)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(S17, 400)} --length-mm 281.9 --dx-mm 1",
    f"{FF} {f(S18, 400)} --length-mm 281.9 --dx-mm 1",
]

MP = "python/analysis/angstrom_mean_profile.py"
MEAN = [
    f"{MP} " + " ".join(THIRTEEN),
    f"{MP} " + " ".join(THIRTEEN) + " --exclude T2 --tag noT2",
    f"{MP} {f(R11, 480)} --tag 20261111",
]

PARAMS = [
    "python/analysis/part2_parameters.py --draws 2000 --seed 1",
    "python/analysis/part2_parameters.py --draws 2000 --seed 1 --weighting measurement",
    "python/analysis/characteristic_lengths.py",
]

MC = "python/analysis/angstrom_model_compare.py"
COMPARE = [
    f"{MC} {R02} --room 22.53 --window 100:2125.9:2625.9 --window 480:3107.2:5507.2",
    f"{MC} {R04} --room 27.1 --window 240:1877:3077 --window 180:3437:4337",
    f"{MC} {R04B} --room 27.1 --window 300:887.2:2687.2",
    f"{MC} {R11} --room 24.37 --window 480:1133.8:4013.8",
    f"{MC} {S10}.csv --room 24.28 --window 480:2788.9:4228.9 --window 240:4469.3:5909.3"
    f" --window 100:6309.8:6609.8 --mask {S10}_mask.csv",
    f"{MC} {S16}.csv --room 22.24 --window 100:1192.7:1792.7 --window 480:2273.1:5633.1",
    f"{MC} {S16B}.csv --room 22.77 --window 200:442.7:1642.7",
    f"{MC} {S18}.csv --room 22.7 --window 400:2326.4:4326.4 --mask {M18}",
]

FINAL = [
    "python/analysis/stage6_300s.py",
    "python/analysis/stage6_300s_sim.py",
    "python/analysis/angstrom_noT2_check.py",
    "python/analysis/angstrom_tracking.py",
    "python/analysis/a5_naidu_figures.py",
]

STEPS = [("1. per-window sine fits", FITS), ("2. finite-rod fits", FINITE),
         ("3. mean profiles", MEAN), ("4-5. parameters and characteristic lengths", PARAMS),
         ("6. measured against modelled T(x, t)", COMPARE), ("7-9. Stage 6, checks, tracking, figures", FINAL)]


def run(cmd):
    r = subprocess.run([sys.executable] + cmd.split(), cwd=REPO, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        raise SystemExit(f"FAILED: {cmd}")


def principal():
    p2 = open(os.path.join(REPO, D8, "part2_parameters.txt")).read()
    cl = open(os.path.join(REPO, D8, "characteristic_lengths.txt")).read()
    print("\nPrincipal results (data/module_08/part2_parameters.txt, characteristic_lengths.txt)")
    block = p2[p2.index("Weighted means over all"):]
    block = block[:block.index("\n\n")]
    print(block)
    for line in p2.splitlines():
        if line.startswith(("  k = ", "  h = ", "k against literature", "m from nu/kappa", "mL = ")):
            print(line)
    print("\nBy period (stat errors):")
    seg = p2[p2.index("By period"):]
    print("\n".join(seg.splitlines()[1:8]))
    m = re.search(r"Finite-length effect.*?mean profile[^\n]*", p2, re.S)
    if m:
        print("\n" + m.group(0))
    m = re.search(r"Chosen pair.*?\n(?:.*\n){0,3}", cl)
    if m:
        print("\n" + m.group(0).rstrip())


def main():
    t0 = time.time()
    os.chdir(REPO)
    for title, cmds in STEPS:
        print(f"{title} ({len(cmds)} runs)", flush=True)
        for c in cmds:
            run(c)
    principal()
    figs = sorted(p for p in glob.glob(os.path.join(REPO, "docs/figures/module_08/*.png"))
                  if os.path.getmtime(p) >= t0)
    print(f"\nFigures written in this run ({len(figs)}):")
    for p in figs:
        print("  " + os.path.relpath(p, REPO))
    if os.path.isdir(os.path.join(REPO, ".git")):
        # content comparison (git diff), so CRLF line endings from the csv module do not count
        changed = []
        for cmd in (["git", "diff", "--name-only"], ["git", "ls-files", "--others", "--exclude-standard"]):
            r = subprocess.run(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            changed += [l for l in r.stdout.splitlines() if l.strip()]
        print("\nFiles that differ from the committed version: "
              + ("none" if not changed else "\n  " + "\n  ".join(changed)))
    print(f"\nDone in {time.time() - t0:.0f} s.")


if __name__ == "__main__":
    main()
