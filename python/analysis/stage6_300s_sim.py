"""Stage 6 item 5: one matched 300 s comparison of experiment and the course
TEC-rod simulator (numerical model), aligned on the requested setpoint.

    python3 python/analysis/stage6_300s_sim.py

Experiment: data/module_08/angstrom_live_20261104_110306.csv, PI Kp 12 Ki 0.2,
window 887.2 to 2687.2 s (cycles 2 to 7), calibration offsets applied in memory.
Simulator: data/module_08/simulator/stage6_E300_PI_kp4.71_ki0.0784.csv, PI on its
rod-base sensor T0 (Kp 4.71 %/C, Ki 0.0784 %/(C s), the converted gains),
window 2700 to 4200 s (cycles 10 to 14), rod temperatures read at our five
sensor positions.

Common time fit T = a + B cos(w t + phi). Lags are phi_setpoint - phi_channel,
so both data sets are referenced to their own requested setpoint.
Writes data/module_08/stage6_300s_sim.txt and
docs/figures/module_08/stage6_300s_sim.png.
"""
import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D8 = os.path.join(ROOT, "data", "module_08")
EXP = os.path.join(D8, "angstrom_live_20261104_110306.csv")
SIM = os.path.join(D8, "simulator", "stage6_E300_PI_kp4.71_ki0.0784.csv")
CAL = os.path.join(D8, "calibration_rod_run_20261026_112627.csv")
P = 300.0
W = 2 * np.pi / P
X = [0.0, 25.4, 50.8, 76.2, 101.6]


def cfit(t, y):
    A = np.column_stack([np.ones_like(t), np.cos(W * t), np.sin(W * t)])
    p, *_ = np.linalg.lstsq(A, y, rcond=None)
    return p[0], np.hypot(p[1], p[2]), np.arctan2(-p[2], p[1]), y - A @ p


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def offsets():
    out = {}
    for r in csv.DictReader(open(CAL)):
        ch = r["channel"]
        col = "TEC_C" if ch == "base" else f"T{ch[1:]}_C"
        out[col] = float(r["offset_C"])
    return out


def load_exp():
    off = offsets()
    rows = list(csv.DictReader(open(EXP)))
    t = np.array([float(r["time_ms"]) / 1000 for r in rows])
    m = (t >= 887.2) & (t <= 2687.2)
    d = {"t": t[m]}
    for c in ["setpoint_C", "TEC_C", "T1_C", "T2_C", "T3_C", "T4_C", "T5_C"]:
        y = np.array([float(r[c]) for r in rows])[m]
        d[c] = y - off.get(c, 0.0)
    return d


def load_sim():
    rows = list(csv.DictReader(open(SIM)))
    t = np.array([float(r["t_s"]) for r in rows])
    m = (t >= 2700) & (t <= 4200)
    d = {"t": t[m]}
    for c in rows[0]:
        if c != "t_s":
            d[c] = np.array([float(r[c]) for r in rows])[m]
    return d


def main():
    e, s = load_exp(), load_sim()
    exp_ch = [("setpoint", "setpoint_C"), ("TEC", "TEC_C")] + [(f"T{i+1}", f"T{i+1}_C") for i in range(5)]
    sim_ch = [("setpoint", "setpoint_C"), ("plate", "TEC_plate_C"), ("T0 sensor", "T0_C")] + \
             [(f"x={x:g}", f"rod_x{x:g}mm_C") for x in X]
    fe = {k: cfit(e["t"], e[c]) for k, c in exp_ch}
    fs = {k: cfit(s["t"], s[c]) for k, c in sim_ch}
    Tb = 16.0
    lines = ["Stage 6 item 5: experiment vs course simulator at 300 s (common time fit)",
             f"experiment {os.path.basename(EXP)} 887.2-2687.2 s; simulator {os.path.basename(SIM)} 2700-4200 s",
             "", "Experiment (offsets applied)",
             "channel  x(mm)   mean(C)   B(C)  B/Tb   lag behind setpoint (rad, s)   B/B(x=0)  lag vs x=0 (rad)"]
    pe0 = fe["setpoint"][2]
    for k, _ in exp_ch[1:]:
        a, B, ph, r = fe[k]
        lag = wrap(pe0 - ph) % (2 * np.pi)
        x = "" if k == "TEC" else f"{X[int(k[1]) - 1]:.1f}"
        rel = "" if k == "TEC" else f"{B / fe['T1'][1]:.3f}   {(fe['T1'][2] - ph) % (2*np.pi):.3f}"
        lines.append(f"{k:8s} {x:>5s}  {a:7.2f}  {B:6.2f}  {B/Tb:.3f}   {lag:.3f}  {lag/W:6.1f}               {rel}")
    lines += ["", "Simulator", "channel   x(mm)   mean(C)   B(C)  B/Tb   lag behind setpoint (rad, s)   B/B(x=0)  lag vs x=0 (rad)"]
    ps0 = fs["setpoint"][2]
    for k, _ in sim_ch[1:]:
        a, B, ph, r = fs[k]
        lag = (ps0 - ph) % (2 * np.pi)
        if k.startswith("x="):
            x = k[2:]
            rel = f"{B / fs['x=0'][1]:.3f}   {(fs['x=0'][2] - ph) % (2*np.pi):.3f}"
        else:
            x, rel = "", ""
        lines.append(f"{k:9s} {x:>5s}  {a:7.2f}  {B:6.2f}  {B/Tb:.3f}   {lag:.3f}  {lag/W:6.1f}               {rel}")
    # spatial fits on the five rod positions
    def qfit(fd, keys):
        B = np.array([fd[k][1] for k in keys]); ph = np.unwrap(np.array([fd[k][2] for k in keys]))
        xm = np.array(X) / 1000
        q = -np.polyfit(xm, np.log(B), 1)[0]; qp = -np.polyfit(xm, ph, 1)[0]
        return q, qp, W / (2 * q * qp)
    qe = qfit(fe, [f"T{i+1}" for i in range(5)])
    qs = qfit(fs, [f"x={x:g}" for x in X])
    lines += ["", "Semi-infinite spatial fits over 0 to 101.6 mm (unweighted, for comparison only):",
              f"experiment: q = {qe[0]:.2f} 1/m, q' = {qe[1]:.2f} 1/m, kappa = {qe[2]:.3e} m2/s",
              f"simulator:  q = {qs[0]:.2f} 1/m, q' = {qs[1]:.2f} 1/m, kappa = {qs[2]:.3e} m2/s",
              "", "The simulator's rod parameters are its built-in aluminium values, not fitted to our data,",
              "so this is an independent comparison, not a consistency check."]
    out = "\n".join(lines)
    print(out)
    open(os.path.join(D8, "stage6_300s_sim.txt"), "w").write(out + "\n")

    # figure: align both on their own setpoint phase, plot one period-folded window of 2 cycles
    fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    # tau = t + phi_setpoint / w puts each setpoint at cos(w tau); start at the first whole cycle
    te = e["t"] + pe0 / W; te = te - P * np.ceil(te.min() / P)
    ts = s["t"] + ps0 / W; ts = ts - P * np.ceil(ts.min() / P)
    se = (te >= 0) & (te <= 2 * P); ss = (ts >= 0) & (ts <= 2 * P)
    for a in ax:
        a.plot(te[se], e["setpoint_C"][se], color="0.6", lw=1, ls="--", label="setpoint")
    panels = [(0, "T1_C", "rod_x0mm_C", "rod boundary, x = 0 (T1)"),
              (1, "T3_C", "rod_x50.8mm_C", "x = 50.8 mm (T3)"),
              (2, "T5_C", "rod_x101.6mm_C", "x = 101.6 mm (T5)")]
    for i, ce, cs, title in panels:
        ax[i].plot(te[se], e[ce][se], "C0", lw=1.5, label="measured")
        ax[i].plot(ts[ss], s[cs][ss], "C3", lw=1.5, label="course simulator")
        ax[i].set_title(title, fontsize=10); ax[i].set_ylabel("°C"); ax[i].grid(alpha=.3)
    ax[0].plot(te[se], e["TEC_C"][se], "k", lw=0.8, label="measured TEC")
    ax[0].legend(fontsize=8, ncol=4)
    ax[-1].set_xlabel("time from a setpoint maximum (s), two cycles")
    fig.suptitle("300 s, PI: measured run (4 Nov) vs course TEC-rod simulator, aligned on the requested setpoint", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "docs", "figures", "module_08", "stage6_300s_sim.png"), dpi=120)


if __name__ == "__main__":
    main()
