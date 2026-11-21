#!/usr/bin/env python3
"""
Phys 39 Module 8, A5 figures (Naidu). Naidu / Cohen

    python3 python/analysis/a5_naidu_figures.py

Fig 1  control: setpoint, TEC and PWM over 3 settled cycles for feedforward,
       P and PI at 100 s (2 Nov), and PI at 200 s (16 Nov) and 300 s (4 Nov).
       Windows and tracking numbers from angstrom_tracking.py (the last 3
       cycles of each window are drawn; the numbers are for the whole window).
Fig 2  characteristic lengths 1/q, 1/q', 1/m against period: points from
       characteristic_lengths.csv (13 windows), curves from the chosen pair.
Fig 3  spatial decay: ln(B/B1) and phase lag behind T1 against x for one
       window per production period (100, 200, 300, 400, 480 s), with the
       finite insulated-tip prediction from the chosen pair; and the
       finite-rod kappa of every window against period with the combined value.
Fig 4  matched 300 s comparison: measured T1..T5 (4 Nov, cycles 2 to 7), the
       analytic finite-rod theory driven by the measured T1 (as stage6_300s.py)
       and the course simulator (as stage6_300s_sim.py), each aligned on its own
       requested setpoint, two cycles.

Calibration offsets are applied in memory; no data file is changed.
Output: docs/figures/module_08/a5_naidu_fig1_control.png ... fig4_matched.png
        data/module_08/a5_naidu_figures.txt (the numbers drawn on the figures)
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
import angstrom_tracking as trk          # noqa: E402
import stage6_300s as s6                 # noqa: E402
import stage6_300s_sim as s6sim          # noqa: E402
from angstrom_windows import WINDOWS, CROSS_CHECK   # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
D8 = os.path.join(REPO, "data", "module_08")
FIG = os.path.join(REPO, "docs", "figures", "module_08")
L = 0.2819
XS = np.array([0.0, 25.4, 50.8, 76.2, 101.6]) / 1000
SENS = ["T1_C", "T2_C", "T3_C", "T4_C", "T5_C"]
SCOL = {"T1_C": "#1f77b4", "T2_C": "#ff7f0e", "T3_C": "#2ca02c", "T4_C": "#9467bd", "T5_C": "#8c564b"}


def pair():
    """Chosen pair from characteristic_lengths.txt: kappa, nu and their total errors."""
    s = open(os.path.join(D8, "characteristic_lengths.txt")).read()
    k = re.search(r"kappa = ([\d.]+) \+/- ([\d.]+) \(stat\) 1e-5 m2/s, chi2", s)
    n = re.search(r"nu = ([\d.]+) \+/- ([\d.]+) \(stat\) 1e-3 1/s", s)
    kt = re.search(r"kappa = [\d.]+ \+/- [\d.]+ \(stat\) \+/- [\d.]+ \(positions, common\) = [\d.]+ \+/- ([\d.]+)", s)
    nt = re.search(r"nu    = [\d.]+ \+/- [\d.]+ \(stat\) \+/- [\d.]+ \(positions, common\) = [\d.]+ \+/- ([\d.]+)", s)
    return (float(k.group(1)) * 1e-5, float(kt.group(1)) * 1e-5,
            float(n.group(1)) * 1e-3, float(nt.group(1)) * 1e-3, float(k.group(2)) * 1e-5)


def H(x, kap, nu, w):
    s = np.sqrt((nu + 1j * w) / kap)
    return np.cosh(s * (L - x)) / np.cosh(s * L)


# ---------------------------------------------------------------- fig 1
FIG1 = [("2 Nov OL 100 s", "Feedforward (open loop)\n100 s, 2 Nov"),
        ("2 Nov P 100 s", "P, Kp 12\n100 s, 2 Nov"),
        ("2 Nov PI 100 s", "PI, Kp 12, Ki 0.2\n100 s, 2 Nov"),
        ("16 Nov PI 200 s", "PI, Kp 12, Ki 0.2\n200 s, 16 Nov"),
        ("4 Nov PI 300 s", "PI, Kp 12, Ki 0.2\n300 s, 4 Nov")]


def fig1(off):
    spec = {w[0]: w for w in trk.WINDOWS}
    fig, ax = plt.subplots(2, 5, figsize=(16, 6.8), sharey="row",
                           gridspec_kw={"height_ratios": [2.2, 1]})
    print("Fig 1: control windows (numbers for the whole window, from angstrom_tracking.tracking)")
    print(f"{'window':<16} {'t0..t1 (s)':>16} {'cyc':>3} {'drawn (s)':>16} {'mean TEC':>8} {'B/Tb':>6} "
          f"{'lag (s)':>7} {'RMS err':>7} {'PWM range':>11} {'T1 B/Tb':>7}")
    for j, (lab, title) in enumerate(FIG1):
        label, rel, mode, P, t_end, ncyc, kp, ki = spec[lab]
        d = trk.tracking(label, rel, mode, P, t_end, ncyc, kp, ki, off)
        cols = trk.load(os.path.join(REPO, "data", rel))
        t = cols["t"]
        seg = trk.segment(cols, mode, P)
        a, b = d["t1"] - 3 * P, d["t1"]
        sel = seg[(t[seg] >= a) & (t[seg] <= b)]
        tc = (t[sel] - a) / P
        ax[0, j].plot(tc, cols["setpoint_C"][sel], color="0.45", ls="--", lw=1.2, label="setpoint")
        ax[0, j].plot(tc, cols["TEC_C"][sel] - off["TEC_C"], color="k", lw=1.3, label="TEC (base)")
        ax[0, j].plot(tc, cols["T1_C"][sel] - off["T1_C"], color=SCOL["T1_C"], lw=1.1, label="T1 (rod, x = 0)")
        ax[1, j].plot(tc, cols["signed_pwm"][sel], color="#B03A2E", lw=1)
        for yy in (255, -255):
            ax[1, j].axhline(yy, color="0.6", lw=0.7, ls=":")
        ax[1, j].axhline(0, color="0.8", lw=0.6)
        ax[0, j].set_title(f"{title}\nB/Tb {d['ratio']:.2f}, lag {d['lag_s']:.1f} s, "
                           f"mean error {d['mean_err']:+.2f} °C", fontsize=9)
        for k in (0, 1):
            ax[k, j].grid(alpha=0.3)
            ax[k, j].set_xlim(0, 3)
            ax[k, j].set_xticks([0, 1, 2, 3])
        ax[1, j].set_xlabel("time (cycles)")
        print(f"{lab:<16} {d['t0']:7.1f}..{d['t1']:7.1f} {d['ncyc']:3d} {a:7.1f}..{b:7.1f} {d['mean_tec']:8.2f} "
              f"{d['ratio']:6.3f} {d['lag_s']:7.1f} {d['rms_err']:7.2f} {d['pwm_lo']:5.0f}..{d['pwm_hi']:<5.0f} "
              f"{d['t1_ratio']:7.3f}")
    ax[0, 0].set_ylabel("temperature (°C)")
    ax[1, 0].set_ylabel("PWM (counts)")
    ax[1, 0].set_ylim(-280, 280)
    ax[0, 0].legend(fontsize=7.5, loc="upper right", framealpha=0.95)
    fig.suptitle("Boundary control: requested setpoint 40 + 16 sin(2πt/τ) °C, measured TEC and T1, and the applied "
                 "PWM (±255 is the clamp). Three settled cycles each; offsets applied.", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "a5_naidu_fig1_control.png"), dpi=140)
    plt.close(fig)


# ---------------------------------------------------------------- fig 2
def fig2(kap, skt, nu, snt):
    rows = list(csv.DictReader(open(os.path.join(D8, "characteristic_lengths.csv"))))
    Tg = np.linspace(100, 500, 201)
    rng = np.random.default_rng(1)
    ks = rng.normal(kap, skt, 2000)
    ns = rng.normal(nu, snt, 2000)

    def curves(k, n):
        w = 2 * np.pi / Tg
        s = np.sqrt((n + 1j * w) / k)
        return 1 / s.real, 1 / s.imag, np.full_like(Tg, np.sqrt(k / n))

    cen = curves(kap, nu)
    draws = np.array([curves(k, n) for k, n in zip(ks, ns) if n > 0])
    lo, hi = np.percentile(draws, [16, 84], axis=0)
    fig, ax = plt.subplots(figsize=(9.5, 6))
    sty = [("1/q, amplitude falls by e", "#1F4E79", "o", "q_1_m", "sq"),
           ("1/q′, one radian of phase", "#C0392B", "s", "qp_1_m", "sqp"),
           ("1/m, mean falls by e", "#2E7D32", "^", "m_1_m", "sm")]
    jit = {"2 Nov": -6, "4 Nov": -2, "10 Nov": 2, "11 Nov": 6, "16 Nov": 10, "18 Nov": 0}
    for i, (lab, col, mk, key, skey) in enumerate(sty):
        ax.fill_between(Tg, lo[i] * 1000, hi[i] * 1000, color=col, alpha=0.15, lw=0)
        ax.plot(Tg, cen[i] * 1000, color=col, lw=1.6, label=f"{lab}: from κ and ν")
        for r in rows:
            v, s = float(r[key]), float(r[skey])
            day = " ".join(r["window"].split(" ")[:2])
            ax.errorbar(float(r["period_s"]) + jit[day], 1000 / v, yerr=1000 * s / v ** 2, fmt=mk, color=col,
                        ms=5, mfc="white" if int(r["cycles"]) < 5 else col, capsize=2, lw=1)
    ax.errorbar([], [], fmt="o", color="0.3", ms=5, label="fitted, one point per window")
    ax.errorbar([], [], fmt="o", color="0.3", mfc="white", ms=5, label="fewer than 5 settled cycles")
    ax.axhline(L * 1000, color="k", ls="--", lw=1)
    ax.text(105, L * 1000 + 4, f"rod length L = {L * 1000:.1f} mm (T1 hole to tip)", fontsize=8)
    ax.axhline(1000 / 4.117, color="#2E7D32", ls=":", lw=1)
    ax.text(330, 1000 / 4.117 + 5, "Module 7 full-length 1/m = 243 mm", fontsize=8, color="#2E7D32")
    ax.text(498, 14, "480 s runs stand in for 500 s", fontsize=7, ha="right", color="#555555")
    ax.set_xticks([100, 200, 300, 400, 500])
    ax.set_xlim(85, 515)
    ax.set_ylim(0, 330)
    ax.set_xlabel("forcing period τ (s)")
    ax.set_ylabel("length (mm)")
    ax.set_title(f"Characteristic lengths: κ = {kap * 1e5:.2f} ± {skt * 1e5:.2f} × 10⁻⁵ m²/s, "
                 f"ν = {nu * 1e3:.2f} ± {snt * 1e3:.2f} × 10⁻³ s⁻¹ (13 windows); bands 1σ", fontsize=9.5)
    ax.legend(fontsize=8, loc="center right")
    ax.grid(True, color="#E4E4E4")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "a5_naidu_fig2_lengths.png"), dpi=150)
    plt.close(fig)
    print("\nFig 2: theory at 100, 200, 300, 400, 500 s (mm): 1/q, 1/q', 1/m")
    for P in (100, 200, 300, 400, 500):
        i = np.argmin(abs(Tg - P))
        print(f"  {P} s: {cen[0][i] * 1000:.1f}, {cen[1][i] * 1000:.1f}, {cen[2][i] * 1000:.0f}")


# ---------------------------------------------------------------- fig 3
FIG3 = ["16 Nov 100 s", "16 Nov 200 s", "4 Nov 300 s", "18 Nov 400 s", "16 Nov 480 s"]
PCOL = {100: "#1f77b4", 200: "#ff7f0e", 300: "#2ca02c", 400: "#9467bd", 480: "#8c564b"}


def read_fit(name):
    d = {r["channel"]: r for r in csv.DictReader(open(os.path.join(D8, name)))}
    B = np.array([float(d[c]["B_C"]) for c in SENS])
    sB = np.array([float(d[c]["sB_C"]) for c in SENS])
    ph = np.array([float(d[c]["phi_rad"]) for c in SENS])
    sph = np.array([float(d[c]["sphi_rad"]) for c in SENS])
    lag = np.unwrap(ph[0] - ph)
    lag -= 2 * np.pi * np.round(lag[0] / (2 * np.pi))
    return B, sB, lag, sph


def fig3(kap, skt, nu, kstat):
    byl = {w[0]: w for w in WINDOWS}
    fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
    xg = np.linspace(0, 0.11, 100)
    print("\nFig 3: one window per production period; prediction from the chosen pair (finite insulated tip)")
    print(f"{'window':<14} {'B5/B1 meas':>10} {'pred':>6} {'lag T5 meas (rad)':>17} {'pred':>6}")
    for lab in FIG3:
        _, name, ncyc, _ = byl[lab]
        P = float(re.search(r"_(\d+)s\.csv$", name).group(1))
        w = 2 * np.pi / P
        B, sB, lag, sph = read_fit(name)
        col = PCOL[int(P)]
        h = H(xg, kap, nu, w)
        hx = H(XS, kap, nu, w)
        ax[0].errorbar(XS * 1000, np.log(B / B[0]), yerr=sB / B, xerr=[0, 1, 1, 1, 1], fmt="o", color=col,
                       ms=5, capsize=2, label=f"{int(P)} s ({lab.split(' ')[0]} {lab.split(' ')[1]}, {ncyc} cycles)")
        ax[0].plot(xg * 1000, np.log(np.abs(h)), color=col, lw=1.2)
        ax[1].errorbar(XS * 1000, lag, yerr=sph, xerr=[0, 1, 1, 1, 1], fmt="s", color=col, ms=5, capsize=2)
        ax[1].plot(xg * 1000, -np.unwrap(np.angle(h)), color=col, lw=1.2)
        print(f"{lab:<14} {B[4] / B[0]:10.3f} {abs(hx[4]):6.3f} {lag[4]:17.3f} {-np.angle(hx[4]):6.3f}")
    ax[0].set_xlabel("x from T1 (mm)")
    ax[0].set_ylabel("ln(B / B₁)")
    ax[0].set_title("Amplitude decay (points: common time fit; lines: one κ, ν)", fontsize=9.5)
    ax[0].legend(fontsize=7.5, loc="lower left")
    ax[1].set_xlabel("x from T1 (mm)")
    ax[1].set_ylabel("phase lag behind T1 (rad)")
    ax[1].set_title("Phase lag (unwrapped)", fontsize=9.5)
    for a in ax[:2]:
        a.grid(alpha=0.3)

    rows = list(csv.DictReader(open(os.path.join(D8, "characteristic_lengths.csv"))))
    jit = {"2 Nov": -6, "4 Nov": -2, "10 Nov": 2, "11 Nov": 6, "16 Nov": 10, "18 Nov": 0}
    ax[2].axhspan((kap - skt) * 1e5, (kap + skt) * 1e5, color="#2E7D32", alpha=0.12, lw=0,
                  label=f"combined {kap * 1e5:.2f} ± {skt * 1e5:.2f} (total)")
    ax[2].axhspan((kap - kstat) * 1e5, (kap + kstat) * 1e5, color="#2E7D32", alpha=0.25, lw=0,
                  label=f"± {kstat * 1e5:.2f} statistical")
    ax[2].axhline(kap * 1e5, color="#2E7D32", lw=1)
    for r in rows:
        day = " ".join(r["window"].split(" ")[:2])
        P = float(r["period_s"])
        ax[2].errorbar(P + jit[day], float(r["kappa_m2_s"]) * 1e5, yerr=float(r["skappa"]) * 1e5, fmt="o",
                       color=PCOL[int(P)] if int(P) in PCOL else "0.3", ms=5, capsize=2,
                       mfc="white" if int(r["cycles"]) < 5 else None)
    # 17 Nov 400 s: cross-check only (angstrom_finite_sammy_angstrom_live_20261117_162612.txt)
    xt = open(os.path.join(D8, "angstrom_finite_sammy_angstrom_live_20261117_162612.txt")).read()
    kx = re.search(r"finite rod\s+[\d.]+±[\d.]+\s+[\d.]+±[\d.]+\s+([\d.]+)±([\d.]+)", xt)
    ax[2].errorbar(400 + 8, float(kx.group(1)), yerr=float(kx.group(2)), fmt="x", color="0.35", ms=6,
                   capsize=2, label=f"17 Nov 400 s, cross-check only ({kx.group(1)})")
    ax[2].errorbar([], [], fmt="o", color="0.3", ms=5, label="180 and 240 s (extra periods)")
    ax[2].set_xticks([100, 200, 300, 400, 480])
    ax[2].set_xticks([180, 240], minor=True)
    ax[2].set_xlim(80, 500)
    ax[2].set_xlabel("forcing period τ (s)")
    ax[2].set_ylabel("κ, finite-rod fit (10⁻⁵ m²/s)")
    ax[2].set_title("κ per window (13 windows, χ² 7.5 for 12)", fontsize=9.5)
    ax[2].legend(fontsize=7.5, loc="upper right")
    ax[2].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "a5_naidu_fig3_spatial.png"), dpi=140)
    plt.close(fig)


# ---------------------------------------------------------------- fig 4
def fig4():
    e = s6sim.load_exp()
    sm = s6sim.load_sim()
    P, w = s6sim.P, s6sim.W
    kap, nu = s6.chosen_pair()
    m = np.sqrt(nu / kap)
    a0, B0, phi0, _ = s6.cfit(e["t"], e["T1_C"], w)
    hx = H(XS, kap, nu, w)
    A, ph = np.abs(hx), -np.unwrap(np.angle(hx))
    mean_th = s6.TINF + (a0 - s6.TINF) * np.cosh(m * (L - XS)) / np.cosh(m * L)
    pe = s6sim.cfit(e["t"], e["setpoint_C"])[2]
    ps = s6sim.cfit(sm["t"], sm["setpoint_C"])[2]
    te = e["t"] + pe / w
    te = te - P * np.ceil(te.min() / P)
    ts = sm["t"] + ps / w
    ts = ts - P * np.ceil(ts.min() / P)
    se = (te >= 0) & (te <= 2 * P)
    ss = (ts >= 0) & (ts <= 2 * P)
    simc = ["rod_x0mm_C", "rod_x25.4mm_C", "rod_x50.8mm_C", "rod_x76.2mm_C", "rod_x101.6mm_C"]
    fig, ax = plt.subplots(6, 1, figsize=(10, 13), sharex=True)
    ax[0].plot(te[se], e["setpoint_C"][se], color="0.45", ls="--", lw=1.2, label="setpoint")
    ax[0].plot(te[se], e["TEC_C"][se], "C0", lw=1.4, label="measured TEC (controlled)")
    ax[0].plot(ts[ss], sm["T0_C"][ss], "C3", lw=1.4, label="simulator T0 at rod base (controlled)")
    ax[0].set_title("boundary", fontsize=9)
    ax[0].legend(fontsize=7.5, ncol=3, loc="upper right")
    print("\nFig 4: 300 s, amplitude B (C) and lag behind the setpoint (s); theory driven by measured T1")
    print(f"{'sensor':>6} {'x (mm)':>6} | {'meas B':>6} {'lag':>6} | {'theory B':>8} {'lag':>6} | {'sim B':>6} {'lag':>6}")
    for i, c in enumerate(SENS):
        th = mean_th[i] + B0 * A[i] * np.cos(w * e["t"] + phi0 - ph[i])
        a = ax[i + 1]
        a.plot(te[se], e[c][se], color="C0", lw=1.5, label="measured")
        a.plot(te[se], th[se], color="k", ls="--", lw=1.2, label="theory (κ, ν; driven by measured T1)")
        a.plot(ts[ss], sm[simc[i]][ss], color="C3", lw=1.4, label="course simulator")
        fm = s6sim.cfit(e["t"], e[c])
        ft = s6sim.cfit(e["t"], th)
        fs = s6sim.cfit(sm["t"], sm[simc[i]])
        lm, lt, ls_ = [((p0 - f[2]) % (2 * np.pi)) / w for p0, f in ((pe, fm), (pe, ft), (ps, fs))]
        a.set_title(f"{c[:2]}, x = {XS[i] * 1000:.1f} mm:  B measured {fm[1]:.2f}, theory {ft[1]:.2f}, "
                    f"simulator {fs[1]:.2f} °C;  lag {lm:.0f}, {lt:.0f}, {ls_:.0f} s", fontsize=9)
        print(f"{c[:2]:>6} {XS[i] * 1000:6.1f} | {fm[1]:6.2f} {lm:6.1f} | {ft[1]:8.2f} {lt:6.1f} | {fs[1]:6.2f} {ls_:6.1f}")
    ax[1].legend(fontsize=7.5, ncol=3, loc="upper right")
    for a in ax:
        a.set_ylabel("°C")
        a.grid(alpha=0.3)
    ax[-1].set_xlabel("time from a setpoint maximum (s), two cycles")
    fig.suptitle("300 s, PI: measured (4 Nov, cycles 2 to 7), analytic finite-rod theory and the course TEC-rod "
                 "simulator,\neach aligned on its own requested setpoint", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "a5_naidu_fig4_matched.png"), dpi=130)
    plt.close(fig)


def main():
    off = trk.offsets()
    kap, skt, nu, snt, kstat = pair()
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("python3 python/analysis/a5_naidu_figures.py\n")
        print(f"Chosen pair (characteristic_lengths.txt): kappa {kap:.4e} +/- {skt:.1e} m2/s (total), "
              f"+/- {kstat:.1e} (stat); nu {nu:.4e} +/- {snt:.1e} 1/s\n")
        fig1(off)
        fig2(kap, skt, nu, snt)
        fig3(kap, skt, nu, kstat)
        fig4()
    text = buf.getvalue()
    print(text)
    with open(os.path.join(D8, "a5_naidu_figures.txt"), "w") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
