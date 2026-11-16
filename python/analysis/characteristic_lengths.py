#!/usr/bin/env python3
"""
Phys 39 Module 8, Stage 6: characteristic-length plot from our own data.
Naidu / Cohen

    python3 python/analysis/characteristic_lengths.py

Step 1, fitted lengths per retained window:
  1/q and 1/q' from the finite insulated-tip fit of B_i and phi_i
  (angstrom_finite_fit.py method, position error 1 mm in quadrature for T2..T5).
  The finite fit is used for every window: at 100 to 240 s it agrees with the
  semi-infinite fit within the errors, at 300 and 480 s the tip changes q by
  1 to 4 %, which is as large as the point errors (part2_parameters.txt).
  1/m from the window's own mean-profile fit (angstrom_mean_profile.py method)
  without T2, whose mean is off on 10 Nov (+1.2 C) and 11 Nov (+0.35 C);
  leaving T2 out moves the 2 and 4 Nov values by 0.01 1/m or less.
Step 2, parameters: kappa and nu per window, weighted per period and over all
  nine windows. The chosen pair is the weighted mean of the finite-rod fits;
  its total error adds the common position, L and D systematic from the Monte
  Carlo in part2_parameters.txt (total^2 - stat^2; same window weights as here).
Curves: 1/m = sqrt(kappa/nu), q + i q' = sqrt((nu + i w)/kappa), root with
  q > 0, for periods 100 to 500 s; band = 16 to 84 % of 4000 draws of
  (kappa, nu) from independent normals with the total errors.

Output: data/module_08/characteristic_lengths.txt and .csv
        docs/figures/module_08/characteristic_lengths.png
"""

import csv
import io
import os
import re
import sys
from contextlib import redirect_stdout

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import angstrom_finite_fit as ff      # noqa: E402
import angstrom_mean_profile as mp    # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
D8 = os.path.join(REPO, "data", "module_08")
FIG = os.path.join(REPO, "docs", "figures", "module_08")
L, SL = 0.2819, 0.0013
ROOM = {"20261102": 22.53, "20261104": 27.10, "20261110": 24.28, "20261111": 24.37}
WINDOWS = [   # label, fit csv (angstrom_fit output), settled cycles
    ("2 Nov 100 s", "angstrom_fit_angstrom_live_20261102_094506_PI_100s.csv", 5),
    ("10 Nov 100 s", "angstrom_fit_sammy_angstrom_live_20261110_164057_PI_100s.csv", 3),
    ("4 Nov 180 s", "angstrom_fit_angstrom_live_20261104_092527_PI_180s.csv", 5),
    ("4 Nov 240 s", "angstrom_fit_angstrom_live_20261104_092527_PI_240s.csv", 5),
    ("10 Nov 240 s", "angstrom_fit_sammy_angstrom_live_20261110_164057_PI_240s.csv", 6),
    ("4 Nov 300 s", "angstrom_fit_angstrom_live_20261104_110306_PI_300s.csv", 6),
    ("2 Nov 480 s", "angstrom_fit_angstrom_live_20261102_094506_PI_480s.csv", 5),
    ("10 Nov 480 s", "angstrom_fit_sammy_angstrom_live_20261110_164057_PI_480s.csv", 3),
    ("11 Nov 480 s", "angstrom_fit_angstrom_live_20261111_094735_PI_480s.csv", 6),
]
M7 = (4.117, 0.07)


def wmean(v, s):
    w = 1 / np.asarray(s) ** 2
    m = np.sum(w * v) / np.sum(w)
    return m, np.sqrt(1 / np.sum(w)), float(np.sum(w * (np.asarray(v) - m) ** 2))


def mc_sys(fname="part2_parameters.txt"):
    """Nine-window weighted means from a part2_parameters output, with the common
    geometry systematic sqrt(total^2 - stat^2). part2_parameters.txt uses the same
    position weighting as this script (so its means equal ours);
    part2_parameters_measurement.txt is the measurement-only weighting check."""
    s = open(os.path.join(D8, fname)).read()
    out = {}
    for name in ("kappa", "nu"):
        m = re.search(rf"over all nine windows.*?\n\s+{name}\s+([\d.]+)\s+stat ([\d.]+)\s+total ([\d.]+)",
                      s, re.S)
        st, tot = float(m.group(2)), float(m.group(3))
        out[name] = (float(m.group(1)), st, tot, np.sqrt(max(tot ** 2 - st ** 2, 0)))
    return out


def lengths(kap, nu, T):
    w = 2 * np.pi / T
    s = np.sqrt((nu + 1j * w) / kap)
    s = np.where(s.real < 0, -s, s)
    return 1 / s.real, 1 / s.imag, np.sqrt(kap / nu) * np.ones_like(T)


def main():
    dxv = np.array([0.0, 1e-3, 1e-3, 1e-3, 1e-3])
    sem, dxm = mp.cal_sem(), mp.pos_err()
    use = np.array([True, False, True, True, True])
    rows = []
    for label, name, ncyc in WINDOWS:
        path = os.path.join(D8, name)
        P = float(re.search(r"_(\d+)s\.csv$", name).group(1))
        w = 2 * np.pi / P
        x, B, sB, phi, sphi = ff.load(path)
        q, sq, qp, sqp, k, sk, nu, snu, chi2, dof = ff.fit(x, B, sB, phi, sphi, w, L, dxv, True)
        xm, am, sa = mp.load(path)
        s_a = np.sqrt(np.nan_to_num(sa) ** 2 + sem ** 2)
        date = re.search(r"(2026\d{4})_", name).group(1)
        p, e, c2m, dofm, res, _ = mp.fit(xm, am, s_a, dxm, L, ROOM[date], use)
        m = p[1] / L
        sm = m * np.hypot(e[1] / p[1], SL / L)
        rows.append(dict(label=label, name=name, P=P, ncyc=ncyc, q=q, sq=sq, qp=qp, sqp=sqp,
                         kap=k, skap=sk, nu=nu, snu=snu, chi2=chi2, dof=dof, m=m, sm=m and sm,
                         chi2m=c2m, dofm=dofm, Tinf=ROOM[date]))
    sysd = mc_sys()
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("python3 python/analysis/characteristic_lengths.py\n")
        print(f"L = {L * 1000:.1f} +/- {SL * 1000:.1f} mm. Finite insulated-tip fits of B and phi "
              "(1 mm position error, T2..T5); mean profile without T2.\n")
        print("Step 1: fitted lengths per window")
        print(f"{'window':<13} {'cyc':>3} {'q (1/m)':>12} {'1/q (mm)':>12} {'q_p (1/m)':>12} {'1/q_p (mm)':>12} "
              f"{'m (1/m)':>11} {'1/m (mm)':>11} {'chi2 amp+ph':>11} {'chi2 mean':>9}")
        for r in rows:
            print(f"{r['label']:<13} {r['ncyc']:3d} {r['q']:6.2f}+/-{r['sq']:4.2f} "
                  f"{1000 / r['q']:6.1f}+/-{1000 * r['sq'] / r['q'] ** 2:4.1f} "
                  f"{r['qp']:6.2f}+/-{r['sqp']:4.2f} {1000 / r['qp']:6.1f}+/-{1000 * r['sqp'] / r['qp'] ** 2:4.1f} "
                  f"{r['m']:5.2f}+/-{r['sm']:4.2f} {1000 / r['m']:5.0f}+/-{1000 * r['sm'] / r['m'] ** 2:4.0f} "
                  f"{r['chi2']:6.1f}/{r['dof']:<3} {r['chi2m']:6.1f}/{r['dofm']}")
        print("\nStep 2: kappa and nu per window (finite rod)")
        print(f"{'window':<13} {'kappa (1e-5 m2/s)':>18} {'nu (1e-3 1/s)':>14} {'sqrt(nu/kappa)':>15}")
        for r in rows:
            print(f"{r['label']:<13} {r['kap'] * 1e5:10.2f}+/-{r['skap'] * 1e5:4.2f} "
                  f"{r['nu'] * 1e3:8.2f}+/-{r['snu'] * 1e3:4.2f} {np.sqrt(r['nu'] / r['kap']):10.2f}")
        K, sK, cK = wmean([r["kap"] for r in rows], [r["skap"] for r in rows])
        N, sN, cN = wmean([r["nu"] for r in rows], [r["snu"] for r in rows])
        print(f"\nAll nine windows, weighted: kappa = {K * 1e5:.3f} +/- {sK * 1e5:.3f} (stat) 1e-5 m2/s, "
              f"chi2 {cK:.1f}/8; nu = {N * 1e3:.3f} +/- {sN * 1e3:.3f} (stat) 1e-3 1/s, chi2 {cN:.1f}/8")
        print("\nBy period (weighted over days):")
        per = {}
        for P in sorted({r["P"] for r in rows}):
            sub = [r for r in rows if r["P"] == P]
            k, sk, _ = wmean([r["kap"] for r in sub], [r["skap"] for r in sub])
            n, sn, _ = wmean([r["nu"] for r in sub], [r["snu"] for r in sub])
            per[P] = (k, sk, n, sn, len(sub))
            print(f"  {P:5.0f} s ({len(sub)} window{'s' if len(sub) > 1 else ''}): kappa {k * 1e5:.2f} +/- "
                  f"{sk * 1e5:.2f}, nu {n * 1e3:.2f} +/- {sn * 1e3:.2f}; kappa - mean = "
                  f"{(k - K) * 1e5:+.2f} ({(k - K) / sk:+.1f} times that period's error)")
        worst = max(per, key=lambda P: abs(per[P][0] - K) / per[P][1])
        k, sk = per[worst][0], per[worst][1]
        print(f"Most departing period: {worst:.0f} s, kappa {k * 1e5:.2f} +/- {sk * 1e5:.2f}, "
              f"{(k - K) / sk:+.1f} sigma from the nine-window mean.")
        sKs, sNs = sysd["kappa"][3] * 1e-5, sysd["nu"][3] * 1e-3
        sKt, sNt = np.hypot(sK, sKs), np.hypot(sN, sNs)
        print("\nChosen pair (weighted mean of the finite-rod window fits):")
        print(f"  kappa = {K * 1e5:.2f} +/- {sK * 1e5:.2f} (stat) +/- {sKs * 1e5:.2f} (positions, common) "
              f"= {K * 1e5:.2f} +/- {sKt * 1e5:.2f} 1e-5 m2/s")
        print(f"  nu    = {N * 1e3:.2f} +/- {sN * 1e3:.2f} (stat) +/- {sNs * 1e3:.2f} (positions, common) "
              f"= {N * 1e3:.2f} +/- {sNt * 1e3:.2f} 1e-3 1/s")
        meas = mc_sys("part2_parameters_measurement.txt")
        print(f"  Part II Monte Carlo with measurement-only weights (--weighting measurement): kappa "
              f"{meas['kappa'][0]:.3f}, nu {meas['nu'][0]:.3f}. The "
              f"{100 * (K * 1e5 - meas['kappa'][0]) / (K * 1e5):.1f} % kappa difference comes from how the spatial points")
        print("  are weighted: with cycle-to-cycle errors only, chi2 per window is 36 to 590 for 6 dof, so the")
        print("  scatter of the points about the line is not cycle noise; adding the 1 mm position error per")
        print("  point brings chi2 to 10 to 33 for 6 dof. We quote the position-weighted value and carry the")
        print("  common position error as a systematic; the Monte Carlo value lies inside it.")
        mnu = np.sqrt(N / K)
        smnu = 0.5 * mnu * np.hypot(sNt / N, sKt / K)
        ms, sms, cms = wmean([r["m"] for r in rows], [r["sm"] for r in rows])
        sms *= np.sqrt(max(cms / 8, 1.0))
        print(f"\nMean-decay length: from the pair, 1/m = sqrt(kappa/nu) = {1000 / mnu:.0f} mm "
              f"(m = {mnu:.2f} +/- {smnu:.2f} 1/m).")
        print(f"  From the mean profiles: m = {ms:.2f} +/- {sms:.2f} 1/m weighted (chi2 {cms:.0f}/8, error scaled; "
              f"run-to-run sd {np.std([r['m'] for r in rows], ddof=1):.2f}); 1/m = {1000 / ms:.0f} mm.")
        print(f"  Module 7 full-length profile: m = {M7[0]:.3f} +/- {M7[1]:.2f} 1/m, 1/m = {1000 / M7[0]:.0f} mm.")
        print(f"  Heat loss seen by the mean profile: kappa m^2 = {K * ms ** 2 * 1e3:.2f} 1e-3 1/s, against "
              f"nu = {N * 1e3:.2f} +/- {sNt * 1e3:.2f} from the oscillation:")
        print(f"  difference {(N - K * ms ** 2) / sNt:+.1f} sigma, so with the finite-rod fits the two agree; "
              f"Module 7 differs from the pair by {(mnu - M7[0]) / np.hypot(smnu, M7[1]):+.1f} sigma.")
        print("\nCurves at the chosen pair (mm):")
        print(f"{'period (s)':>10} {'1/q':>7} {'1/q_p':>7} {'1/m':>7} {'qL':>6} {'q_pL':>6} {'mL':>6} {'Omega':>6}")
        for T in (100, 200, 300, 400, 500):
            a, b, c = lengths(K, N, np.array([float(T)]))
            print(f"{T:10d} {a[0] * 1000:7.1f} {b[0] * 1000:7.1f} {c[0] * 1000:7.1f} {L / a[0]:6.2f} "
                  f"{L / b[0]:6.2f} {L / c[0]:6.2f} {2 * np.pi / T / N:6.1f}")
        print("Omega = w / nu.")
    text = buf.getvalue()
    print(text)
    with open(os.path.join(D8, "characteristic_lengths.txt"), "w") as fh:
        fh.write(text)
    with open(os.path.join(D8, "characteristic_lengths.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["window", "period_s", "cycles", "q_1_m", "sq", "qp_1_m", "sqp", "inv_q_mm", "inv_qp_mm",
                     "m_1_m", "sm", "inv_m_mm", "kappa_m2_s", "skappa", "nu_1_s", "snu"])
        for r in rows:
            wr.writerow([r["label"], r["P"], r["ncyc"], f"{r['q']:.4f}", f"{r['sq']:.4f}", f"{r['qp']:.4f}",
                         f"{r['sqp']:.4f}", f"{1000 / r['q']:.2f}", f"{1000 / r['qp']:.2f}", f"{r['m']:.4f}",
                         f"{r['sm']:.4f}", f"{1000 / r['m']:.1f}", f"{r['kap']:.4e}", f"{r['skap']:.2e}",
                         f"{r['nu']:.4e}", f"{r['snu']:.2e}"])

    # figure
    Tg = np.linspace(100, 500, 201)
    rng = np.random.default_rng(1)
    kd = rng.normal(K, sKt, 4000)
    nd = rng.normal(N, sNt, 4000)
    nd = np.clip(nd, 1e-5, None)
    bands = {0: [], 1: [], 2: []}
    for kk, nn in zip(kd, nd):
        a, b, c = lengths(kk, nn, Tg)
        bands[0].append(a)
        bands[1].append(b)
        bands[2].append(c)
    curves = lengths(K, N, Tg)
    fig, ax = plt.subplots(figsize=(9.5, 6))
    sty = [("1/q, amplitude decay", "#1F4E79", "o", "q", "sq"),
           ("1/q′, one radian of phase", "#C0392B", "s", "qp", "sqp"),
           ("1/m, mean decay", "#2E7D32", "^", "m", "sm")]
    for i, (lab, col, mk, key, skey) in enumerate(sty):
        lo, hi = np.percentile(np.array(bands[i]), [16, 84], axis=0)
        ax.fill_between(Tg, lo * 1000, hi * 1000, color=col, alpha=0.15, lw=0)
        ax.plot(Tg, curves[i] * 1000, color=col, lw=1.6, label=f"{lab} (theory)")
        for r in rows:
            v, s = r[key], r[skey]
            off = {100: 0, 180: 0, 240: 0, 300: 0, 480: 0}
            jit = {"2 Nov": -6, "4 Nov": 0, "10 Nov": 6, "11 Nov": 12}[r["label"].split(" ")[0] + " "
                                                                         + r["label"].split(" ")[1]]
            ax.errorbar(r["P"] + jit + off.get(r["P"], 0), 1000 / v, yerr=1000 * s / v ** 2, fmt=mk, color=col,
                        ms=5, mfc="white" if r["ncyc"] < 5 else col, capsize=2, lw=1)
    ax.axhline(L * 1000, color="k", ls="--", lw=1)
    ax.text(105, L * 1000 + 4, f"L = {L * 1000:.1f} mm (T1 hole to tip)", fontsize=8)
    ax.axhline(1000 / M7[0], color="#2E7D32", ls=":", lw=1)
    ax.text(330, 1000 / M7[0] + 3, f"Module 7 full-length 1/m = {1000 / M7[0]:.0f} mm", fontsize=8,
            color="#2E7D32")
    ax.axvline(480, color="#999999", lw=0.6, ls=":")
    ax.text(470, 8, "480 s runs\n(used for 500 s)", fontsize=7, ha="right", color="#555555")
    ax.set_xticks([100, 200, 300, 400, 500])
    ax.set_xlim(90, 510)
    ax.set_ylim(0, 330)
    ax.set_xlabel("forcing period τ (s)")
    ax.set_ylabel("length (mm)")
    ax.set_title(f"Characteristic lengths from our data: κ = {K * 1e5:.2f} ± {sKt * 1e5:.2f} × 10⁻⁵ m²/s, "
                 f"ν = {N * 1e3:.2f} ± {sNt * 1e3:.2f} × 10⁻³ s⁻¹\npoints: fitted per run (open symbols: fewer "
                 "than 5 settled cycles); bands: 1σ from κ and ν", fontsize=9)
    ax.legend(fontsize=8, loc="center right")
    ax.grid(True, color="#E4E4E4")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "characteristic_lengths.png"), dpi=150)
    print("Wrote data/module_08/characteristic_lengths.txt/.csv and docs/figures/module_08/characteristic_lengths.png")


if __name__ == "__main__":
    main()
