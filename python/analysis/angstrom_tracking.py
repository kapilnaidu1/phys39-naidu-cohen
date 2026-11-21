#!/usr/bin/env python3
"""
Phys 39 Module 8, S18.3 and S18.6 to S18.8. How well did the TEC follow the
request? Naidu / Cohen

    python3 python/analysis/angstrom_tracking.py

Uses the course's common time fit on each settled window,

    T(t) = a + B cos(w t + phi),

fundamental only, no drift term, with the recorded period. Lags are
phi_reference - phi_response, wrapped to (-180, 180] degrees.

Controller windows (OL, P, PI): same windows as the notes and the
angstrom_fit outputs. For each one: gains, sample interval, mean TEC, mean
error (mean TEC - Ta), amplitude ratio B_TEC / Tb, TEC lag behind the
setpoint, RMS of T_TEC - T_set, residual amplitude (half the peak-to-peak of
T_TEC minus its fitted sinusoid), records at the +-255 PWM clamp in the window
and earlier in the same segment, and the same amplitude ratio and lag for T1.
TEC and T1 have the calibration offsets applied (calibration_rod_run_20261026_112627.csv).

Raw-PWM sweep (S18.3, Sammy, 11 Nov): his settled windows from
data/module_08_sammy/s183_analysis_20261111_122227/s183_by_period.csv, refitted
here with the same common fit on the raw TEC channel, lag relative to the
fitted PWM, residual amplitude, and mean minus room (room = mean of T1 to T5
over his idle baseline). His own numbers are printed next to ours.

Output: data/module_08/angstrom_tracking.txt and angstrom_tracking.csv
"""

import csv
import io
import os
from contextlib import redirect_stdout

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D8 = os.path.join(REPO, "data", "module_08")
DS = os.path.join(REPO, "data", "module_08_sammy")
OFFSETS = os.path.join(D8, "calibration_rod_run_20261026_112627.csv")

# Settled windows already chosen in module_08_angstrom.md (sections 4, 7, 8, 9).
# t_end and number of cycles; the window is [t_end - n P, t_end].
# Gains from the # SETTINGS lines of each _events.txt (P mode ignores Ki).
WINDOWS = [
    # label, file, mode, period, t_end (None = end of segment), cycles, Kp, Ki
    ("2 Nov OL 100 s", "module_08/angstrom_live_20261102_094506.csv", "OL", 100, None, 3, None, None),
    ("2 Nov P 100 s", "module_08/angstrom_live_20261102_094506.csv", "P", 100, None, 3, 12.0, 0.0),
    ("2 Nov PI 100 s", "module_08/angstrom_live_20261102_094506.csv", "PI", 100, 2625.9, 5, 12.0, 0.2),
    ("10 Nov PI 100 s", "module_08_sammy/sammy_angstrom_live_20261110_164057.csv", "PI", 100, 6609.82, 3, 12.0, 0.2),
    ("4 Nov PI 180 s", "module_08/angstrom_live_20261104_092527.csv", "PI", 180, 4337.0, 5, 12.0, 0.2),
    ("4 Nov PI 240 s", "module_08/angstrom_live_20261104_092527.csv", "PI", 240, 3077.0, 5, 12.0, 0.2),
    ("10 Nov PI 240 s", "module_08_sammy/sammy_angstrom_live_20261110_164057.csv", "PI", 240, 5909.35, 6, 12.0, 0.2),
    ("4 Nov PI 300 s", "module_08/angstrom_live_20261104_110306.csv", "PI", 300, 2687.189, 6, 12.0, 0.2),
    ("2 Nov PI 480 s", "module_08/angstrom_live_20261102_094506.csv", "PI", 480, 5507.2, 5, 12.0, 0.2),
    ("10 Nov PI 480 s", "module_08_sammy/sammy_angstrom_live_20261110_164057.csv", "PI", 480, 4228.89, 3, 12.0, 0.2),
    ("11 Nov PI 480 s", "module_08/angstrom_live_20261111_094735.csv", "PI", 480, 4013.8, 6, 12.0, 0.2),
    ("16 Nov PI 100 s", "module_08_sammy/sammy_angstrom_live_20261116_090538.csv", "PI", 100, 1792.7, 6, 12.0, 0.2),
    ("16 Nov PI 200 s", "module_08_sammy/sammy_angstrom_live_20261116_111935.csv", "PI", 200, 1642.7, 6, 12.0, 0.2),
    ("18 Nov PI 400 s", "module_08_sammy/sammy_angstrom_live_20261118_104629.csv", "PI", 400, 4326.4, 5, 12.0, 0.2),
    ("17 Nov PI 400 s x", "module_08_sammy/sammy_angstrom_live_20261117_162612.csv", "PI", 400, 4461.2, 5, 12.0, 0.2),
    ("16 Nov PI 480 s", "module_08_sammy/sammy_angstrom_live_20261116_090538.csv", "PI", 480, 5633.1, 7, 12.0, 0.2),
    # 18 Nov gain trials at 100 s (300 s hold, then 7 cycles); last five cycles of each,
    # from Sammy's slices of sammy_angstrom_live_20261118_122006.csv (one per trial)
    ("18 Nov trial Kp20", "module_08_sammy/sammy_angstrom_live_20261118_122006_phase1_pi_kp_20_ki_0_2_100s.csv",
     "PI", 100, 1126.6, 5, 20.0, 0.2),
    ("18 Nov trial Ki0.5", "module_08_sammy/sammy_angstrom_live_20261118_122006_phase2_pi_kp_12_ki_0_5_100s.csv",
     "PI", 100, 2133.2, 5, 12.0, 0.5),
]
# S18.4 positive-only PWM (RAW, U0 38, U 36, 100 s), Sammy 16 Nov: cycles 2 to 9 of the 900 s step
# (1648.4 to 2548.4 s); slice of sammy_angstrom_live_20261116_111935.csv
S184 = ("module_08_sammy/sammy_angstrom_live_20261116_111935_phase2_raw100s.csv", 100.0, 1748.4, 2548.4)
S183_RUN = os.path.join(DS, "sammy_angstrom_live_20261111_122227.csv")
S183_DIR = os.path.join(DS, "s183_analysis_20261111_122227")


def load(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    cols = {}
    for k in rows[0]:
        if k == "control_mode":
            cols[k] = np.array([r[k] for r in rows])
        else:
            cols[k] = np.array([float(r[k]) for r in rows])
    cols["t"] = cols["time_ms"] / 1000.0
    return cols


def offsets():
    out = {}
    with open(OFFSETS, newline="") as fh:
        for r in csv.DictReader(fh):
            ch = r["channel"].strip()
            col = "TEC_C" if ch == "base" else f"T{ch[1:]}_C"
            out[col] = float(r["offset_C"])
    return out


def segment(cols, mode, period):
    ok = np.isin(cols["run_state"], (1, 2)) & (cols["control_mode"] == mode) & \
         (np.abs(cols["period_s"] - period) < 1e-6)
    idx = np.flatnonzero(ok)
    breaks = np.flatnonzero(np.diff(idx) > 1)
    start = idx[breaks[-1] + 1] if breaks.size else idx[0]
    return np.arange(start, idx[-1] + 1)


def cfit(t, y, w):
    """Common time fit a + B cos(w t + phi); returns a, B, phi, residuals."""
    ok = np.isfinite(y)
    X = np.column_stack([np.ones(ok.sum()), np.cos(w * t[ok]), np.sin(w * t[ok])])
    p, *_ = np.linalg.lstsq(X, y[ok], rcond=None)
    B = np.hypot(p[1], p[2])
    phi = np.arctan2(-p[2], p[1])        # B cos(wt + phi) = B cos phi cos wt - B sin phi sin wt
    res = np.full(y.shape, np.nan)
    res[ok] = y[ok] - X @ p
    return p[0], B, phi, res


def wrapdeg(a):
    d = np.degrees(a)
    return (d + 180.0) % 360.0 - 180.0


def tracking(label, rel, mode, period, t_end, ncyc, kp, ki, off):
    cols = load(os.path.join(REPO, "data", rel))
    seg = segment(cols, mode, period)
    t = cols["t"]
    end = t[seg[-1]] if t_end is None else t_end
    start = end - ncyc * period
    sel = seg[(t[seg] >= start) & (t[seg] <= end)]
    tw = t[sel]
    w = 2 * np.pi / period
    sp = cols["setpoint_C"][sel]
    tec = cols["TEC_C"][sel] - off["TEC_C"]
    t1 = cols["T1_C"][sel] - off["T1_C"]
    pwm = cols["signed_pwm"][sel]
    Ta, Tb = float(np.median(cols["Ta_C"][sel])), float(np.median(cols["Tb_C"][sel]))
    a_s, B_s, p_s, _ = cfit(tw, sp, w)
    a_e, B_e, p_e, r_e = cfit(tw, tec, w)
    a_1, B_1, p_1, _ = cfit(tw, t1, w)
    pre = seg[t[seg] < start]
    sat_win = int(np.sum(np.abs(pwm) >= 255))
    sat_pre = int(np.sum(np.abs(cols["signed_pwm"][pre]) >= 255))
    pre_times = t[pre][np.abs(cols["signed_pwm"][pre]) >= 255]
    d = dict(label=label, file=rel, mode=mode, period=period, t0=start, t1=end, ncyc=ncyc,
             Kp=kp, Ki=ki, dt=float(np.median(np.diff(tw))), Ta=Ta, Tb=Tb,
             mean_tec=a_e, mean_err=a_e - Ta, ratio=B_e / Tb, lag_deg=wrapdeg(p_s - p_e),
             lag_s=np.radians(wrapdeg(p_s - p_e)) / w,
             rms_err=float(np.sqrt(np.nanmean((tec - sp) ** 2))),
             resid_amp=float((np.nanmax(r_e) - np.nanmin(r_e)) / 2),
             sat_win=sat_win, n_win=len(sel), sat_pre=sat_pre,
             sat_pre_t=(float(pre_times.min()), float(pre_times.max())) if pre_times.size else None,
             pwm_lo=float(pwm.min()), pwm_hi=float(pwm.max()),
             t1_ratio=B_1 / Tb, t1_lag_deg=wrapdeg(p_s - p_1), t1_mean=a_1,
             setpoint_check=(a_s, B_s))
    if mode == "OL":
        ff = cols["feedforward_pwm"][sel]
        a_f, B_f, p_f, _ = cfit(tw, ff, w)
        d["ff"] = (a_f, B_f, float(ff.min()), float(ff.max()))
    return d


def s183(off):
    cols = load(S183_RUN)
    with open(os.path.join(S183_DIR, "s183_by_period.csv"), newline="") as fh:
        his = list(csv.DictReader(fh))
    with open(os.path.join(S183_DIR, "s183_idle_baseline.csv"), newline="") as fh:
        idle = {r["channel"]: float(r["mean_C"]) for r in csv.DictReader(fh)}
    room = np.mean([idle[f"T{i}"] for i in range(1, 6)])
    out = []
    t = cols["t"]
    for r in his:
        P = float(r["period_s"])
        w = 2 * np.pi / P
        a, b = float(r["window_start_s"]), float(r["window_end_s"])
        sel = (t >= a - 1e-9) & (t < b - 1e-9) & (cols["control_mode"] == "RAW")
        tw = t[sel]
        tec = cols["TEC_C"][sel]
        u = cols["signed_pwm"][sel]
        a_e, B_e, p_e, r_e = cfit(tw, tec, w)
        a_u, B_u, p_u, _ = cfit(tw, u, w)
        out.append(dict(P=P, t0=a, t1=b, ncyc=int(r["cycles_used"]), U=B_u, umean=a_u,
                        resid_amp_drift=detrended_resid(tw, tec, w),
                        mean=a_e, mean_room=a_e - room, mean_room_cal=a_e - off["TEC_C"] - room,
                        A1=B_e, lag_deg=wrapdeg(p_u - p_e),
                        resid_amp=float((np.nanmax(r_e) - np.nanmin(r_e)) / 2),
                        his_mean_base=float(r["mean_minus_baseline_C"]), his_A1=float(r["A1_C"]),
                        his_lag_deg=np.degrees(float(r["lag_rad"])),
                        his_resid_rms=float(r["resid_rms_single_sine_C"])))
    return out, room, idle["TEC"]


def s184(off):
    """Positive-only PWM: TEC fundamental, residual amplitude, 2nd harmonic, lag behind PWM."""
    rel, P, a, b = S184
    cols = load(os.path.join(REPO, "data", rel))
    t = cols["t"]
    sel = (t >= a - 1e-9) & (t < b - 1e-9) & (cols["control_mode"] == "RAW")
    tw, w = t[sel], 2 * np.pi / P
    tec = cols["TEC_C"][sel] - off["TEC_C"]
    u = cols["signed_pwm"][sel]
    a_e, B_e, p_e, r_e = cfit(tw, tec, w)
    a_u, B_u, p_u, _ = cfit(tw, u, w)
    X = np.column_stack([np.ones_like(tw), np.cos(w * tw), np.sin(w * tw), np.cos(2 * w * tw), np.sin(2 * w * tw)])
    c, *_ = np.linalg.lstsq(X, tec, rcond=None)
    return dict(file=rel, t0=a, t1=b, ncyc=int(round((b - a) / P)), U0=a_u, U=B_u, umin=float(u.min()),
                umax=float(u.max()), mean=a_e, A1=B_e, lag_deg=wrapdeg(p_u - p_e),
                resid_amp=float((np.nanmax(r_e) - np.nanmin(r_e)) / 2), h2=float(np.hypot(c[3], c[4]) / B_e),
                resid_amp_drift=detrended_resid(tw, tec, w))


def detrended_resid(t, y, w):
    """Half peak-to-peak of y minus (mean + fundamental + straight-line drift)."""
    X = np.column_stack([np.ones_like(t), np.cos(w * t), np.sin(w * t), t - t.mean()])
    c, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ c
    return float((r.max() - r.min()) / 2)


def main():
    off = offsets()
    rows = [tracking(*w, off) for w in WINDOWS]
    raw, room, tec_idle = s183(off)
    pos = s184(off)
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("python3 python/analysis/angstrom_tracking.py\n")
        print("Common time fit T = a + B cos(w t + phi), fundamental only, no drift; lag = phi_ref - phi_resp.")
        print(f"TEC and T1 with calibration offsets (TEC {off['TEC_C']:+.4f} C, T1 {off['T1_C']:+.4f} C subtracted).")
        print("Kp in PWM counts per C, Ki in PWM counts per (C s).\n")
        print("Controller windows (Ta 40 C, Tb 16 C in every run):")
        hdr = (f"{'window':<18} {'t0..t1 (s)':>15} {'cyc':>3} {'Kp':>4} {'Ki':>4} {'dt(s)':>5} {'mean TEC':>8} "
               f"{'mean err':>8} {'B/Tb':>6} {'lag(deg)':>8} {'lag(s)':>6} {'RMS err':>7} {'res amp':>7} "
               f"{'PWM range':>11} {'sat win':>9} {'sat seg':>7} {'T1 B/Tb':>7} {'T1 lag':>6}")
        print(hdr)
        for d in rows:
            kp = "-" if d["Kp"] is None else f"{d['Kp']:g}"
            ki = "-" if d["Ki"] is None else f"{d['Ki']:g}"
            print(f"{d['label']:<18} {d['t0']:7.1f}..{d['t1']:<7.1f} {d['ncyc']:3d} {kp:>4} {ki:>4} {d['dt']:5.3f} "
                  f"{d['mean_tec']:8.2f} {d['mean_err']:+8.2f} {d['ratio']:6.3f} {d['lag_deg']:8.1f} {d['lag_s']:6.1f} "
                  f"{d['rms_err']:7.2f} {d['resid_amp']:7.3f} {d['pwm_lo']:5.0f}..{d['pwm_hi']:<5.0f} "
                  f"{d['sat_win']:3d}/{d['n_win']:<5d} {d['sat_pre']:7d} {d['t1_ratio']:7.3f} {d['t1_lag_deg']:6.1f}")
        print("\nsat win = records at |PWM| = 255 in the window / records in the window;")
        print("sat seg = records at the clamp earlier in the same segment (startup of that mode and period).")
        for d in rows:
            if d["sat_pre_t"]:
                print(f"  {d['label']}: clamp hit at {d['sat_pre_t'][0]:.1f} to {d['sat_pre_t'][1]:.1f} s, before the window")
        for d in rows:
            if "ff" in d:
                a_f, B_f, lo, hi = d["ff"]
                print(f"\n{d['label']}: feedforward applied u = {a_f:.2f} + {B_f:.2f} sin-shaped (fitted), "
                      f"range {lo:.1f} to {hi:.1f} counts (heating branch only).")
                print("  New-page S18.5 command with chi_h = 0.50127 C per count and room 22.53 C: "
                      f"ua = {(40 - 22.53) / 0.50127:.2f}, ub = {16 / 0.50127:.2f}.")
        print("\nS18.3 raw PWM, zero-centred, Sammy 11 Nov (sammy_angstrom_live_20261111_122227.csv), raw TEC channel:")
        print(f"room = mean of T1..T5 over his idle baseline = {room:.2f} C; TEC idle reading {tec_idle:.2f} C")
        print(f"{'period':>6} {'window (s)':>15} {'cyc':>3} {'U fit':>6} {'mean':>6} {'mean-room':>9} "
              f"{'(cal TEC)':>9} {'A1':>6} {'lag(deg)':>8} {'res amp':>7} | his: {'mean-TECidle':>12} {'A1':>6} "
              f"{'lag(deg)':>8} {'rms res':>7}")
        for d in raw:
            print(f"{d['P']:6.0f} {d['t0']:7.1f}..{d['t1']:<7.1f} {d['ncyc']:3d} {d['U']:6.2f} {d['mean']:6.2f} "
                  f"{d['mean_room']:9.2f} {d['mean_room_cal']:9.2f} {d['A1']:6.3f} {d['lag_deg']:8.1f} "
                  f"{d['resid_amp']:7.3f} |      {d['his_mean_base']:12.2f} {d['his_A1']:6.3f} "
                  f"{d['his_lag_deg']:8.1f} {d['his_resid_rms']:7.3f}")
        print("\nOurs: common fit refitted here. His: Sammy's analysis (3-harmonic fit with drift; mean relative to")
        print("the TEC's own idle reading; rms residual of a single sine). Lag = TEC behind the applied PWM.")
        print(f"\nS18.4 positive-only PWM, Sammy 16 Nov ({pos['file'].split('/')[-1]}), cycles {pos['t0']:.1f}..{pos['t1']:.1f} s "
              f"({pos['ncyc']} cycles), TEC with offset:")
        print(f"  applied u = {pos['U0']:.2f} + {pos['U']:.2f} sin (fitted), range {pos['umin']:.0f} to {pos['umax']:.0f} counts")
        print(f"  TEC mean {pos['mean']:.2f} C, fundamental {pos['A1']:.3f} C, lag behind PWM {pos['lag_deg']:.1f} deg, "
              f"residual amplitude {pos['resid_amp']:.3f} C, 2nd harmonic / fundamental {pos['h2']:.4f}")
        z = [d for d in raw if d["P"] == 100][0]
        print(f"  zero-centred 100 s (S18.3) for comparison: fundamental {z['A1']:.3f} C, residual amplitude "
              f"{z['resid_amp']:.3f} C (residual / fundamental {z['resid_amp'] / z['A1']:.3f} against "
              f"{pos['resid_amp'] / pos['A1']:.3f} here)")
        print(f"  with a straight-line drift also removed: residual amplitude {pos['resid_amp_drift']:.3f} C here, "
              f"{z['resid_amp_drift']:.3f} C zero-centred")
        print("  Last row label ending in x: cross-check only (not a selected window).")
    text = buf.getvalue()
    print(text)
    with open(os.path.join(D8, "angstrom_tracking.txt"), "w") as fh:
        fh.write(text)
    keys = ["label", "file", "mode", "period", "t0", "t1", "ncyc", "Kp", "Ki", "dt", "Ta", "Tb", "mean_tec",
            "mean_err", "ratio", "lag_deg", "lag_s", "rms_err", "resid_amp", "pwm_lo", "pwm_hi", "sat_win",
            "n_win", "sat_pre", "t1_ratio", "t1_lag_deg", "t1_mean"]
    with open(os.path.join(D8, "angstrom_tracking.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(keys)
        for d in rows:
            wr.writerow([d[k] if not isinstance(d[k], float) else f"{d[k]:.4f}" for k in keys])
    print("Wrote data/module_08/angstrom_tracking.txt and angstrom_tracking.csv")


if __name__ == "__main__":
    main()
