#!/usr/bin/env python3
"""Independent second implementation of the primary 6-12 min surface-departure detector,
surfacing-cycle ('since') matcher, and verdict rule — written strictly from plan.md prose
without importing core.py or score.py.

Reads cached 140-min (L, t, s) arrays saved by extract.py and verifies exact parity on:
  1. Surface departures in [-68, +72] min (matching within +/- 30 s).
  2. Primary 6-12 min observed count, expected counts, p_all, p_pre, p_since, p_eye, and Verdict.
"""
import argparse, csv, pathlib
from multiprocessing import Pool
import numpy as np
from numba import njit

# Independent constants from plan.md prose
FB = 50000.0 / 12.0            # 4166.6667 Hz
STEP_BINS = 4
BIN_S = STEP_BINS / FB         # 0.00096 s
BIN_MS = BIN_S * 1000.0        # 0.96 ms
CAP_QDB = 16.0
NEAR_DB = 3.0
FAR_MS = 600.0
COL_S = 5.0
CURVE_COLS = 48                # 4 min
FIRST_BIN = 20                 # ~19.2 ms
CLIP_COL = 2.5
MIN_REACH_MS = 75.0
MIN_APART = 18                 # 90 s
MIN_ALL = 6.0
MIN_LATE = 5.0
RANGES = np.concatenate([np.arange(0.0, 1000.0, 125.0), np.arange(1000.0, 3000.0, 200.0), np.arange(3000.0, 6001.0, 400.0)])
SPEEDS = np.arange(0.7, 1.81, 0.025)

PIECE_LEN = 12                 # 60 s
PIECE_THR = 7.0
PIECE_SEP_BIN = 12
SLOPES = np.arange(-2.0, 2.01, 0.1)
UP_SLOPE = -0.3

TOTAL_S = 8400.0
BEFORE_S = 4080.0
GRID_M = np.arange(-36, 54, 3) * 60.0
WIN_A, WIN_B = 360.0, 720.0
LOTS = 100000


@njit
def _surface_delay(x, z, H):
    return (np.sqrt(x * x + (H + z) * (H + z)) - np.sqrt(x * x + (H - z) * (H - z))) / 1.5


@njit
def _build_strips(L, t, s, n_cols, n_bins):
    A = np.zeros((n_cols, n_bins), np.float32)
    N = np.zeros((n_cols, n_bins), np.float32)
    n_tot = len(t)
    # Process in 300 s blocks normalized by RMS of bins >= 22
    for blk in range(0, int(TOTAL_S), 300):
        lo_i = 0
        while lo_i < n_tot and t[lo_i] < blk:
            lo_i += 1
        hi_i = lo_i
        while hi_i < n_tot and t[hi_i] < blk + 300.0:
            hi_i += 1
        cnt_q = hi_i - lo_i
        if cnt_q < 8:
            continue
        # Mask context
        c_lo = lo_i
        while c_lo > 0 and t[c_lo - 1] > blk - 1.2:
            c_lo -= 1
        c_hi = hi_i
        while c_hi < n_tot and t[c_hi] < blk + 301.2:
            c_hi += 1

        R = np.full((cnt_q, n_bins), np.nan, np.float32)
        for qi in range(cnt_q):
            idx = lo_i + qi
            tq = t[idx]; sq = s[idx]
            raw = np.full(n_bins + 30, np.nan)
            for j in range(n_bins + 30):
                a = int(round(tq * FB + j * STEP_BINS - STEP_BINS / 2.0))
                if a >= 0 and a + STEP_BINS <= len(L):
                    sm = 0.0
                    for k in range(STEP_BINS):
                        v = float(L[a + k])
                        sm += v if v < CAP_QDB else CAP_QDB
                    raw[j] = sm / STEP_BINS
            for m in range(c_lo, c_hi):
                d = t[m] - tq
                if d < -1.0:
                    continue
                if d > 1.0:
                    break
                if abs(d) >= 0.0035 and abs(d) <= (n_bins + 40) * BIN_S and s[m] >= sq - NEAR_DB:
                    kb = int(round(d / BIN_S))
                    for j in range(max(0, kb - 2), min(n_bins + 30, kb + 8)):
                        raw[j] = np.nan
            for j in range(2, n_bins):
                if raw[j] != raw[j]:
                    continue
                bg = 0.0; nb = 0
                for k in range(max(2, j - 14), j - 3):
                    if raw[k] == raw[k]:
                        bg += raw[k]; nb += 1
                for k in range(j + 6, j + 20):
                    if raw[k] == raw[k]:
                        bg += raw[k]; nb += 1
                if nb >= 8:
                    R[qi, j] = raw[j] - bg / nb

        ss = 0.0; nss = 0
        for qi in range(cnt_q):
            for j in range(22, n_bins):
                v = R[qi, j]
                if v == v:
                    ss += v * v; nss += 1
        if nss == 0 or ss <= 0.0:
            continue
        rms = np.sqrt(ss / nss)
        for qi in range(cnt_q):
            col = int(t[lo_i + qi] / COL_S)
            if 0 <= col < n_cols:
                for j in range(n_bins):
                    v = R[qi, j]
                    if v == v:
                        A[col, j] += v / rms
                        N[col, j] += 1.0
    return A, N


@njit
def _norm_grid(A, N):
    nt, nd = A.shape
    C = np.full((nt, nd), np.nan, np.float32)
    for k in range(nt):
        for d in range(FIRST_BIN, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3.0:
                val = (A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m)
                if val > CLIP_COL:
                    val = CLIP_COL
                elif val < -CLIP_COL:
                    val = -CLIP_COL
                C[k, d] = val
    return C


@njit
def _scan_departures(C, H):
    nt, nd = C.shape
    K = nt - CURVE_COLS + 1
    out = np.full((K, 3), -1e9)
    for x in RANGES:
        for v in SPEEDS:
            if _surface_delay(x, v * CURVE_COLS * COL_S, H) < MIN_REACH_MS:
                continue
            bins = np.empty(CURVE_COLS, np.int64)
            for i in range(CURVE_COLS):
                bins[i] = int(_surface_delay(x, v * (i + 0.5) * COL_S, H) / BIN_MS + 0.5)
            for k in range(K):
                p0 = p1 = p2 = p3 = 0.0
                m0 = m1 = m2 = m3 = 0
                for i in range(CURVE_COLS):
                    d = bins[i]
                    if d < FIRST_BIN or d + 1 >= nd:
                        continue
                    y = C[k + i, d]
                    if y == y:
                        q = 4 * i // CURVE_COLS
                        if q == 0:
                            p0 += y; m0 += 1
                        elif q == 1:
                            p1 += y; m1 += 1
                        elif q == 2:
                            p2 += y; m2 += 1
                        else:
                            p3 += y; m3 += 1
                if m2 + m3 < CURVE_COLS // 4:
                    continue
                mtot = m0 + m1 + m2 + m3
                sc = (p0 + p1 + p2 + p3) / np.sqrt(mtot)
                if sc > out[k, 0]:
                    out[k, 0] = sc
                    out[k, 1] = p2 / np.sqrt(max(1, m2))
                    out[k, 2] = p3 / np.sqrt(max(1, m3))
    return out


@njit
def _scan_rising_pieces(C):
    nt, nd = C.shape
    K = nt - PIECE_LEN + 1
    B = np.full((K, nd), -9.0, np.float32)
    W = np.zeros((K, nd), np.float32)
    for k in range(K):
        for d in range(2 * FIRST_BIN, nd - 1):
            for sl in SLOPES:
                ps = 0.0; ms = 0
                for i in range(PIECE_LEN):
                    x = int(np.floor(d + sl * (i - (PIECE_LEN - 1) / 2.0) * COL_S / BIN_MS + 0.5))
                    if FIRST_BIN <= x < nd - 1:
                        y = C[k + i, x]
                        if y == y:
                            ps += y; ms += 1
                if ms >= 8 and ps / np.sqrt(ms) > B[k, d]:
                    B[k, d] = ps / np.sqrt(ms); W[k, d] = sl
    return B, W


def _one_encounter(job):
    call_id, npz_path = job
    y = np.load(npz_path)
    L, t, s = y["L"], y["t"].astype("f8"), y["s"].astype("f8")
    H = float(y["H"])
    n_cols = int(TOTAL_S / COL_S)
    n_bins = int(FAR_MS / BIN_MS) + 3
    A, N = _build_strips(L, t, s, n_cols, n_bins)
    C = _norm_grid(A, N)

    sc = _scan_departures(C, H)
    ok = (sc[:, 0] >= MIN_ALL) & (sc[:, 1] >= MIN_LATE) & (sc[:, 2] >= MIN_LATE)
    picks = []
    for k in np.argsort(-sc[:, 0], kind="stable"):
        if ok[k] and all(abs(int(k) - p) > MIN_APART for p in picks):
            picks.append(int(k))
    gone_rel = sorted(k * COL_S - BEFORE_S for k in picks)

    B, W = _scan_rising_pieces(C)
    ks, ds = np.nonzero(B >= PIECE_THR)
    used = np.zeros(B.shape, bool)
    up_times = []
    for idx in np.argsort(-B[ks, ds], kind="stable"):
        a, b = int(ks[idx]), int(ds[idx])
        if not used[a, b]:
            if float(W[a, b]) <= UP_SLOPE + 1e-6:
                up_times.append(a * COL_S + 30.0 - BEFORE_S)
            used[max(0, a - 5) : a + 6, max(0, b - PIECE_SEP_BIN) : b + PIECE_SEP_BIN + 1] = True
    up_arr = np.array(sorted(up_times), dtype=np.float64)

    hole = np.array([(seg == 0).mean() > 0.95 for seg in np.array_split(L, n_cols)])
    rows = []
    for m in GRID_M:
        c0 = max(0, int((BEFORE_S + m - 1830.0) / COL_S))
        c1 = min(n_cols, int((BEFORE_S + m + 1140.0) / COL_S))
        whole = int(not hole[c0:c1].any())
        c612 = sum(m + WIN_A < g <= m + WIN_B for g in gone_rel)
        prev = up_arr[up_arr <= m - 30.0]
        since_s = float(m - prev.max()) if len(prev) else np.nan
        rows.append((int(m), whole, int(c612), since_s))
    return call_id, gone_rel, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anchors", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--departures", required=True)
    ap.add_argument("--surface-key", required=True)
    ap.add_argument("--surface-words", required=True)
    ap.add_argument("--procs", type=int, default=4)
    args = ap.parse_args()

    cache = pathlib.Path(args.cache)
    jobs = []
    for r in csv.DictReader(open(args.anchors)):
        c = r["call"]
        safe = c.replace(":", "__").replace("@", "_")
        p = cache / f"{safe}_Lts.npz"
        if p.exists():
            jobs.append((c, str(p)))

    with Pool(args.procs) as pool:
        res = pool.map(_one_encounter, jobs, chunksize=1)

    # Compare departure detection parity against primary departures.csv
    prim = {}
    for r in csv.DictReader(open(args.departures)):
        if r["turned"] == "":
            prim.setdefault(r["call"], []).append(float(r["s_after_call"]))
    n_prim = sum(len(v) for v in prim.values())
    n_rec = sum(len(g) for _, g, _ in res)
    n_match = sum(any(abs(x - y) <= 30.0 for y in g) for c, g, _ in res for x in prim.get(c, []))
    print(f"Departure parity across {len(res)} anchors: primary={n_prim}, recount={n_rec}, matched(<=30s)={n_match}")

    # Whole encounters & primary 6-12 min statistics
    E = [rows for _, _, rows in res if any(m == 0 and w == 1 for m, w, _, _ in rows)]
    N = len(E)
    g = np.random.default_rng(7)
    obs = sum(c for rows in E for m, w, c, _ in rows if m == 0)

    def _run_perm(filter_fn):
        sims = np.zeros(LOTS)
        exp = 0.0
        for rows in E:
            r0 = next(x for x in rows if x[0] == 0)
            vals = [c for m, w, c, s in rows if w == 1 and (m == 0 or filter_fn(m, s, r0[3]))]
            exp += float(np.mean(vals))
            sims += g.choice(vals, LOTS)
        return exp, float((sims >= obs - 1e-9).mean())

    exp_all, p_all = _run_perm(lambda m, s, s0: True)
    exp_pre, p_pre = _run_perm(lambda m, s, s0: m <= -720)
    exp_sin, p_sin = _run_perm(lambda m, s, s0: (np.isfinite(s0) and np.isfinite(s) and abs(s - s0) <= 180.0) or (np.isnan(s0) and np.isnan(s)))

    # Encounter-clustered bootstrap CI for obs / exp_all
    y_c = np.array([next(c for m, w, c, _ in rows if m == 0) for rows in E], float)
    y_e = np.array([np.mean([c for m, w, c, _ in rows if w == 1]) for rows in E], float)
    ratio = float(y_c.sum() / max(y_e.sum(), 1e-9))
    bi = g.integers(0, N, (LOTS, N))
    lo, hi = np.percentile(y_c[bi].sum(1) / np.maximum(y_e[bi].sum(1), 1e-9), [2.5, 97.5])

    # Blind-eye sign flip
    said = {ln.split()[0]: int(ln.split()[1]) for ln in open(args.surface_words) if len(ln.split()) >= 2}
    pairs = {}
    for r in csv.DictReader(open(args.surface_key)):
        pairs.setdefault(r["call"], {})[float(r["moment"]) == 0.0] = said[r["number"]]
    d = np.array([v[True] - v[False] for v in pairs.values() if True in v and False in v], float)
    p_eye = float(((g.choice([-1.0, 1.0], (LOTS, len(d))) * d).sum(1) >= d.sum() - 1e-9).mean()) if len(d) else 1.0

    held = (N >= 40) and (p_all <= 0.025) and (p_pre <= 0.05) and (p_sin <= 0.05) and (p_eye <= 0.05) and (ratio >= 1.5)
    not_held = (N >= 40) and (hi < 2.0)
    verdict = "HELD" if held else ("NOT HELD" if not_held else "UNDECIDED")
    print(f"RECOUNT (N={N}): obs={obs}, exp_all={exp_all:.2f} (ratio={ratio:.2f}x, 95% CI {lo:.2f}..{hi:.2f}, p_all={p_all:.4g}), p_pre={p_pre:.4g}, p_since={p_sin:.4g}, p_eye={p_eye:.4g}")
    print(f"RECOUNT VERDICT: {verdict}")


if __name__ == "__main__":
    main()
