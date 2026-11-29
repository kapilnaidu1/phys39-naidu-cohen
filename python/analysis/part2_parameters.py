#!/usr/bin/env python3
"""
Phys 39 Module 8, Part II. From the Angstrom fits to k and h, with a
Monte Carlo uncertainty that includes the sensor positions. Naidu / Cohen

    python3 python/analysis/part2_parameters.py [--draws 2000] [--seed 1]

INPUT
  The per-sensor CSV files written by angstrom_fit.py for the retained
  windows (listed in WINDOWS below), data/module_08/rod_geometry.csv and
  data/module_08/sensor_map.csv.

METHOD
  For each window, B_i and the unwrapped phase phi_i of T1..T5 are fitted
  with the finite insulated-tip rod (as in angstrom_finite_fit.py):
      theta(x) ~ B0 cosh(s (L - x)) / cosh(s L),   s = q + i q'
  kappa = w / (2 q q'),  nu = kappa (q^2 - q'^2),
  k = kappa rho c,       h = nu rho c (A/P) = nu rho c R / 2.
  Dimensions: [w/(q q')] = s^-1 / m^-2 = m^2/s; [nu] = s^-1;
  [kappa rho c] = m^2/s * kg/m^3 * J/(kg K) = W/(m K);
  [nu rho c R] = s^-1 * kg/m^3 * J/(kg K) * m = W/(m^2 K).

  Weighting (--weighting):
    positions (default, the quoted values): each window is fitted as in
      angstrom_finite_fit.py, with the 1 mm position error of T2..T5 added
      in quadrature to every point and parameter errors scaled by
      sqrt(chi2/dof) when that exceeds 1. These are the same window values
      and weights as characteristic_lengths.py, so the combined kappa and nu
      match the chosen pair there. The Monte Carlo then gives only the
      common systematic: each draw shifts T2..T5 together (sd 1 mm each, the
      same holes on every day), L (sd 1.3 mm) and D (sd 0.006 mm), refits
      every window and repeats the weighted mean.
    measurement (the earlier Part II default): points carry only their
      cycle-to-cycle errors; the Monte Carlo draws B_i, phi_i (scaled by
      sqrt(chi2/dof)) plus the common geometry. Kept as a method check;
      outputs get the suffix _measurement.
  rho and c: the Monte Carlo keeps them fixed (--rho-rel, --c-rel default 0,
  so kappa and nu are unchanged by them). Their assigned uncertainties
  (RHO_UNC 0.5 %, C_UNC 1 %, see below) are added in quadrature to the
  totals of k and h in the "with rho and c" lines and the parameter table.

OUTPUT
  data/module_08/part2_parameters.csv      one row per window
  data/module_08/part2_parameter_table.md  the parameter table
  printed summary (also data/module_08/part2_parameters.txt)
  (with --weighting measurement: part2_parameters_measurement.txt/.csv only)
"""

import argparse
import csv
import io
import os
from contextlib import redirect_stdout

import numpy as np
from scipy.optimize import least_squares

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import angstrom_finite_fit as ff      # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D8 = os.path.join(REPO, "data", "module_08")
ROD = ["T1_C", "T2_C", "T3_C", "T4_C", "T5_C"]

# label, fit file (in data/module_08), settled cycles kept, room T (C)
from angstrom_windows import WINDOWS  # noqa: E402

# Literature values for 6061-T6.
#   ASM Material Data Sheet, Aluminum 6061-T6 (MatWeb, ma6061t6; Aluminum
#   Association typical values): density 2.7 g/cc, specific heat 0.896 J/g-C,
#   k = 167 W/(m K) typical at 77 F.
#   Wikipedia, "6061 aluminium alloy" (fetched 29 Nov 2026): density 2.70 g/cm3,
#   c = 897 J/(kg K), k = 151 to 202 W/(m K) over tempers, about 152 for -T6 at 25 C.
#   Engineering ToolBox, "Aluminum - Thermophysical Properties": pure Al at
#   300 K, k = 237 W/(m K); c = 0.902 and 0.949 kJ/(kg K) at 300 and 400 K.
RHO, C_P, K_LIT = 2700.0, 896.0, 167.0
K_LIT_RANGE = (151.0, 202.0)      # 6061, all tempers (Wikipedia)
K_PURE_AL = 237.0                 # pure Al, 300 K (Engineering ToolBox)
# Fractional uncertainties assigned to rho and c (neither source gives one):
#   rho: the two sources agree (2.70); 0.5 % covers alloy composition and the
#        0.07 % thermal expansion between 25 C and the rod's 25 to 45 C.
#   c:   the sources differ by 0.1 % (896, 897); pure Al c rises 0.05 %/K
#        (0.902 to 0.949 kJ/(kg K) from 300 to 400 K), so the rod's mean
#        temperature (about 8 K above 25 C) adds about 0.4 %; 1 % covers both
#        plus alloy differences.
RHO_UNC, C_UNC = 0.005, 0.010
M7_M, M7_SM = 4.117, 0.07         # Module 7 stationary fin, 1/m


def geometry():
    g = {}
    with open(os.path.join(D8, "rod_geometry.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            if r["quantity"] not in ("diameter_mean", "analysis_length_L"):
                continue
            g[r["quantity"]] = (float(r["value"]), float(r["uncertainty"] or 0))
    return g["diameter_mean"], g["analysis_length_L"]


def load(path):
    with open(path, newline="") as fh:
        rows = {r["channel"]: r for r in csv.DictReader(fh)}
    g = lambda k: np.array([float(rows[c][k]) for c in ROD])
    phi = g("phi_rad")
    phi = phi[0] + np.unwrap(phi - phi[0])
    return g("x_m"), g("B_C"), g("sB_C"), phi, g("sphi_rad")


def period_of(name):
    return float(name.rsplit("_", 1)[1].rstrip("s.csv"))


def model(p, x, L):
    s = p[2] + 1j * p[3]
    f = np.cosh(s * (L - x)) / np.cosh(s * L)
    return p[0] + np.log(np.abs(f)), p[1] + np.unwrap(np.angle(f))


def fit(x, B, sB, phi, sphi, L, dx=0.0, p0=None):
    def resid(p):
        a, b = model(p, x, L)
        s_l = np.sqrt((sB / B) ** 2 + (p[2] * dx) ** 2 + 1e-10)
        s_p = np.sqrt(sphi ** 2 + (p[3] * dx) ** 2 + 1e-10)
        return np.r_[(np.log(B) - a) / s_l, (phi - b) / s_p]
    r = least_squares(resid, p0 if p0 is not None else [np.log(B[0]), phi[0], 10.0, 10.0])
    return r.x, float(np.sum(r.fun ** 2)), len(r.fun) - 4


def derived(q, qp, w, R, rho, c):
    kap = w / (2 * q * qp)
    nu = kap * (q * q - qp * qp)
    return kap, nu, kap * rho * c, nu * rho * c * R / 2


def wmean(v, s):
    w = 1 / s ** 2
    m = np.sum(w * v) / np.sum(w)
    return m, np.sqrt(1 / np.sum(w)), float(np.sum(w * (v - m) ** 2)), len(v) - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--rho-rel", type=float, default=0.0)
    ap.add_argument("--c-rel", type=float, default=0.0)
    ap.add_argument("--weighting", choices=("positions", "measurement"), default="positions")
    a = ap.parse_args()
    if a.weighting == "positions":
        return main_positions(a)
    rng = np.random.default_rng(a.seed)
    (D, sD), (Lmm, sL) = geometry()
    D, sD, L, sL = D / 1000, sD / 1000, Lmm / 1000, sL / 1000
    R = D / 2
    dxp = 1e-3
    dx_nom = np.array([0.0, dxp, dxp, dxp, dxp])

    data, rows = [], []
    for label, fname, ncyc, troom in WINDOWS:
        x, B, sB, phi, sphi = load(os.path.join(D8, fname))
        P = period_of(fname)
        w = 2 * np.pi / P
        p, chi2, dof = fit(x, B, sB, phi, sphi, L)                  # measurement errors only
        pq, chi2q, _ = fit(x, B, sB, phi, sphi, L, dx=dx_nom)        # as angstrom_finite_fit.py
        scale = max(1.0, np.sqrt(chi2 / dof))
        kap, nu, k, h = derived(p[2], p[3], w, R, RHO, C_P)
        data.append((x, B, sB, phi, sphi, w, p, scale))
        rows.append(dict(window=label, file=fname, period_s=P, omega=w, cycles=ncyc,
                         room_C=troom, q=p[2], qp=p[3], kappa=kap, nu=nu, k=k, h=h,
                         nu_over_kappa=nu / kap, chi2=chi2, dof=dof, err_scale=scale,
                         kappa_dx_quadrature=derived(pq[2], pq[3], w, R, RHO, C_P)[0],
                         chi2_dx_quadrature=chi2q))

    keys = ["q", "qp", "kappa", "nu", "k", "h", "nu_over_kappa"]
    n = len(WINDOWS)
    stat = np.zeros((a.draws, n, len(keys)))     # measurement noise only
    tot = np.zeros((a.draws, n, len(keys)))      # plus one common geometry/material draw
    for i in range(a.draws):
        shift = np.r_[0.0, rng.normal(0, dxp, 4)]  # same holes, same map on every day
        Ld = L + rng.normal(0, sL)
        Rd = (D + rng.normal(0, sD)) / 2
        rho = RHO * (1 + rng.normal(0, a.rho_rel)) if a.rho_rel else RHO
        c = C_P * (1 + rng.normal(0, a.c_rel)) if a.c_rel else C_P
        for j, (x, B, sB, phi, sphi, w, p, scale) in enumerate(data):
            Bd = B * np.exp(rng.normal(0, scale * sB / B))
            phid = phi + rng.normal(0, scale * sphi)
            ps, _, _ = fit(x, Bd, sB, phid, sphi, L, p0=p)
            kk = derived(ps[2], ps[3], w, R, RHO, C_P)
            stat[i, j] = (ps[2], ps[3]) + kk + (kk[1] / kk[0],)
            pt, _, _ = fit(x + shift, Bd, sB, phid, sphi, Ld, p0=p)
            kt = derived(pt[2], pt[3], w, Rd, rho, c)
            tot[i, j] = (pt[2], pt[3]) + kt + (kt[1] / kt[0],)
    sd_stat = stat.std(axis=0)
    sd_tot = tot.std(axis=0)
    for j, r in enumerate(rows):
        for m, key in enumerate(keys):
            r["s_" + key] = sd_stat[j, m]
            r["s_" + key + "_total"] = sd_tot[j, m]

    # combined values: weights from the statistical errors; the total error of
    # the combination comes from repeating the weighted mean in every draw
    comb = {}
    for tag, sel in (("all", np.ones(n, bool)),
                     ("ge5", np.array([r["cycles"] >= 5 for r in rows]))):
        for m, key in enumerate(keys):
            wts = 1 / sd_stat[sel, m] ** 2
            v = np.array([r[key] for r in rows])[sel]
            mean = np.sum(wts * v) / np.sum(wts)
            s_stat = np.sqrt(1 / np.sum(wts))
            chi2 = float(np.sum(wts * (v - mean) ** 2))
            per_draw = (tot[:, sel, m] * wts).sum(axis=1) / wts.sum()
            comb[(tag, key)] = (mean, s_stat, per_draw.std(), chi2, int(sel.sum()) - 1)

    out = io.StringIO()
    with redirect_stdout(out):
        report(rows, comb, D, sD, L, sL, a)
    text = out.getvalue()
    print(text, end="")
    save(rows, comb, text, a, suffix="_measurement")


def save(rows, comb, text, a, suffix=""):
    with open(os.path.join(D8, f"part2_parameters{suffix}.txt"), "w") as fh:
        fh.write("python3 python/analysis/part2_parameters.py " +
                 f"--draws {a.draws} --seed {a.seed} --weighting {a.weighting}\n\n" + text)
    cols = list(rows[0].keys())
    with open(os.path.join(D8, f"part2_parameters{suffix}.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols)
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


def main_positions(a):
    """Window values and weights as in characteristic_lengths.py (1 mm position
    error per point, errors scaled by sqrt(chi2/dof)); Monte Carlo for the
    common geometry systematic only."""
    rng = np.random.default_rng(a.seed)
    (D, sD), (Lmm, sL) = geometry()
    D, sD, L, sL = D / 1000, sD / 1000, Lmm / 1000, sL / 1000
    R = D / 2
    dxp = 1e-3
    dx_nom = np.array([0.0, dxp, dxp, dxp, dxp])
    data, rows = [], []
    for label, fname, ncyc, troom in WINDOWS:
        x, B, sB, phi, sphi = load(os.path.join(D8, fname))
        P = period_of(fname)
        w = 2 * np.pi / P
        q, sq, qp, sqp, kap, skap, nu, snu, chi2, dof = ff.fit(x, B, sB, phi, sphi, w, L, dx_nom, True)
        k, h = kap * RHO * C_P, nu * RHO * C_P * R / 2
        nk = nu / kap
        snk = np.sqrt((2 * q * sq) ** 2 + (2 * qp * sqp) ** 2)
        data.append((x, B, sB, phi, sphi, w))
        rows.append(dict(window=label, file=fname, period_s=P, omega=w, cycles=ncyc, room_C=troom,
                         q=q, qp=qp, kappa=kap, nu=nu, k=k, h=h, nu_over_kappa=nk, chi2=chi2, dof=dof,
                         err_scale=max(1.0, np.sqrt(chi2 / dof)),
                         s_q=sq, s_qp=sqp, s_kappa=skap, s_nu=snu, s_k=skap * RHO * C_P,
                         s_h=snu * RHO * C_P * R / 2, s_nu_over_kappa=snk))
    keys = ["q", "qp", "kappa", "nu", "k", "h", "nu_over_kappa"]
    n = len(rows)
    nom = np.array([[r[k] for k in keys] for r in rows])
    sd_stat = np.array([[r["s_" + k] for k in keys] for r in rows])
    sysd = np.zeros((a.draws, n, len(keys)))
    for i in range(a.draws):
        shift = np.r_[0.0, rng.normal(0, dxp, 4)]
        Ld = L + rng.normal(0, sL)
        Rd = (D + rng.normal(0, sD)) / 2
        rho = RHO * (1 + rng.normal(0, a.rho_rel)) if a.rho_rel else RHO
        c = C_P * (1 + rng.normal(0, a.c_rel)) if a.c_rel else C_P
        for j, (x, B, sB, phi, sphi, w) in enumerate(data):
            q, _, qp, _, kap, _, nu, _, _, _ = ff.fit(x + shift, B, sB, phi, sphi, w, Ld, dx_nom, True)
            sysd[i, j] = (q, qp, kap, nu, kap * rho * c, nu * rho * c * Rd / 2, nu / kap)
    sd_sys = sysd.std(axis=0)
    for j, r in enumerate(rows):
        for m, key in enumerate(keys):
            r["s_" + key + "_total"] = float(np.hypot(sd_stat[j, m], sd_sys[j, m]))
    comb = {}
    for tag, sel in (("all", np.ones(n, bool)),
                     ("ge5", np.array([r["cycles"] >= 5 for r in rows]))):
        for m, key in enumerate(keys):
            wts = 1 / sd_stat[sel, m] ** 2
            v = nom[sel, m]
            mean = np.sum(wts * v) / np.sum(wts)
            s_stat = np.sqrt(1 / np.sum(wts))
            chi2 = float(np.sum(wts * (v - mean) ** 2))
            per_draw = (sysd[:, sel, m] * wts).sum(axis=1) / wts.sum()
            comb[(tag, key)] = (mean, s_stat, float(np.hypot(s_stat, per_draw.std())), chi2, int(sel.sum()) - 1)
    out = io.StringIO()
    with redirect_stdout(out):
        report(rows, comb, D, sD, L, sL, a)
    text = out.getvalue()
    print(text, end="")
    save(rows, comb, text, a)
    write_table(rows, comb, D, sD, L, sL, a)


def report(rows, comb, D, sD, L, sL, a):
    R = D / 2
    print("Module 8 Part II parameters: finite insulated-tip rod, Monte Carlo errors"
          f" ({a.draws} draws, seed {a.seed})")
    print(f"D = {D*1e3:.3f} +/- {sD*1e3:.3f} mm, R = {R*1e3:.4f} mm, A/P = R/2 = {R/2*1e3:.4f} mm;"
          f" L = {L*1e3:.1f} +/- {sL*1e3:.1f} mm; T2..T5 positions +/-1 mm")
    print(f"rho = {RHO:.0f} kg/m3 (rel. err {a.rho_rel:g}), c = {C_P:.0f} J/(kg K)"
          f" (rel. err {a.c_rel:g}); literature k = {K_LIT:.0f} W/(m K)")
    if a.weighting == "positions":
        print("weighting: positions. stat = fit error with the 1 mm position error of T2..T5 in quadrature"
              " (scaled by sqrt(chi2/dof) when > 1), as in characteristic_lengths.py;"
              " tot = stat plus the common shift of positions, L, D (and rho, c) from the Monte Carlo.\n")
    else:
        print("weighting: measurement. stat = measurement scatter only (scaled by sqrt(chi2/dof) when > 1);"
              " tot = stat plus one common draw of positions, L, D (and rho, c) per iteration.\n")
    print(f"{'window':<13} {'cyc':>3} {'q (1/m)':>11} {'q_p (1/m)':>11} {'kappa 1e-5 stat/tot':>21}"
          f" {'nu 1e-3/s stat':>15} {'k W/mK stat/tot':>16} {'h W/m2K stat':>13} {'chi2/dof':>8}")
    for r in rows:
        print(f"{r['window']:<13} {r['cycles']:>3} {r['q']:6.2f}+/-{r['s_q']:.2f}"
              f" {r['qp']:6.2f}+/-{r['s_qp']:.2f} {r['kappa']*1e5:6.2f} {r['s_kappa']*1e5:.2f}/{r['s_kappa_total']*1e5:.2f}"
              f"     {r['nu']*1e3:5.2f}+/-{r['s_nu']*1e3:.2f} {r['k']:6.0f} {r['s_k']:.0f}/{r['s_k_total']:.0f}"
              f"     {r['h']:5.1f}+/-{r['s_h']:.1f} {r['chi2']:5.1f}/{r['dof']}")
    if "kappa_dx_quadrature" in rows[0]:
        print("\n(kappa with the 1 mm position error added in quadrature instead, as in"
              " angstrom_finite_fit.py: " + ", ".join(f"{r['kappa_dx_quadrature']*1e5:.2f}" for r in rows) + ")\n")
    else:
        print()
    n_all, n_ge5 = len(rows), sum(r["cycles"] >= 5 for r in rows)
    for tag, name in (("all", f"all {n_all} windows"), ("ge5", f"the {n_ge5} windows with >= 5 settled cycles")):
        print(f"Weighted means over {name} (weights from stat errors):")
        for key, scale, unit in (("kappa", 1e5, "1e-5 m2/s"), ("nu", 1e3, "1e-3 1/s"),
                                 ("k", 1, "W/(m K)"), ("h", 1, "W/(m2 K)"),
                                 ("nu_over_kappa", 1, "1/m2")):
            m, ss, st, chi2, dof = comb[(tag, key)]
            print(f"  {key:<14} {m*scale:8.3f}  stat {ss*scale:.3f}  total {st*scale:.3f} {unit:<10}"
                  f" chi2 {chi2:.1f}/{dof}")
        print()
    print("By period (weighted over days, stat errors):")
    for P in sorted({r["period_s"] for r in rows}):
        rs = [r for r in rows if r["period_s"] == P]
        for key, scale, fmt in (("kappa", 1e5, "kappa {:.2f} +/- {:.2f}"), ("k", 1, "k {:.0f} +/- {:.0f}"),
                                ("h", 1, "h {:.1f} +/- {:.1f}")):
            v = np.array([r[key] for r in rs]); s = np.array([r["s_" + key] for r in rs])
            m, e, _, _ = wmean(v, s)
            print(("  " if key == "kappa" else ", ") + (f"{P:5.0f} s: " if key == "kappa" else "")
                  + fmt.format(m * scale, e * scale), end="")
        print()
    print()
    k = comb[("all", "k")]
    hh = comb[("all", "h")]
    mat = np.hypot(RHO_UNC, C_UNC)
    sk_m, sh_m = np.hypot(k[2], k[0] * mat), np.hypot(hh[2], hh[0] * mat)
    print(f"With rho (+/-{100*RHO_UNC:g} %) and c (+/-{100*C_UNC:g} %) added in quadrature (all windows):")
    print(f"  k = {k[0]:.1f} +/- {sk_m:.1f} W/(m K)   (geometry and fit {k[2]:.1f}, rho c {k[0]*mat:.1f})")
    print(f"  h = {hh[0]:.2f} +/- {sh_m:.2f} W/(m2 K)  (geometry and fit {hh[2]:.2f}, rho c {hh[0]*mat:.2f})")
    print(f"k against literature: ASM typical {K_LIT:.0f} W/(m K): ratio {k[0]/K_LIT:.3f}"
          f" ({100*(k[0]/K_LIT-1):+.0f} %, {(k[0]-K_LIT)/sk_m:.0f} sigma);"
          f" top of the 6061 range {K_LIT_RANGE[1]:.0f}: {(k[0]-K_LIT_RANGE[1])/sk_m:.1f} sigma above;"
          f" pure Al {K_PURE_AL:.0f}: {(k[0]-K_PURE_AL)/sk_m:+.1f} sigma")
    nk = comb[("all", "nu_over_kappa")]
    m_ang, s_m = np.sqrt(nk[0]), nk[2] / (2 * np.sqrt(nk[0]))
    print(f"m from nu/kappa: {m_ang:.2f} +/- {s_m:.2f} 1/m (m^2 = {nk[0]:.1f} +/- {nk[2]:.1f} 1/m2, total);"
          f" Module 7 stationary fin m = {M7_M} +/- {M7_SM} (m^2 = {M7_M**2:.1f} +/- {2*M7_M*M7_SM:.1f})")
    print(f"mL = {m_ang*L:.3f} +/- {s_m*L:.3f};  transverse Biot Bi = (nu/kappa) R^2 / 4 = {nk[0]*R*R/4:.2e}")
    print("Finite-length effect at T5 (x = 101.6 mm): |cosh(s(L-x))/cosh(sL) - exp(-sx)| / |cosh(s(L-x))/cosh(sL)|")
    for P in sorted({r["period_s"] for r in rows}):
        rr = [r for r in rows if r["period_s"] == P][0]
        s = rr["q"] + 1j * rr["qp"]
        x = 0.1016
        fin = np.cosh(s * (L - x)) / np.cosh(s * L)
        print(f"  {P:5.0f} s: {100*abs(fin - np.exp(-s*x))/abs(fin):.2f} %")
    fin = np.cosh(m_ang * (L - 0.1016)) / np.cosh(m_ang * L)
    print(f"  mean profile with m = {m_ang:.2f}: {100*abs(fin - np.exp(-m_ang*0.1016))/fin:.1f} %")
    print()
    convection(D, L, comb[("all", "h")], m_ang)


# Air at 1 atm and 30 C (about the film temperature: room 22 to 27 C, rod
# surface a few kelvin warmer): Cengel and Cimbala, Table A-9 "Properties of
# air at 1 atm pressure" (EES data), row 30 C.
AIR_K, AIR_ALPHA, AIR_NU, AIR_PR, T_FILM = 0.02588, 2.208e-5, 1.608e-5, 0.7282, 303.15
SIGMA = 5.670e-8
# Emissivity of aluminium, Engineering ToolBox "Aluminum - Radiation Heat
# Emissivity": unoxidized 0.02 (25 C), commercial sheet 0.09 (100 C), alloys
# 24ST and 75ST 0.09 to 0.11 (24 C), heavily oxidized 0.20 (93 C).
EPS_RANGE = (0.02, 0.20)


def plate_nu(Ra, Pr):
    """Churchill and Chu (1975), vertical plate, full range."""
    return (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2


def popiel_factor(Gr, Pr, H, D):
    """Nu_cyl / Nu_plate for a vertical slender cylinder, Popiel, Wojtkowiak and
    Bober (2007), Exp. Therm. Fluid Sci. 32, 607-613, as given in the ht
    library documentation (ht.conv_free_immersed.Nu_vertical_cylinder_Popiel_Churchill),
    valid for 0.01 < Pr < 100."""
    B = 0.0571322 + 0.20305 * Pr ** -0.43
    C = 0.9165 - 0.0043 * Pr ** 0.5 + 0.01333 * np.log(Pr) + 0.0004809 / Pr
    return 1 + B * (32 ** 0.5 * Gr ** -0.25 * H / D) ** C


def surface_excess(m_ang, L):
    """T1 mean excess over room for every window (offsets applied in the fits),
    and the rod-average excess theta1 tanh(mL)/(mL) of the insulated-tip profile."""
    th = []
    for label, fname, ncyc, troom in WINDOWS:
        with open(os.path.join(D8, fname), newline="") as fh:
            rows = {r["channel"]: r for r in csv.DictReader(fh)}
        th.append(float(rows["T1_C"]["mean_C"]) - troom)
    th = np.array(th)
    f = np.tanh(m_ang * L) / (m_ang * L)
    return th, th * f, f


def convection(D, L, hmeas, m_ang):
    """Natural convection from the vertical rod plus linearised radiation."""
    g = 9.81
    th1, avg, f = surface_excess(m_ang, L)
    print("Convection and radiation scale for the vertical rod (air at 30 C, Cengel and Cimbala Table A-9):")
    print(f"  measured h = {hmeas[0]:.1f} +/- {hmeas[2]:.1f} W/(m2 K) (total, geometry and fit)")
    print(f"  T1 mean excess over room: {th1.min():.1f} to {th1.max():.1f} K (median {np.median(th1):.1f});"
          f" rod-average excess theta1 tanh(mL)/(mL), factor {f:.3f}: {avg.min():.1f} to {avg.max():.1f} K"
          f" (median {np.median(avg):.1f})")
    hc = {}
    for H, hname in ((L, "analysis length"), (0.3048, "whole rod")):
        for dT in (avg.min(), np.median(avg), avg.max()):
            Gr = g / T_FILM * dT * H ** 3 / AIR_NU ** 2
            Ra = Gr * AIR_PR
            Nu_p = plate_nu(Ra, AIR_PR)
            thin = D / H < 35 / Gr ** 0.25
            F = popiel_factor(Gr, AIR_PR, H, D)
            h_p, h_c = Nu_p * AIR_K / H, Nu_p * F * AIR_K / H
            hc[(H, round(dT, 2))] = h_c
            print(f"  H = {H*1e3:.0f} mm ({hname}), dT = {dT:4.1f} K: Gr_H = {Gr:.2e}, Ra_H = {Ra:.2e};"
                  f" D/H = {D/H:.4f} vs 35/Gr^0.25 = {35/Gr**0.25:.4f} ({'thin: curvature matters' if thin else 'plate valid'});"
                  f" plate h = {h_p:.2f}, curvature factor {F:.3f}, cylinder h = {h_c:.2f} W/(m2 K)")
    Tm = T_FILM
    hr = [4 * e * SIGMA * Tm ** 3 for e in EPS_RANGE]
    print(f"  Linearised radiation 4 eps sigma T^3 at {Tm:.0f} K: {4*SIGMA*Tm**3:.2f} eps W/(m2 K);"
          f" eps {EPS_RANGE[0]} to {EPS_RANGE[1]} gives {hr[0]:.2f} to {hr[1]:.2f}")
    vals = list(hc.values())
    lo, hi = min(vals), max(vals)
    print(f"  Natural convection, cylinder: {lo:.1f} to {hi:.1f} W/(m2 K). Laminar h ~ dT^(1/4), so the"
          f" small-signal coefficient seen by the oscillation is 1.25 h: {1.25*lo:.1f} to {1.25*hi:.1f}.")
    print(f"  Expected total (oscillation): {1.25*lo+hr[0]:.1f} to {1.25*hi+hr[1]:.1f} W/(m2 K);"
          f" measured {hmeas[0]:.1f} +/- {hmeas[2]:.1f}, ratio {hmeas[0]/(1.25*hi+hr[1]):.1f} to"
          f" {hmeas[0]/(1.25*lo+hr[0]):.1f}")


def write_table(rows, comb, D, sD, L, sL, a):
    R = D / 2
    A, Pm = np.pi * R * R, np.pi * D
    f = lambda key, s=1: comb[("all", key)]
    lines = [
        "| Quantity | Value | Uncertainty | Unit | Source |",
        "|---|---|---|---|---|",
        "| Forcing periods | " + ", ".join(f"{P:.0f}" for P in sorted({r['period_s'] for r in rows})) + " | exact (Arduino clock) | s | run files, `angstrom_tec.ino` |",
        "| ω = 2π/period | " + ", ".join(f"{2*np.pi/P:.4f}" for P in sorted({r['period_s'] for r in rows})) + " | exact | rad/s | from the period |",
        "| Sensor positions T1 to T5 | 0, 25.4, 50.8, 76.2, 101.6 | T1 0 (defines x = 0); T2 to T5 ±1 each | mm | tape 28 Oct, calipers 10 and 18 Nov; `sensor_map.csv` |",
        f"| Diameter D | {D*1e3:.3f} | {sD*1e3:.3f} | mm | calipers, 3 readings; `rod_geometry.csv` |",
        f"| Radius R = D/2 | {R*1e3:.3f} | {sD/2*1e3:.3f} | mm | from D |",
        f"| Area A = πR² | {A*1e6:.2f} | {2*A*sD/D*1e6:.2f} | mm² | from D |",
        f"| Perimeter P = πD | {Pm*1e3:.2f} | {np.pi*sD*1e3:.2f} | mm | from D |",
        f"| A/P = R/2 | {R/2*1e3:.4f} | {sD/4*1e3:.4f} | mm | from D |",
        f"| Analysis length L (T1 hole to tip) | {L*1e3:.1f} | {sL*1e3:.1f} | mm | ruler; `rod_geometry.csv` |",
    ]
    for r in rows:
        lines.append(f"| q, q′: {r['window']} ({r['cycles']} settled cycles) | {r['q']:.2f}, {r['qp']:.2f} |"
                     f" {r['s_q']:.2f}, {r['s_qp']:.2f} (stat) | 1/m | finite-rod fit of `{r['file']}` |")
    for key, label, sc, unit, src in (
            ("kappa", "κ = ω/(2qq′)", 1e5, "10⁻⁵ m²/s", f"derived, weighted over {len(rows)} windows ({a.weighting} weighting)"),
            ("nu", "ν = κ(q² − q′²)", 1e3, "10⁻³ 1/s", f"derived, weighted over {len(rows)} windows ({a.weighting} weighting)")):
        m, ss, st, chi2, dof = f(key)
        lines.append(f"| {label} | {m*sc:.2f} | {ss*sc:.2f} stat, {st*sc:.2f} total (χ² {chi2:.1f}/{dof}) | {unit} | {src} |")
    src = "ASM Material Data Sheet, Aluminum 6061-T6 (MatWeb, ma6061t6; Aluminum Association typical values)"
    wiki = "Wikipedia, 6061 aluminium alloy"
    lines += [
        f"| ρ (6061-T6) | {RHO:.0f} | ±{100*RHO_UNC:g} % ({RHO*RHO_UNC:.0f}), assigned | kg/m³ |"
        f" {src}: 2.7 g/cc; {wiki}: 2.70 g/cm³ |",
        f"| c (6061-T6) | {C_P:.0f} | ±{100*C_UNC:g} % ({C_P*C_UNC:.0f}), assigned | J/(kg K) |"
        f" {src}: 0.896 J/g-°C; {wiki}: 897 J/(kg K) |",
    ]
    mat = np.hypot(RHO_UNC, C_UNC)
    for key, label, unit in (("k", "k = κρc", "W/(m K)"), ("h", "h = νρcA/P", "W/(m² K)")):
        m, ss, st, chi2, dof = f(key)
        prec = 0 if key == "k" else 1
        tm = np.hypot(st, m * mat)
        lines.append(f"| {label} | {m:.{prec}f} | {ss:.{prec}f} stat, {st:.{prec}f} with geometry,"
                     f" {tm:.{prec}f} with ρ and c (χ² {chi2:.1f}/{dof}) | {unit} | derived |")
    lines.append(f"| k, literature (6061-T6) | {K_LIT:.0f} typical at 77 °F; 6061 range {K_LIT_RANGE[0]:.0f} to"
                 f" {K_LIT_RANGE[1]:.0f} over tempers | | W/(m K) | {src}; {wiki} |")
    lines.append(f"| k, pure aluminium, 300 K | {K_PURE_AL:.0f} | | W/(m K) |"
                 " Engineering ToolBox, Aluminum - Thermophysical Properties |")
    with open(os.path.join(D8, "part2_parameter_table.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
