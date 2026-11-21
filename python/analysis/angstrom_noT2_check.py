#!/usr/bin/env python3
"""
Phys 39 Module 8: does T2 move kappa? Refit every retained window with and
without T2. Naidu / Cohen

    python3 python/analysis/angstrom_noT2_check.py

Same finite insulated-tip fit as angstrom_finite_fit.py (1 mm position error
on T2..T5, L = 281.9 mm), once with T1..T5 and once with T1, T3, T4, T5.
T2 has run warm in its mean and slightly large and early in its oscillation
on several days (module_08_angstrom.md sections 8 and 9).

Output: data/module_08/angstrom_noT2_check.txt
"""

import io
import os
import re
import sys
from contextlib import redirect_stdout

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import angstrom_finite_fit as ff                  # noqa: E402
from characteristic_lengths import WINDOWS, wmean, D8, L  # noqa: E402


def main():
    keep = np.array([0, 2, 3, 4])
    dx = np.array([0.0, 1e-3, 1e-3, 1e-3, 1e-3])
    rows = []
    for label, name, ncyc in WINDOWS:
        P = float(re.search(r"_(\d+)s\.csv$", name).group(1))
        w = 2 * np.pi / P
        x, B, sB, phi, sphi = ff.load(os.path.join(D8, name))
        full = ff.fit(x, B, sB, phi, sphi, w, L, dx, True)
        no2 = ff.fit(x[keep], B[keep], sB[keep], phi[keep], sphi[keep], w, L, dx[keep], True)
        rows.append((label, full, no2))
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("python3 python/analysis/angstrom_noT2_check.py\n")
        print("Finite insulated-tip fits, kappa in 1e-5 m2/s, nu in 1e-3 1/s")
        print(f"{'window':<13} {'kappa T1-T5':>13} {'chi2':>8} {'kappa no T2':>13} {'chi2':>8} {'change':>8} "
              f"{'nu T1-T5':>11} {'nu no T2':>11}")
        for label, f, n in rows:
            print(f"{label:<13} {f[4] * 1e5:7.2f}+/-{f[5] * 1e5:4.2f} {f[8]:5.1f}/{f[9]} "
                  f"{n[4] * 1e5:7.2f}+/-{n[5] * 1e5:4.2f} {n[8]:5.1f}/{n[9]} {100 * (n[4] / f[4] - 1):+7.1f}% "
                  f"{f[6] * 1e3:5.2f}+/-{f[7] * 1e3:4.2f} {n[6] * 1e3:5.2f}+/-{n[7] * 1e3:4.2f}")
        K, sK, cK = wmean([r[1][4] for r in rows], [r[1][5] for r in rows])
        K2, sK2, cK2 = wmean([r[2][4] for r in rows], [r[2][5] for r in rows])
        N, sN, _ = wmean([r[1][6] for r in rows], [r[1][7] for r in rows])
        N2, sN2, _ = wmean([r[2][6] for r in rows], [r[2][7] for r in rows])
        nw = len(rows)
        print(f"\nWeighted over {nw} windows: kappa {K * 1e5:.3f} +/- {sK * 1e5:.3f} (chi2 {cK:.1f}/{nw - 1}) with T2, "
              f"{K2 * 1e5:.3f} +/- {sK2 * 1e5:.3f} (chi2 {cK2:.1f}/{nw - 1}) without; change {100 * (K2 / K - 1):+.1f} %")
        print(f"nu {N * 1e3:.2f} +/- {sN * 1e3:.2f} with T2, {N2 * 1e3:.2f} +/- {sN2 * 1e3:.2f} without")
    text = buf.getvalue()
    print(text)
    with open(os.path.join(D8, "angstrom_noT2_check.txt"), "w") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
