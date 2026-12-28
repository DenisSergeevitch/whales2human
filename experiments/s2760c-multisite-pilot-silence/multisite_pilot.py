#!/usr/bin/env python3
"""S2760C multi-site pilot-whale silence replication, sperm-whale contrast, and spatial placebo.

Uses Cohen et al. (2023) CC0 5-minute bin tables from Zenodo 10017459 (Dryad D1WS32).
Zero raw audio downloaded.

Modes:
  dev-check : Reproduces published T-2769 Cuvier@HAT numbers ONLY (zero unseen sites read).
  trials    : Blind whole-day shifted-table power and false-positive calibration (zero real outcomes).
  score     : Runs the frozen 3-arm test across all 11 Atlantic sites (ONLY after plan commit).

Usage:
  python3 -I experiments/s2760c-multisite-pilot-silence/multisite_pilot.py \
    --data-dir "$DATA" --mode dev-check --out-dir "$OUT"
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

SITES = "HZ OC NC BC WC NFC HAT GS BP BS JAX".split()
NEIGHBORS = {
    "HZ": "OC",
    "OC": "NC",
    "NC": "BC",
    "BC": "WC",
    "WC": "NFC",
    "NFC": "WC",
    "GS": "BP",
    "BP": "GS",
    "BS": "BP",
    "JAX": "BS",
}
BEAKED = ["Cuvier", "Sowerby", "True", "Gervais", "Blainville"]
PILOT = "ShortFinnedPilotWhale"
DOLPHIN = "ShortBeakedCommonDolphin"
OTHER = ["RissoGg1", "RissoGg2"]

# Exact T-2769 visit & window definitions (5-minute bins)
GAP = 15            # 75 min gap ends a visit
MINB = 2            # >= 2 bins with visitor clicks
MAXL = 72           # < 6 h from first to last bin
HOUR = 12           # 1 h = 12 bins
W0, W1 = 3, 15      # 15 to 75 min after last (or before first) visitor click
DAYS = 30           # comparison window: 2 to 30 days away
SHIFT, STEP = 24, 2 # within +/-2 h of clock time in 10-min steps
MIND = 5            # >= 5 distinct visitor-free comparison days
CLEAN = 0.5         # >= 50% of scored bins free of dolphins & pilot whales
SWAP_HAT = 957 * 288 + 176  # 14 Dec 2018 14:40 UTC recorder swap at HAT
WEEK_BINS = 2016    # 7 * 288 bins per calendar week

# Pre-registered inference & gate parameters
BOOT = 4000
WIDE = 1.25         # T-2769 shifted-table variance inflation factor
SEED = 20261226
MIN_PRES_BEAKED = 0.001
MIN_PRES_SPERM = 0.005
NO_BOUND_ARM1 = 0.25
NO_BOUND_ARM2 = 0.15

OFF = np.array([j * 288 + i for j in range(-DAYS, DAYS + 1) if abs(j) >= 2 for i in range(-SHIFT, SHIFT + 1, STEP)])
ND = 2 * (DAYS - 1)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_checksums(data_dir, sha_file):
    expected = {}
    for line in Path(sha_file).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        digest, fname = line.split()
        expected[fname] = digest
    for fname, digest in sorted(expected.items()):
        fp = Path(data_dir) / fname
        if not fp.exists():
            raise FileNotFoundError(f"Missing required CSV: {fp}")
        got = sha256_file(fp)
        if got != digest:
            raise ValueError(f"SHA-256 mismatch for {fname}: got {got}, expected {digest}")
    return expected


def load_csv_all(data_dir, name):
    arrs = [[] for _ in SITES]
    with open(Path(data_dir) / f"{name}_5minBin.csv") as f:
        hdr = [x.replace("WAT_", "") for x in f.readline().strip().split(",")[1:]]
        assert hdr == SITES, (name, hdr)
        for line in f:
            a = line.rstrip("\r\n").split(",")
            if len(a) == 12:
                for i in range(11):
                    arrs[i].append(float(a[i + 1]) if a[i + 1] not in ("", "NaN") else np.nan)
    return {s: np.array(arrs[i], float) for i, s in enumerate(SITES)}


def build_site(raw, site, resident):
    c = raw[resident][site].copy()
    p = raw[PILOT][site]
    d = raw[DOLPHIN][site]
    o = sum(np.nan_to_num(raw[n][site]) for n in OTHER)
    ok = ~(np.isnan(c) | np.isnan(p) | np.isnan(d))
    c[~ok] = np.nan
    e = np.r_[False, ok, False].astype(int)
    a = np.flatnonzero(np.diff(e)).reshape(-1, 2)
    dep = np.zeros(len(c), int)
    k = 0
    last = 0
    for x, y in a:
        k += not (k and x - last < 12)
        dep[x:y] = k
        last = y
    if site == "HAT":
        dep[SWAP_HAT:] += dep[SWAP_HAT:] > 0
    return dict(c=c, dep=dep, p=np.nan_to_num(p), d=np.nan_to_num(d), o=o, site=site, resident=resident)


def get_visits(v):
    k = np.flatnonzero(v > 0)
    if len(k) == 0:
        return np.array([], int), np.array([], int), np.array([], int)
    cut = np.flatnonzero(np.diff(k) > GAP)
    return k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]], np.diff(np.r_[0, cut + 1, len(k)])


def pick_visits(D, arm):
    s, l, n = get_visits(D["p"] if arm == "p" else D["d"])
    if len(s) == 0:
        return s, l
    q = np.r_[0, np.cumsum(D["p"] > 0)]
    L = len(D["c"])
    g = (n >= MINB) & (l - s < MAXL)
    if arm == "d":
        g &= q[np.minimum(l + GAP + 1, L)] - q[np.maximum(s - GAP, 0)] == 0
    return s[g], l[g]


class View:
    def __init__(self, D, arm, flip):
        f = (lambda x: x[::-1]) if flip else (lambda x: x)
        c, self.dep = f(D["c"]), f(D["dep"])
        any_ = f((D["p"] > 0) | (D["d"] > 0) | (D["o"] > 0))
        busy = f((D["p"] > 0) | ((D["d"] > 0) & (arm == "d")))
        rec = ~np.isnan(c)
        hit = np.nan_to_num(c) > 0
        S = lambda x: np.r_[0, np.cumsum(x)]
        self.L = len(c)
        self.n, self.b = S(rec & ~any_), S(hit & ~any_)
        self.rn, self.rb, self.q = S(rec), S(hit), S(busy)
        r = np.arange(self.L)
        g = lambda h: np.where(np.isnan(h), 9, np.where(h <= 0, 0, np.where(h <= 0.5, 1, 2)))
        a, b = g(self.before(r, -HOUR, 0)), g(self.before(r, -2 * HOUR, -HOUR))
        self.st = np.where((a == 9) | (b == 9), -1, 3 * a + b)

    def share(self, n, b, r, x, y, least):
        lo, hi = np.clip(r + x, 0, self.L), np.clip(r + y, 0, self.L)
        m = n[hi] - n[lo]
        with np.errstate(all="ignore"):
            return np.where((m >= least * (y - x)) & (m > 0), (b[hi] - b[lo]) / np.maximum(m, 1), np.nan)

    def before(self, r, x, y):
        return self.share(self.rn, self.rb, r, x, y, 0.75)

    def after(self, r, x, y):
        return self.share(self.n, self.b, r, x, y, CLEAN)

    def free(self, s, l):
        lo, hi = np.clip(s - GAP, 0, self.L - 1), np.clip(l + GAP, 0, self.L - 1)
        return (self.q[hi + 1] - self.q[lo] == 0) & (self.dep[lo] == self.dep[hi]) & (self.dep[lo] > 0)


def rows_matched(w, s, l):
    if len(s) == 0:
        return np.array([], int), np.array([]), np.array([])
    o, st = w.after(l + 1, W0, W1), w.st[s]
    k = np.flatnonzero((st > 0) & ~np.isnan(o))
    if len(k) == 0:
        return np.array([], int), np.array([]), np.array([])
    i = s[k][:, None] + OFF
    d = (l - s)[k][:, None]
    ok = (i >= 2 * HOUR) & (i + d + GAP + 1 < w.L)
    i = np.where(ok, i, 0)
    ok &= w.free(i, i + d) & (w.dep[i] == w.dep[s[k]][:, None])
    e = w.after(i + d + 1, W0, W1)
    ok &= ~np.isnan(e)
    si, sk = w.st[i], st[k][:, None]
    ok &= (si > 0)
    exp = np.full(len(k), np.nan)
    for f in (3, 1):
        m = ok & (si // (1 if f == 3 else 3) == sk // (1 if f == 3 else 3))
        days = m.reshape(len(k), ND, -1).any(2).sum(1)
        u = np.isnan(exp) & (days >= MIND)
        if u.any():
            exp[u] = np.where(m[u], e[u], 0).sum(1) / m[u].sum(1)
    g = ~np.isnan(exp)
    return k[g], o[k][g], exp[g]


def table_matched(D, arm, custom_vis=None):
    """Columns: week, dir (1 fwd, -1 mirror), o, e, len_bins, loudness, site_idx, sp_idx."""
    s, l = custom_vis if custom_vis is not None else pick_visits(D, arm)
    if len(s) == 0:
        return np.empty((0, 6))
    v = D["p"] if custom_vis is not None else D[arm]
    L = len(v) - 1
    cv, cn = np.r_[0, np.cumsum(v)], np.r_[0, np.cumsum(v > 0)]
    out = []
    for dr in (1, -1):
        w = View(D, arm, dr < 0)
        k, o, e = rows_matched(w, s, l) if dr > 0 else rows_matched(w, L - l, L - s)
        if len(k) == 0:
            continue
        a, b = s[k], l[k]
        size = (cv[b + 1] - cv[a]) / np.maximum(cn[b + 1] - cn[a], 1)
        out.append(np.c_[a // WEEK_BINS, np.full(len(k), dr), o, e, b - a + 1, size])
    return np.concatenate(out) if out else np.empty((0, 6))


def rows_direct_ab(D, arm, custom_vis=None, v_override=None):
    """Direct clock-matched After (15-75m after) vs Before (15-75m before) across all eligible visits.

    Columns: week, o_aft, exp_aft, o_bef, exp_bef, len_bins, loudness.
    """
    s, l = custom_vis if custom_vis is not None else pick_visits(D, arm)
    if len(s) == 0:
        return np.empty((0, 7))
    w = View(D, arm, False)
    o_aft = w.after(l + 1, W0, W1)
    o_bef = w.after(s, -W1, -W0)
    k = np.flatnonzero(~np.isnan(o_aft) & ~np.isnan(o_bef) & (s >= W1) & (l + 1 + W1 <= w.L))
    if len(k) == 0:
        return np.empty((0, 7))
    i = s[k][:, None] + OFF
    d = (l - s)[k][:, None]
    ok = (i >= W1) & (i + d + GAP + 1 < w.L)
    i = np.where(ok, i, 0)
    ok &= w.free(i, i + d) & (w.dep[i] == w.dep[s[k]][:, None])
    ea = w.after(i + d + 1, W0, W1)
    eb = w.after(i, -W1, -W0)
    ok &= ~np.isnan(ea) & ~np.isnan(eb)
    days = ok.reshape(len(k), ND, -1).any(2).sum(1)
    good = days >= MIND
    if not good.any():
        return np.empty((0, 7))
    idx = k[good]
    mg = ok[good]
    exp_a = np.where(mg, ea[good], 0).sum(1) / mg.sum(1)
    exp_b = np.where(mg, eb[good], 0).sum(1) / mg.sum(1)
    v = v_override if v_override is not None else D[arm]
    cv, cn = np.r_[0, np.cumsum(v)], np.r_[0, np.cumsum(v > 0)]
    a, b = s[idx], l[idx]
    size = (cv[b + 1] - cv[a]) / np.maximum(cn[b + 1] - cn[a], 1)
    return np.c_[a // WEEK_BINS, o_aft[idx], exp_a, o_bef[idx], exp_b, b - a + 1, size]


def weigh_2(P, Q, col_l, col_s):
    if len(P) == 0 or len(Q) == 0:
        return np.ones(len(P)), np.ones(len(Q))
    le = np.percentile(P[:, col_l], [100 / 3, 200 / 3])
    se = np.percentile(P[:, col_s], [25, 50, 75])
    f = lambda T: 4 * np.searchsorted(le, T[:, col_l], "left") + np.searchsorted(se, T[:, col_s], "left")
    a = np.bincount(f(P), minlength=12)
    b = np.bincount(f(Q), minlength=12)
    t = np.maximum(a + b, 1)
    return (b / t)[f(P)], (a / t)[f(Q)]


def _ab_val(sums):
    # sums: (o_aft, e_aft, o_bef, e_bef)
    with np.errstate(all="ignore"):
        return (1.0 - sums[..., 0] / sums[..., 1]) - (1.0 - sums[..., 2] / sums[..., 3])


def eval_direct_ab_arm(p_recs, d_recs, nb_recs, rng, no_bound, require_lospo=False, require_spatial=False):
    """Evaluate Direct After-Before arm with 4,000-draw whole-calendar-week bootstrap stretched by 1.25x."""
    P = np.vstack([r["arr"] for r in p_recs]) if p_recs else np.empty((0, 7))
    Q = np.vstack([r["arr"] for r in d_recs]) if d_recs else np.empty((0, 7))
    p_sites = np.array([s for r in p_recs for s in [r["site"]] * len(r["arr"])])
    p_spp = np.array([s for r in p_recs for s in [r["species"]] * len(r["arr"])])

    wp, wq = weigh_2(P, Q, 5, 6)
    has_nb = nb_recs is not None and len(nb_recs) > 0
    N = np.vstack([r["arr"] for r in nb_recs]) if has_nb else np.empty((0, 7))

    week_keys = sorted(set(P[:, 0].astype(int).tolist()) | set(Q[:, 0].astype(int).tolist()) | (set(N[:, 0].astype(int).tolist()) if len(N) else set()))
    wk_idx = {k: i for i, k in enumerate(week_keys)}
    # 16 columns: P(4), Pw(4), Qw(4), N(4)
    G = np.zeros((len(week_keys), 16), float)
    for arr, wt, off in [(P, np.ones(len(P)), 0), (P, wp, 4), (Q, wq, 8), (N, np.ones(len(N)), 12)]:
        if len(arr):
            wi = np.array([wk_idx[int(x)] for x in arr[:, 0]], int)
            for c in range(4):
                np.add.at(G[:, off + c], wi, arr[:, c + 1] * wt)

    tot = G.sum(axis=0)
    m_p = float(_ab_val(tot[0:4]))
    m_pw = float(_ab_val(tot[4:8]))
    m_qw = float(_ab_val(tot[8:12]))
    m_nb = float(_ab_val(tot[12:16])) if len(N) else float("nan")

    w_draws = rng.multinomial(len(week_keys), np.full(len(week_keys), 1.0 / len(week_keys)), size=BOOT) @ G
    bp = m_p + WIDE * (_ab_val(w_draws[:, 0:4]) - m_p)
    bpw = m_pw + WIDE * (_ab_val(w_draws[:, 4:8]) - m_pw)
    bqw = m_qw + WIDE * (_ab_val(w_draws[:, 8:12]) - m_qw)
    bnb = (m_nb + WIDE * (_ab_val(w_draws[:, 12:16]) - m_nb)) if len(N) else None

    ci_p = [round(float(x), 4) for x in np.nanpercentile(bp, [2.5, 97.5])]
    ci_pw = [round(float(x), 4) for x in np.nanpercentile(bpw, [2.5, 97.5])]
    ci_qw = [round(float(x), 4) for x in np.nanpercentile(bqw, [2.5, 97.5])]
    pd_p5, pd_p95 = [float(x) for x in np.nanpercentile(bpw - bqw, [5, 95])]
    ci_nb = [round(float(x), 4) for x in np.nanpercentile(bnb, [2.5, 97.5])] if bnb is not None else None
    sp_diff_p5 = float(np.nanpercentile(bp - bnb, 5)) if bnb is not None else float("nan")

    # Leave-one-site-out and leave-one-species-out
    loso = {}
    for st in sorted(set(p_sites.tolist())):
        sub = P[p_sites != st]
        if len(sub):
            loso[st] = round(float(_ab_val(sub[:, 1:5].sum(axis=0))), 4)
    min_loso = float(min(loso.values())) if loso else float("nan")

    lospo = {}
    if require_lospo:
        for sp in sorted(set(p_spp.tolist())):
            sub = P[p_spp != sp]
            if len(sub):
                lospo[sp] = round(float(_ab_val(sub[:, 1:5].sum(axis=0))), 4)
    min_lospo = float(min(lospo.values())) if lospo else float("nan")

    # Spatial placebo gate
    spatial_ok = True
    if require_spatial:
        if bnb is None or not np.isfinite(m_nb):
            spatial_ok = False
        else:
            spatial_ok = bool((sp_diff_p5 > 0.0) or ((ci_nb[0] <= 0.0 <= ci_nb[1]) and (m_nb < m_p / 2.0)))

    n_sites = len(set(p_sites.tolist()))
    support_ok = bool((len(P) >= 500) and (n_sites >= 5))

    base_ok = bool(
        support_ok
        and m_p >= 0.10
        and ci_p[0] > 0.0
        and np.isfinite(min_loso) and min_loso >= 0.05
        and ((not require_lospo) or (np.isfinite(min_lospo) and min_lospo >= 0.05))
        and spatial_ok
    )
    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif base_ok and pd_p5 > 0.0:
        verdict = "QUIET AFTER PILOT WHALES"
    elif base_ok and m_qw >= 0.10 and ci_qw[0] > 0.0:
        verdict = "QUIET AFTER BOTH"
    elif ci_p[0] > -no_bound and ci_p[1] < no_bound:
        verdict = f"NO SILENCE >= {int(round(no_bound * 100))}%"
    else:
        verdict = "UNDECIDED"

    return {
        "verdict": verdict,
        "support_ok": support_ok,
        "n_pilot": int(len(P)),
        "n_dolphin": int(len(Q)),
        "n_spatial_placebo": int(len(N)),
        "n_weeks": int(len(week_keys)),
        "n_sites": int(n_sites),
        "d_ab_pilot": round(m_p, 4),
        "ci95_pilot": ci_p,
        "d_ab_pilot_w": round(m_pw, 4),
        "ci95_pilot_w": ci_pw,
        "d_ab_dolphin_w": round(m_qw, 4),
        "ci95_dolphin_w": ci_qw,
        "pilot_minus_dolphin_w": round(m_pw - m_qw, 4),
        "pilot_minus_dolphin_p5_p95": [round(pd_p5, 4), round(pd_p95, 4)],
        "d_ab_spatial": round(m_nb, 4) if np.isfinite(m_nb) else None,
        "ci95_spatial": ci_nb,
        "own_minus_spatial_p5": round(sp_diff_p5, 4) if np.isfinite(sp_diff_p5) else None,
        "spatial_ok": spatial_ok,
        "loso": loso,
        "min_loso": round(min_loso, 4) if np.isfinite(min_loso) else None,
        "lospo": lospo if require_lospo else {},
        "min_lospo": round(min_lospo, 4) if (require_lospo and np.isfinite(min_lospo)) else None,
        "loss_after_pilot": round(float(1.0 - tot[0] / tot[1]), 4) if tot[1] > 0 else None,
        "loss_before_pilot": round(float(1.0 - tot[2] / tot[3]), 4) if tot[3] > 0 else None,
        "loss_after_dolphin_w": round(float(1.0 - tot[8] / tot[9]), 4) if tot[9] > 0 else None,
        "loss_before_dolphin_w": round(float(1.0 - tot[10] / tot[11]), 4) if tot[11] > 0 else None,
    }


def eval_matched_secondary(p_recs, d_recs, rng):
    P = np.vstack([r["arr"] for r in p_recs]) if p_recs else np.empty((0, 6))
    Q = np.vstack([r["arr"] for r in d_recs]) if d_recs else np.empty((0, 6))
    Pf, Pm = P[P[:, 1] == 1], P[P[:, 1] == -1]
    Qf, Qm = Q[Q[:, 1] == 1], Q[Q[:, 1] == -1]
    if len(Pf) == 0:
        return {}
    wp, wq = weigh_2(Pf, Qf, 4, 5)
    loss_p = float(1.0 - Pf[:, 2].sum() / Pf[:, 3].sum())
    loss_m = float(1.0 - Pm[:, 2].sum() / Pm[:, 3].sum()) if len(Pm) else float("nan")
    loss_pw = float(1.0 - (Pf[:, 2] * wp).sum() / (Pf[:, 3] * wp).sum())
    loss_qw = float(1.0 - (Qf[:, 2] * wq).sum() / (Qf[:, 3] * wq).sum()) if len(Qf) else float("nan")
    # Quick week-bootstrap CI for matched pilot & mirror
    wks = sorted(set(Pf[:, 0].astype(int).tolist()) | set(Pm[:, 0].astype(int).tolist()))
    wi_map = {k: i for i, k in enumerate(wks)}
    G = np.zeros((len(wks), 4), float)
    for arr, off in [(Pf, 0), (Pm, 2)]:
        if len(arr):
            wi = np.array([wi_map[int(x)] for x in arr[:, 0]], int)
            np.add.at(G[:, off], wi, arr[:, 2])
            np.add.at(G[:, off + 1], wi, arr[:, 3])
    wd = rng.multinomial(len(wks), np.full(len(wks), 1.0 / len(wks)), size=BOOT) @ G
    with np.errstate(all="ignore"):
        bp = loss_p + WIDE * ((1.0 - wd[:, 0] / wd[:, 1]) - loss_p)
        bm = loss_m + WIDE * ((1.0 - wd[:, 2] / wd[:, 3]) - loss_m)
    return {
        "n_pilot": int(len(Pf)),
        "n_mirror": int(len(Pm)),
        "n_dolphin": int(len(Qf)),
        "loss_after": round(loss_p, 4),
        "ci95_after": [round(float(x), 4) for x in np.nanpercentile(bp, [2.5, 97.5])],
        "loss_mirror": round(loss_m, 4) if np.isfinite(loss_m) else None,
        "ci95_mirror": [round(float(x), 4) for x in np.nanpercentile(bm, [2.5, 97.5])] if np.isfinite(loss_m) else None,
        "after_minus_mirror": round(loss_p - loss_m, 4) if np.isfinite(loss_m) else None,
        "weighted_pilot": round(loss_pw, 4),
        "weighted_dolphin": round(loss_qw, 4) if np.isfinite(loss_qw) else None,
    }


def write_csv(path, rows):
    if not rows:
        path.write_text("")
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def cmd_dev_check(args):
    sha_file = Path(args.sha_file)
    verify_checksums(args.data_dir, sha_file)
    raw = {nm: load_csv_all(args.data_dir, nm) for nm in ["Cuvier", PILOT, DOLPHIN] + OTHER}
    D = build_site(raw, "HAT", "Cuvier")
    Pm = table_matched(D, "p")
    Qm = table_matched(D, "d")
    Pf, Pm_m = Pm[Pm[:, 1] == 1], Pm[Pm[:, 1] == -1]
    Qf = Qm[Qm[:, 1] == 1]
    wp, wq = weigh_2(Pf, Qf, 4, 5)
    ab_p = rows_direct_ab(D, "p")
    ab_d = rows_direct_ab(D, "d")
    wabp, wabd = weigh_2(ab_p, ab_d, 5, 6)
    out = {
        "site": "HAT",
        "species": "Cuvier",
        "note": "Dev check ONLY on already-published T-2769 Cuvier@HAT; zero unseen sites read.",
        "matched_n_pilot": int(len(Pf)),
        "matched_missing": round(float(1.0 - Pf[:, 2].sum() / Pf[:, 3].sum()), 4),
        "matched_mirror": round(float(1.0 - Pm_m[:, 2].sum() / Pm_m[:, 3].sum()), 4),
        "matched_weighted_pilot": round(float(1.0 - (Pf[:, 2] * wp).sum() / (Pf[:, 3] * wp).sum()), 4),
        "matched_weighted_dolphin": round(float(1.0 - (Qf[:, 2] * wq).sum() / (Qf[:, 3] * wq).sum()), 4),
        "matched_n_dolphin": int(len(Qf)),
        "direct_ab_n_pilot": int(len(ab_p)),
        "direct_ab_n_dolphin": int(len(ab_d)),
        "direct_ab_pilot": round(float(_ab_val(ab_p[:, 1:5].sum(axis=0))), 4),
        "direct_ab_pilot_w": round(float(_ab_val((ab_p[:, 1:5] * wabp[:, None]).sum(axis=0))), 4),
        "direct_ab_dolphin_w": round(float(_ab_val((ab_d[:, 1:5] * wabd[:, None]).sum(axis=0))), 4),
    }
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "dev_check.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


def cmd_score(args):
    sha_map = verify_checksums(args.data_dir, args.sha_file)
    raw = {nm: load_csv_all(args.data_dir, nm) for nm in BEAKED + ["SpermWhale", PILOT, DOLPHIN] + OTHER}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    # Identify active strata using marginal species presence ONLY
    arm1_pairs = [
        (s, sp)
        for s in SITES if s != "HAT"
        for sp in BEAKED
        if not (s == "GS" and sp == "Gervais") and np.nanmean(raw[sp][s] > 0) >= MIN_PRES_BEAKED
    ]
    arm2_pairs = [(s, "SpermWhale") for s in SITES if np.nanmean(raw["SpermWhale"][s] > 0) >= MIN_PRES_SPERM]

    # Collect Arm 1 (unseen non-HAT beaked whales)
    a1_p, a1_d, a1_mp, a1_md = [], [], [], []
    strata_rows = []
    for s, sp in arm1_pairs:
        D = build_site(raw, s, sp)
        ap = rows_direct_ab(D, "p")
        ad = rows_direct_ab(D, "d")
        mp = table_matched(D, "p")
        md = table_matched(D, "d")
        if len(ap):
            a1_p.append({"site": s, "species": sp, "arr": ap})
        if len(ad):
            a1_d.append({"site": s, "species": sp, "arr": ad})
        if len(mp):
            a1_mp.append({"site": s, "species": sp, "arr": mp})
        if len(md):
            a1_md.append({"site": s, "species": sp, "arr": md})
        strata_rows.append({
            "arm": "arm1_beaked", "site": s, "species": sp,
            "n_ab_pilot": len(ap),
            "d_ab_pilot": round(float(_ab_val(ap[:, 1:5].sum(axis=0))), 4) if len(ap) else "",
            "n_ab_dolphin": len(ad),
            "d_ab_dolphin": round(float(_ab_val(ad[:, 1:5].sum(axis=0))), 4) if len(ad) else "",
            "n_matched_pilot": int((mp[:, 1] == 1).sum()) if len(mp) else 0,
        })

    # Collect Arm 3 (Spatial Placebo: Pilot visits at non-HAT Site i -> clean neighbor Site j)
    nb_recs = []
    for s in SITES:
        if s == "HAT":
            continue
        nb = NEIGHBORS[s]
        p_s = np.nan_to_num(raw[PILOT][s])
        p_nb = np.nan_to_num(raw[PILOT][nb])
        ok_nb = ~np.isnan(raw[PILOT][nb])
        ps, pl, pn = get_visits(p_s)
        g = (pn >= MINB) & (pl - ps < MAXL)
        ps, pl = ps[g], pl[g]
        q_nb = np.r_[0, np.cumsum(p_nb > 0)]
        L = len(p_nb)
        clean_nb = (q_nb[np.minimum(pl + GAP + 1, L)] - q_nb[np.maximum(ps - GAP, 0)] == 0) & ok_nb[ps]
        vis_nb = (ps[clean_nb], pl[clean_nb])
        if len(vis_nb[0]) == 0:
            continue
        for sp in BEAKED:
            if (nb == "GS" and sp == "Gervais") or np.nanmean(raw[sp][nb] > 0) < MIN_PRES_BEAKED:
                continue
            D_nb = build_site(raw, nb, sp)
            arr = rows_direct_ab(D_nb, "p", custom_vis=vis_nb, v_override=p_s)
            if len(arr):
                nb_recs.append({"site": nb, "source_site": s, "species": sp, "arr": arr})

    # Collect Arm 2 (Atlantic Sperm Whales, all 11 sites)
    a2_p, a2_d, a2_mp, a2_md = [], [], [], []
    for s, sp in arm2_pairs:
        D = build_site(raw, s, sp)
        ap = rows_direct_ab(D, "p")
        ad = rows_direct_ab(D, "d")
        mp = table_matched(D, "p")
        md = table_matched(D, "d")
        if len(ap):
            a2_p.append({"site": s, "species": sp, "arr": ap})
        if len(ad):
            a2_d.append({"site": s, "species": sp, "arr": ad})
        if len(mp):
            a2_mp.append({"site": s, "species": sp, "arr": mp})
        if len(md):
            a2_md.append({"site": s, "species": sp, "arr": md})
        strata_rows.append({
            "arm": "arm2_sperm", "site": s, "species": sp,
            "n_ab_pilot": len(ap),
            "d_ab_pilot": round(float(_ab_val(ap[:, 1:5].sum(axis=0))), 4) if len(ap) else "",
            "n_ab_dolphin": len(ad),
            "d_ab_dolphin": round(float(_ab_val(ad[:, 1:5].sum(axis=0))), 4) if len(ad) else "",
            "n_matched_pilot": int((mp[:, 1] == 1).sum()) if len(mp) else 0,
        })

    # Export week-level aggregated tables for zero-shared-code recount.py
    def dump_week_csv(path, recs, arm_tag, include_species=True):
        rows = []
        for r in recs:
            arr = r["arr"]
            for row in arr:
                rows.append({
                    "arm": arm_tag,
                    "site": r["site"],
                    "species": r["species"] if include_species else "SpermWhale",
                    "week": int(row[0]),
                    "o_aft": round(float(row[1]), 6),
                    "exp_aft": round(float(row[2]), 6),
                    "o_bef": round(float(row[3]), 6),
                    "exp_bef": round(float(row[4]), 6),
                    "len_bins": int(row[5]),
                    "loudness": round(float(row[6]), 4),
                })
        write_csv(path, rows)

    dump_week_csv(out_dir / "arm1_pilot.csv", a1_p, "pilot")
    dump_week_csv(out_dir / "arm1_dolphin.csv", a1_d, "dolphin")
    dump_week_csv(out_dir / "arm3_spatial.csv", nb_recs, "spatial")
    dump_week_csv(out_dir / "arm2_pilot.csv", a2_p, "pilot", include_species=False)
    dump_week_csv(out_dir / "arm2_dolphin.csv", a2_d, "dolphin", include_species=False)
    write_csv(out_dir / "strata.csv", strata_rows)

    arm1_res = eval_direct_ab_arm(a1_p, a1_d, nb_recs, rng, NO_BOUND_ARM1, require_lospo=True, require_spatial=True)
    arm1_sec = eval_matched_secondary(a1_mp, a1_md, rng)
    arm2_res = eval_direct_ab_arm(a2_p, a2_d, None, rng, NO_BOUND_ARM2, require_lospo=False, require_spatial=False)
    arm2_sec = eval_matched_secondary(a2_mp, a2_md, rng)

    summary = {
        "inputs_sha256": sha_map,
        "seed": SEED,
        "boot_draws": BOOT,
        "variance_inflate": WIDE,
        "n_arm1_strata": len(arm1_pairs),
        "n_arm2_strata": len(arm2_pairs),
        "arm1_beaked_direct_ab": arm1_res,
        "arm1_beaked_matched_secondary": arm1_sec,
        "arm2_sperm_direct_ab": arm2_res,
        "arm2_sperm_matched_secondary": arm2_sec,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def cmd_trials(args):
    verify_checksums(args.data_dir, args.sha_file)
    raw = {nm: load_csv_all(args.data_dir, nm) for nm in BEAKED + ["SpermWhale", PILOT, DOLPHIN] + OTHER}
    arm1_pairs = [
        (s, sp) for s in SITES if s != "HAT" for sp in BEAKED
        if not (s == "GS" and sp == "Gervais") and np.nanmean(raw[sp][s] > 0) >= MIN_PRES_BEAKED
    ]
    arm2_pairs = [(s, "SpermWhale") for s in SITES if np.nanmean(raw["SpermWhale"][s] > 0) >= MIN_PRES_SPERM]
    rng = np.random.default_rng(SEED)
    n_w = args.worlds

    for label, pairs, sizes in [
        ("Arm 1 Beaked (non-HAT)", arm1_pairs, [("null", "", 0.0), ("plant_25", "silent", 0.25), ("plant_35", "silent", 0.35)]),
        ("Arm 2 Sperm (11 sites)", arm2_pairs, [("null", "", 0.0), ("plant_15", "silent", 0.15), ("plant_20", "silent", 0.20)]),
    ]:
        pool = [build_site(raw, s, sp) for s, sp in pairs]
        print(f"\n=== BLIND TRIALS: {label} ({n_w} worlds) ===", flush=True)
        for slbl, plant, sz in sizes:
            vals = []
            for _ in range(n_w):
                j = 288 * int(rng.integers(14, 1082))
                ps = []
                for D in pool:
                    E = {k: np.where(D["dep"] > 0, np.roll(D[k], j), 0) for k in "pdo"}
                    E["dep"] = D["dep"]
                    c = D["c"].copy()
                    if plant == "silent":
                        s, l, _ = get_visits(E["p"])
                        for a, b in zip(s, l):
                            if rng.random() < sz:
                                c[a:b + 1 + W1] *= 0
                    E["c"] = c
                    ap = rows_direct_ab(E, "p")
                    if len(ap):
                        ps.append(ap)
                P = np.vstack(ps)
                vals.append(float(_ab_val(P[:, 1:5].sum(axis=0))))
            arr = np.array(vals)
            print(f"  {slbl:10s}: mean={arr.mean():+.3f} sd={arr.std(ddof=1):.3f}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--sha-file", default="experiments/s2760c-multisite-pilot-silence/inputs.sha256")
    ap.add_argument("--mode", choices=["dev-check", "trials", "score"], required=True)
    ap.add_argument("--out-dir", default="experiments/s2760c-multisite-pilot-silence/results")
    ap.add_argument("--worlds", type=int, default=40)
    args = ap.parse_args()
    if args.mode == "dev-check":
        cmd_dev_check(args)
    elif args.mode == "trials":
        cmd_trials(args)
    else:
        cmd_score(args)


if __name__ == "__main__":
    main()
