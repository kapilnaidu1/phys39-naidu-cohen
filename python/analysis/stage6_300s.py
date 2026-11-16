#!/usr/bin/env python3
"""
Phys 39 Module 8, Stage 6 items 3 and 4: theoretical T(x, t) at T1..T5 for the
settled 300 s run, then the measured traces on top. Naidu / Cohen

    python3 python/analysis/stage6_300s.py [--sim <simulator.csv> --sim-cols T0:0,T1:36,...]

Run: data/module_08/angstrom_live_20261104_110306.csv, cycles 2 to 7 of the
300 s step (887.2 to 2687.2 s), room 27.10 C, calibration offsets applied.

Parameters: the chosen pair from characteristic_lengths.py (finite-rod
weighted means). Boundary: a0, B0, phi0 from the common fit of measured T1,
T1 = a0 + B0 cos(w t + phi0). Theory, finite insulated tip (L = 281.9 mm):

  T(x,t) = Tinf + (a0 - Tinf) cosh(m (L - x)) / cosh(m L)
                + B0 A(x) cos(w t + phi0 - phi(x)),
  A(x) exp(-i phi(x)) = cosh(s (L - x)) / cosh(s L),  s = q + i q' = sqrt((nu + i w)/kappa),
  m = sqrt(nu / kappa).

The finite-tip correction to the semi-infinite oscillation is printed for each
sensor; the finite form is used everywhere (it equals the semi-infinite form
where the correction is negligible).

Simulator hook (Stage 6 item 5): nothing is plotted unless --sim is given.
The course simulator CSV is not in the repository yet; pass it with the column
names and their positions in mm (e.g. --sim-cols T0:0,T1:36,T2:84) and the
name of its time column (--sim-time, default t_s). It is shifted in time so
its own setpoint phase matches ours when --sim-setpoint names a setpoint
column; otherwise it is drawn unshifted.

Output: data/module_08/stage6_300s.txt
        docs/figures/module_08/stage6_300s_theory.png
        docs/figures/module_08/stage6_300s_overlay.png
"""

import argparse
import csv
import io
import os
import re
from contextlib import redirect_stdout

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D8 = os.path.join(REPO, "data", "module_08")
FIG = os.path.join(REPO, "docs", "figures", "module_08")
RUN = os.path.join(D8, "angstrom_live_20261104_110306.csv")
OFFSETS = os.path.join(D8, "calibration_rod_run_20261026_112627.csv")
T0, T1W, P, TINF, L = 887.189, 2687.189, 300.0, 27.10, 0.2819
ROD = ["T1_C", "T2_C", "T3_C", "T4_C", "T5_C"]
XS = np.array([0.0, 25.4, 50.8, 76.2, 101.6]) / 1000
COL = {"T1_C": "#1f77b4", "T2_C": "#ff7f0e", "T3_C": "#2ca02c", "T4_C": "#9467bd", "T5_C": "#8c564b"}


def chosen_pair():
    s = open(os.path.join(D8, "characteristic_lengths.txt")).read()
    k = float(re.search(r"kappa = ([\d.]+) \+/- [\d.]+ \(stat\)", s).group(1)) * 1e-5
    n = float(re.search(r"nu    = ([\d.]+) \+/- [\d.]+ \(stat\)", s).group(1)) * 1e-3
    return k, n


def cfit(t, y, w):
    X = np.column_stack([np.ones_like(t), np.cos(w * t), np.sin(w * t)])
    p, *_ = np.linalg.lstsq(X, y, rcond=None)
    return p[0], np.hypot(p[1], p[2]), np.arctan2(-p[2], p[1]), y - X @ p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim")
    ap.add_argument("--sim-cols", default="")
    ap.add_argument("--sim-time", default="t_s")
    ap.add_argument("--sim-setpoint")
    a = ap.parse_args()

    with open(OFFSETS, newline="") as fh:
        off = {f"T{r['channel'][1:]}_C": float(r["offset_C"]) for r in csv.DictReader(fh)
               if r["channel"].startswith("R")}
    with open(RUN, newline="") as fh:
        rows = list(csv.DictReader(fh))
    t = np.array([float(r["time_ms"]) for r in rows]) / 1000
    sel = (t >= T0) & (t <= T1W)
    t = t[sel]
    meas = {c: np.array([float(r[c]) for r in rows])[sel] - off[c] for c in ROD}
    sp = np.array([float(r["setpoint_C"]) for r in rows])[sel]
    w = 2 * np.pi / P
    kap, nu = chosen_pair()
    m = np.sqrt(nu / kap)
    s = np.sqrt((nu + 1j * w) / kap)
    q, qp = s.real, s.imag
    a0, B0, phi0, _ = cfit(t, meas["T1_C"], w)
    H = np.cosh(s * (L - XS)) / np.cosh(s * L)
    Hs = np.exp(-s * XS)
    A, ph = np.abs(H), -np.unwrap(np.angle(H))
    mean_th = TINF + (a0 - TINF) * np.cosh(m * (L - XS)) / np.cosh(m * L)
    theo = {c: mean_th[i] + B0 * A[i] * np.cos(w * t + phi0 - ph[i]) for i, c in enumerate(ROD)}
    fits = {c: cfit(t, meas[c], w) for c in ROD}

    buf = io.StringIO()
    with redirect_stdout(buf):
        print("python3 python/analysis/stage6_300s.py\n")
        print(f"Run angstrom_live_20261104_110306, 300 s, window {T0:.1f} to {T1W:.1f} s (cycles 2 to 7), "
              f"room {TINF:.2f} C, offsets applied")
        print(f"Chosen pair: kappa = {kap:.3e} m2/s, nu = {nu:.3e} 1/s -> m = {m:.3f} 1/m "
              f"(l_mean = {1000 / m:.0f} mm), q = {q:.2f} 1/m (l_amp = {1000 / q:.1f} mm), "
              f"q' = {qp:.2f} 1/m (l_phase = {1000 / qp:.1f} mm)")
        print(f"T1 boundary (common fit): a0 = {a0:.3f} C, B0 = {B0:.3f} C, phi0 = {phi0:+.3f} rad\n")
        print("Finite-tip check, |H_finite / H_semi - 1| at each sensor: "
              + ", ".join(f"{c[:2]} {abs(H[i] / Hs[i] - 1) * 100:.2f} %" for i, c in enumerate(ROD)))
        print("(the finite form is used for every sensor)\n")
        print(f"{'sensor':>6} {'x (mm)':>6} | {'mean meas':>9} {'mean th':>8} {'diff':>6} | {'B meas':>6} "
              f"{'B th':>6} {'ratio':>6} | {'lag meas':>8} {'lag th':>7} {'diff':>6} {'dt meas (s)':>11} "
              f"{'dt th (s)':>9} | {'rms (meas - th)':>15}")
        for i, c in enumerate(ROD):
            am, Bm, pm, _ = fits[c]
            lag_m = (fits["T1_C"][2] - pm) % (2 * np.pi)
            if lag_m > 1.5 * np.pi:
                lag_m -= 2 * np.pi
            lag_t = ph[i]
            rms = np.sqrt(np.mean((meas[c] - theo[c]) ** 2))
            print(f"{c[:2]:>6} {XS[i] * 1000:6.1f} | {am:9.3f} {mean_th[i]:8.3f} {am - mean_th[i]:+6.3f} | "
                  f"{Bm:6.3f} {B0 * A[i]:6.3f} {Bm / (B0 * A[i]):6.3f} | {lag_m:8.3f} {lag_t:7.3f} "
                  f"{lag_m - lag_t:+6.3f} {lag_m / w:11.1f} {lag_t / w:9.1f} | {rms:15.3f}")
        print("\nlag = phase behind T1 (rad), dt = lag / w. diff = measured - theory.")
        x1 = 1 / qp
        B_at = B0 * np.abs(np.cosh(s * (L - x1)) / np.cosh(s * L))
        noise = np.mean([np.sqrt(np.mean(fits[c][3] ** 2)) for c in ROD])
        print(f"\nOne radian of lag is reached at x = l_phase = {x1 * 1000:.0f} mm, inside the sensor span "
              f"(T5 at 101.6 mm). The predicted swing there is {B_at:.2f} C, against a fit residual of "
              f"{noise:.3f} C rms per sensor, so it is resolved.")
        print(f"l_mean = sqrt(kappa / nu) = {1000 / m:.0f} mm does not depend on the period: the time-averaged "
              "part has no d/dt term, so only conduction against side loss sets it.")
        if a.sim:
            print(f"\nSimulator overlay from {a.sim} (columns {a.sim_cols}).")
        else:
            print("\nSimulator overlay: not added yet (no --sim file). Hook ready in this script.")
    text = buf.getvalue()
    print(text)
    with open(os.path.join(D8, "stage6_300s.txt"), "w") as fh:
        fh.write(text)

    # theory only, two cycles
    tt = np.linspace(0, 2 * P, 600)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for i, c in enumerate(ROD):
        y = mean_th[i] + B0 * A[i] * np.cos(w * (tt + T0) + phi0 - ph[i])
        ax.plot(tt, y, color=COL[c], lw=1.6, label=f"{c[:2]}, x = {XS[i] * 1000:.1f} mm")
        ax.axhline(mean_th[i], color=COL[c], lw=0.6, ls=":")
    ax.set_xlabel("time from the start of cycle 2 (s)")
    ax.set_ylabel("predicted temperature (°C)")
    ax.set_title(f"Theory at 300 s from our κ, ν (ℓ_mean {1000 / m:.0f} mm, ℓ_amp {1000 / q:.0f} mm, "
                 f"ℓ_phase {1000 / qp:.0f} mm); boundary = fitted T1", fontsize=10)
    ax.legend(fontsize=8, ncol=5, loc="upper center")
    ax.grid(True, color="#E4E4E4")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "stage6_300s_theory.png"), dpi=150)
    plt.close(fig)

    # overlay
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    for i, c in enumerate(ROD):
        ax.plot(t - T0, meas[c], color=COL[c], lw=1.0, label=f"{c[:2]} measured")
        ax.plot(t - T0, theo[c], color=COL[c], lw=1.2, ls="--")
        ax2.plot(t - T0, meas[c] - theo[c], color=COL[c], lw=0.9)
    if a.sim:
        with open(a.sim, newline="") as fh:
            srows = list(csv.DictReader(fh))
        ts = np.array([float(r[a.sim_time]) for r in srows])
        shift = 0.0
        if a.sim_setpoint:
            ys = np.array([float(r[a.sim_setpoint]) for r in srows])
            _, _, psim, _ = cfit(ts, ys, w)
            _, _, pexp, _ = cfit(t, sp, w)
            shift = ((psim - pexp) / w) % P
        for spec in [x for x in a.sim_cols.split(",") if x]:
            name, xmm = spec.split(":")
            ys = np.array([float(r[name]) for r in srows])
            ax.plot(ts + shift - T0, ys, color="#555555", lw=0.8, ls=":")
            ax.text(ts[-1] + shift - T0, ys[-1], f" sim {name} ({xmm} mm)", fontsize=7)
    ax.plot([], [], "k--", label="theory")
    ax.set_ylabel("°C (offsets applied)")
    ax.set_title("300 s run, cycles 2 to 7: measured (solid) and theory from our κ, ν with measured T1 "
                 "as boundary (dashed)", fontsize=10)
    ax.legend(fontsize=8, ncol=6)
    ax.grid(True, color="#E4E4E4")
    ax2.set_ylabel("measured − theory (°C)")
    ax2.set_xlabel("time in the fit window (s)")
    ax2.grid(True, color="#E4E4E4")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "stage6_300s_overlay.png"), dpi=150)
    print("Wrote data/module_08/stage6_300s.txt, docs/figures/module_08/stage6_300s_theory.png and "
          "stage6_300s_overlay.png")


if __name__ == "__main__":
    main()
