"""Reproducible Dev and Test-night within-track beam calibration for S09 poly-gaze (#3143).

Extract mode (requires cached NPZ feature files + bottom_hydrophones.yaml):
  python3 -I experiments/s09-poly-gaze/calibrate.py --mode extract \
    --dev-cache "$CACHE_DEV" --test-cache "$CACHE_TEST" \
    --meta "$CACHE_DEV/bottom_hydrophones.yaml" \
    --out-csv experiments/s09-poly-gaze/results/cal_windows.csv.gz

Score mode (strictly offline, < 2 s, zero downloads):
  python3 -I experiments/s09-poly-gaze/calibrate.py --mode score \
    --cal-csv experiments/s09-poly-gaze/results/cal_windows.csv.gz \
    --events experiments/s09-poly-gaze/results/events.csv \
    --summary experiments/s09-poly-gaze/results/summary.json \
    --out-json experiments/s09-poly-gaze/results/calibration.json
"""
import argparse
import csv
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.optimize import least_squares

NAMES = ["A1", "A2", "A3", "C", "B1", "B2", "B3"]
MOVED_UTC = datetime(2023, 12, 11, 10, 0, tzinfo=timezone.utc).timestamp()
SOUND = 1469.0
BIN = 0.0010
TURN = 4e-3
CLOCK = 0.040
WIN = 30.0
NEED = 10
Z_FIXED = -200.0
RMS_MAX_MS = 15.0
DIST_MAX_M = 14000.0
SIG_XY_MAX = 400.0
SPD_MIN, SPD_MAX = 0.3, 3.8
BOOT_REPS = 2000
BOOT_SEED = 20261226
PWR_REPS = 1000
PWR_SEED = 20261225

CSV_COLS = [
    "split", "file", "pre_move", "tr_id", "s", "spd", "dr_km",
    "thA", "thB", "dth",
    "d_slhf", "d_hflf", "d_slmf",
    "sl_hf_A", "sl_hf_B", "sl_lf_A", "hflf_A",
]


def _stamp(s):
    return datetime.fromisoformat(str(s)).replace(tzinfo=timezone.utc).timestamp()


def _when(name):
    return datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S").replace(tzinfo=timezone.utc).timestamp()


def _line(t, u, far, mid, need):
    lo, hi = np.searchsorted(u, t - far), np.searchsorted(u, t + far)
    i = np.repeat(np.arange(len(t)), hi - lo)
    if len(i) < need:
        return None
    j = np.concatenate([np.arange(a, b) for a, b in zip(lo, hi)])
    x, d, best = t[i] - mid, u[j] - t[i], (0, 0, 0)
    for b in np.arange(-TURN, TURN + 1e-9, BIN / WIN):
        h = np.bincount(((d - b * x + far + TURN * WIN) / BIN).astype(int))
        if len(h) < 2:
            continue
        h = h[1:] + h[:-1]
        k = int(h.argmax())
        if h[k] > best[0]:
            best = h[k], b, (k + 1) * BIN - far - TURN * WIN
    if best[0] < need:
        return None
    p = np.array(best[1:])
    for width in (2 * BIN, BIN, BIN):
        m = np.abs(d - np.polyval(p, x)) < width
        if m.sum() < need:
            return None
        deg = 2 if m.sum() > 12 and np.ptp(x[m]) > WIN / 2 else 1
        p = np.polyfit(x[m], d[m], deg)
    r = np.abs(d - np.polyval(p, x))
    out, off = np.full(len(t), -1), np.full(len(t), np.inf)
    for a, b, q in zip(i[r < BIN], j[r < BIN], r[r < BIN]):
        if q < off[a]:
            out[a], off[a] = b, q
    s = t[out >= 0] - mid
    return (out, float(np.polyval(p, np.clip(0.0, s.min(), s.max())))) if len(s) else None


def _solve_tdoa_xy(pos, tau_dict, z_fixed=Z_FIXED):
    chs = sorted(tau_dict.keys())
    if len(chs) < 5:
        return None
    P = pos[chs]
    tau = np.array([tau_dict[c] for c in chs], float)
    tau -= tau.mean()
    mid = pos[[0, 1, 2, 4, 5, 6]].mean(0)[:2]

    def resid(xy):
        s = np.array([xy[0], xy[1], z_fixed], float)
        d = np.linalg.norm(P - s[None, :], axis=1) / SOUND
        return (d - d.mean()) - tau

    rs = [800.0, 1800.0, 3200.0, 5500.0, 9000.0]
    ths = np.radians(np.arange(0, 360, 20))
    grid = np.array([[mid[0] + r * np.sin(t), mid[1] + r * np.cos(t)] for r in rs for t in ths])
    grid = np.vstack([grid, [mid]])
    S = np.column_stack([grid, np.full(len(grid), z_fixed)])
    D = np.linalg.norm(S[:, None, :] - P[None, :, :], axis=2) / SOUND
    D -= D.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean((D - tau[None, :]) ** 2, axis=1))

    best = None
    for idx in np.argsort(rms)[:3]:
        res = least_squares(
            resid, grid[idx], method="trf", loss="soft_l1", f_scale=0.005,
            bounds=([mid[0] - 15000.0, mid[1] - 15000.0], [mid[0] + 15000.0, mid[1] + 15000.0]),
        )
        r_ms = float(np.sqrt(np.mean(resid(res.x) ** 2)) * 1000.0)
        if best is None or r_ms < best[1]:
            best = (res.x, r_ms)

    xy, rms_ms = best
    eps = 1.0
    J = np.column_stack([
        (resid(xy + [eps, 0]) - resid(xy - [eps, 0])) / (2 * eps),
        (resid(xy + [0, eps]) - resid(xy - [0, eps])) / (2 * eps),
    ])
    try:
        sig_xy = float(np.sqrt(max(0.0, np.trace(np.linalg.inv(J.T @ J)))) * 1e-3)
    except np.linalg.LinAlgError:
        sig_xy = 1e6
    if rms_ms > RMS_MAX_MS or float(np.linalg.norm(xy - mid)) > DIST_MAX_M or sig_xy > SIG_XY_MAX:
        return None
    return xy, rms_ms, sig_xy


def _extract_one_file(args):
    fp_str, split_name, Y, pos, cA, cB, far_base, force_no_b3 = args
    fp = Path(fp_str)
    name = fp.stem + ".flac"
    start = _when(name)
    pre_move = force_no_b3 or (start < MOVED_UTC)
    far = far_base.copy()
    if start < MOVED_UTC:
        far[6] += 0.060
        far[:, 6] += 0.060

    fix = []
    for h in NAMES:
        m = Y[h]["time_mapping"]
        u, s = (np.array([_stamp(x) for x in m[k]]) for k in ("measurement_utc_times", "measurement_sampling_times"))
        zero = _stamp(m["reference_time"])
        fix.append(np.interp(start + 300.0, u, u - zero - np.polyval(m["polynomial_coefficients"], s - zero)))

    z = np.load(fp)
    T = [z[f"t{c}"] + fix[c] for c in range(7)]
    F = [z[f"f{c}"] for c in range(7)]
    seconds = float(z["seconds"])

    cross_dets = []
    for s in np.arange(0.0, seconds - WIN + 1.0, WIN):
        mid = s + WIN / 2.0
        win_cross = []
        for tri in [(0, 1, 2), (4, 5, 6)]:
            a, b, c = tri
            other = (4, 5, 6) if a == 0 else (0, 1, 2)
            idx = np.flatnonzero((T[a] >= s) & (T[a] < s + WIN))
            for _ in range(8):
                if len(idx) < NEED:
                    break
                p = _line(T[a][idx], T[b], far[a, b], mid, NEED)
                if p is None:
                    break
                on = p[0] >= 0
                q = _line(T[a][idx[on]], T[c], far[a, c], mid, NEED)
                if q is None:
                    idx = idx[~on]
                    continue
                own = idx[on][q[0] >= 0]
                idx = np.setdiff1d(idx, own)
                t_own = T[a][own]
                gap = np.diff(t_own)
                if len(gap) < 5 or np.mean(gap < 0.3) >= 0.10 or not (0.35 < np.median(gap) < 2.5):
                    continue
                g = {a: own, b: p[0][on][q[0] >= 0], c: q[0][q[0] >= 0]}
                tau = {a: 0.0, b: p[1], c: q[1]}
                n_other = 0
                for k in (*other, 3):
                    r = _line(t_own, T[k], far[a, k], mid, max(8, len(own) // 4))
                    if r is not None:
                        g[k], tau[k] = r[0], r[1]
                        if k in other:
                            n_other += 1
                if n_other < 2:
                    continue
                tau_solve = {k: v for k, v in tau.items() if not (pre_move and k == 6)}
                nA = sum(k in (0, 1, 2) for k in tau_solve)
                nB = sum(k in (4, 5, 6) for k in tau_solve)
                if nA < 2 or nB < 1 or len(tau_solve) < 5:
                    continue
                sol = _solve_tdoa_xy(pos, tau_solve, z_fixed=Z_FIXED)
                if sol is None:
                    continue
                P_xy, _, _ = sol
                if any(np.linalg.norm(P_xy - d["P"]) < 150.0 and abs(np.median(gap) - d["gap"]) < 0.15 for d in win_cross):
                    continue
                rA = float(np.hypot(np.linalg.norm(P_xy - cA[:2]), 200.0 - abs(cA[2])))
                rB = float(np.hypot(np.linalg.norm(P_xy - cB[:2]), 200.0 - abs(cB[2])))
                tA, tB = 20.0 * np.log10(rA), 20.0 * np.log10(rB)
                rows = []
                for m_i in range(len(own)):
                    cAs = [k for k in (0, 1, 2) if k in g and g[k][m_i] >= 0]
                    cBs = [k for k in (4, 5, 6) if k in g and g[k][m_i] >= 0]
                    if not cAs or not cBs:
                        continue
                    lfA = float(np.median([F[k][g[k][m_i], 2] for k in cAs]))
                    mfA = float(np.median([F[k][g[k][m_i], 4] for k in cAs]))
                    hfA = float(np.median([F[k][g[k][m_i], 6] for k in cAs]))
                    lfB = float(np.median([F[k][g[k][m_i], 2] for k in cBs]))
                    mfB = float(np.median([F[k][g[k][m_i], 4] for k in cBs]))
                    hfB = float(np.median([F[k][g[k][m_i], 6] for k in cBs]))
                    rows.append((
                        lfA + tA, hfA + tA, lfB + tB, hfB + tB,
                        (hfA + tA) - (hfB + tB), (mfA + tA) - (mfB + tB),
                        (hfA - lfA) - (hfB - lfB), hfA - lfA,
                    ))
                if len(rows) < 6:
                    continue
                med = np.median(np.asarray(rows, float), axis=0)
                win_cross.append({
                    "s": float(s), "P": P_xy, "gap": float(np.median(gap)),
                    "dr_km": (rA - rB) / 1000.0,
                    "sl_lf_A": med[0], "sl_hf_A": med[1], "sl_hf_B": med[3],
                    "d_slhf": med[4], "d_slmf": med[5], "d_hflf": med[6], "hflf_A": med[7],
                })
        cross_dets.extend(win_cross)

    cross_dets.sort(key=lambda d: d["s"])
    open_tr = []
    for d in cross_dets:
        best_i, best_dist = None, 350.0
        for ti, tr in enumerate(open_tr):
            last = tr[-1]
            dt = d["s"] - last["s"]
            if 0 < dt <= 90.0:
                dist = float(np.linalg.norm(d["P"] - last["P"]))
                if abs(np.log(d["gap"] / last["gap"])) < 0.40 and dist < min(best_dist, 4.0 * dt + 150.0):
                    best_i, best_dist = ti, dist
        if best_i is not None:
            open_tr[best_i].append(d)
        else:
            open_tr.append([d])

    out_rows = []
    local_tr = 0
    for tr in open_tr:
        if len(tr) < 2:
            continue
        local_tr += 1
        moving = []
        n = len(tr)
        for i in range(n):
            if i == 0:
                v = (tr[1]["P"] - tr[0]["P"]) / (tr[1]["s"] - tr[0]["s"])
            elif i == n - 1:
                v = (tr[-1]["P"] - tr[-2]["P"]) / (tr[-1]["s"] - tr[-2]["s"])
            else:
                v = (tr[i + 1]["P"] - tr[i - 1]["P"]) / (tr[i + 1]["s"] - tr[i - 1]["s"])
            spd = float(np.linalg.norm(v))
            if not (SPD_MIN <= spd <= SPD_MAX):
                continue
            d = tr[i]
            u_v = v / spd
            uA = (cA[:2] - d["P"]) / np.linalg.norm(cA[:2] - d["P"])
            uB = (cB[:2] - d["P"]) / np.linalg.norm(cB[:2] - d["P"])
            thA = float(np.degrees(np.arccos(np.clip(np.dot(u_v, uA), -1.0, 1.0))))
            thB = float(np.degrees(np.arccos(np.clip(np.dot(u_v, uB), -1.0, 1.0))))
            moving.append({
                "split": split_name,
                "file": name,
                "pre_move": int(start < MOVED_UTC),
                "tr_id": f"{name}:{local_tr}",
                "s": round(d["s"], 1),
                "spd": round(spd, 4),
                "dr_km": round(d["dr_km"], 5),
                "thA": round(thA, 3),
                "thB": round(thB, 3),
                "dth": round(thB - thA, 3),
                "d_slhf": round(d["d_slhf"], 4),
                "d_hflf": round(d["d_hflf"], 4),
                "d_slmf": round(d["d_slmf"], 4),
                "sl_hf_A": round(d["sl_hf_A"], 4),
                "sl_hf_B": round(d["sl_hf_B"], 4),
                "sl_lf_A": round(d["sl_lf_A"], 4),
                "hflf_A": round(d["hflf_A"], 4),
            })
        if len(moving) >= 2:
            out_rows.extend(moving)
    return out_rows


def cmd_extract(args):
    import yaml

    Y = yaml.safe_load(Path(args.meta).read_text())["hydrophones"]
    pos = np.array([[Y[h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in NAMES], float)
    cA, cB = pos[:3].mean(0), pos[4:].mean(0)
    far_base = np.linalg.norm(pos[:, None] - pos[None], axis=2) / 1465.0 + CLOCK

    dev_files = sorted(Path(args.dev_cache).glob("2023-*.npz"))
    test_files = sorted(Path(args.test_cache).glob("2023-*.npz")) + sorted(Path(args.test_cache).glob("2024-*.npz"))
    print(f"Extracting calibration windows: {len(dev_files)} dev (with/no B3), {len(test_files)} test (workers={args.workers})...", flush=True)

    tasks = []
    for fp in dev_files:
        tasks.append((str(fp), "dev_with_b3", Y, pos, cA, cB, far_base, False))
    for fp in dev_files:
        tasks.append((str(fp), "dev_no_b3", Y, pos, cA, cB, far_base, True))
    for fp in test_files:
        tasks.append((str(fp), "test", Y, pos, cA, cB, far_base, False))

    all_rows = []
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for rows in ex.map(_extract_one_file, tasks):
                all_rows.extend(rows)
    else:
        for t in tasks:
            all_rows.extend(_extract_one_file(t))

    all_rows.sort(key=lambda r: (r["split"], r["file"], r["tr_id"], r["s"]))
    out_csv = Path(args.out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out_csv, "wt", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLS)
        w.writeheader()
        w.writerows(all_rows)
    counts = {}
    for r in all_rows:
        counts[r["split"]] = counts.get(r["split"], 0) + 1
    print(f"Wrote {len(all_rows)} rows to {out_csv} | counts={counts}", flush=True)


def _analyze_subset(rows, rng):
    by_tr = {}
    for r in rows:
        by_tr.setdefault(r["tr_id"], []).append(r)
    kept = [r for tr in by_tr.values() if len(tr) >= 2 for r in tr]
    tr_ids = np.array([r["tr_id"] for r in kept])
    u_trs = np.unique(tr_ids)

    dr = np.array([float(r["dr_km"]) for r in kept])
    thA = np.array([float(r["thA"]) for r in kept])
    thB = np.array([float(r["thB"]) for r in kept])
    dth = np.array([float(r["dth"]) for r in kept])
    s_t = np.array([float(r["s"]) for r in kept])

    def demean(arr):
        out = np.empty_like(arr, float)
        for t in u_trs:
            m = tr_ids == t
            out[m] = arr[m] - arr[m].mean()
        return out

    w_dth, w_dr, w_thA, w_thB = demean(dth), demean(dr), demean(thA), demean(thB)
    out = {
        "n_win": int(len(kept)),
        "n_tracks": int(len(u_trs)),
        "corr_within_dth_dr": round(float(np.corrcoef(w_dth, w_dr)[0, 1]), 4),
        "sd_w_dth_deg": round(float(w_dth.std()), 2),
        "sd_w_thA_deg": round(float(w_thA.std()), 2),
        "metrics": {},
    }

    specs = [
        ("d_slhf", dth, w_dth, True),
        ("d_hflf", dth, w_dth, True),
        ("d_slmf", dth, w_dth, True),
        ("sl_hf_A", thA, w_thA, False),
        ("sl_hf_B", thB, w_thB, False),
        ("sl_lf_A", thA, w_thA, False),
        ("hflf_A", thA, w_thA, False),
    ]
    for mk, x_arr, wx_arr, do_dr in specs:
        y = np.array([float(r[mk]) for r in kept])
        wy = demean(y)
        lr_raw = stats.linregress(wx_arr, wy)
        entry = {
            "w_raw_slope": round(float(lr_raw.slope), 5),
            "w_raw_se": round(float(lr_raw.stderr), 5),
            "w_raw_r": round(float(lr_raw.rvalue), 4),
            "w_raw_p": float(f"{lr_raw.pvalue:.3e}"),
        }
        if do_dr:
            dr_sl_pooled = float(stats.linregress(dr, y).slope)
            wy_padj = demean(y - dr_sl_pooled * dr)
            lr_padj = stats.linregress(wx_arr, wy_padj)
            X = np.column_stack([wx_arr, w_dr])
            beta, *_ = np.linalg.lstsq(X, wy, rcond=None)
            by_t = [(wx_arr[tr_ids == t], w_dr[tr_ids == t], wy[tr_ids == t]) for t in u_trs]
            b_boot = np.empty(BOOT_REPS, float)
            for bi in range(BOOT_REPS):
                picks = rng.integers(0, len(by_t), size=len(by_t))
                bx = np.concatenate([by_t[k][0] for k in picks])
                bdr = np.concatenate([by_t[k][1] for k in picks])
                by = np.concatenate([by_t[k][2] for k in picks])
                b_boot[bi] = np.linalg.lstsq(np.column_stack([bx, bdr]), by, rcond=None)[0][0]
            ci_lo, ci_hi = np.percentile(b_boot, [2.5, 97.5])
            fdx, fdr, fdy = [], [], []
            for t in u_trs:
                m = tr_ids == t
                oi = np.argsort(s_t[m])
                st_m, x_m, dr_m, y_m = s_t[m][oi], x_arr[m][oi], dr[m][oi], y[m][oi]
                for j in range(len(oi) - 1):
                    if st_m[j + 1] - st_m[j] <= 60.0:
                        fdx.append(x_m[j + 1] - x_m[j])
                        fdr.append(dr_m[j + 1] - dr_m[j])
                        fdy.append(y_m[j + 1] - y_m[j])
            fd_slope = float(np.linalg.lstsq(np.column_stack([fdx, fdr]), np.array(fdy), rcond=None)[0][0]) if len(fdx) >= 10 else None
            entry.update({
                "w_padj_slope": round(float(lr_padj.slope), 5),
                "w_padj_se": round(float(lr_padj.stderr), 5),
                "w_padj_r": round(float(lr_padj.rvalue), 4),
                "w_padj_p": float(f"{lr_padj.pvalue:.3e}"),
                "joint_slope": round(float(beta[0]), 5),
                "joint_boot_se": round(float(b_boot.std(ddof=1)), 5),
                "joint_boot_ci95": [round(float(ci_lo), 5), round(float(ci_hi), 5)],
                "dr_db_per_km": round(float(beta[1]), 3),
                "fd_slope": round(fd_slope, 5) if fd_slope is not None else None,
                "fd_n": int(len(fdx)),
            })
        else:
            by_t = [(wx_arr[tr_ids == t], wy[tr_ids == t]) for t in u_trs]
            b_boot = np.empty(BOOT_REPS, float)
            for bi in range(BOOT_REPS):
                picks = rng.integers(0, len(by_t), size=len(by_t))
                bx = np.concatenate([by_t[k][0] for k in picks])
                by = np.concatenate([by_t[k][1] for k in picks])
                b_boot[bi] = float(np.dot(bx, by) / max(np.dot(bx, bx), 1e-12))
            ci_lo, ci_hi = np.percentile(b_boot, [2.5, 97.5])
            entry["boot_ci95"] = [round(float(ci_lo), 5), round(float(ci_hi), 5)]
        out["metrics"][mk] = entry
    return out


def _planted_power(g, sd_slhf, slope_db_per_deg, seed=PWR_SEED, reps=PWR_REPS):
    rng = np.random.default_rng(seed)
    gp = g > 0
    gm = g < 0
    n_p, n_m = int(gp.sum()), int(gm.sum())
    out = {}
    for label, p_event in [("50%_per_event", 0.5), ("100%_of_events", 1.0)]:
        row = {}
        for a_deg in (0, 10, 15, 20, 30):
            hits = 0
            for _ in range(reps):
                resp = rng.random(len(g)) < p_event
                ys = rng.normal(0.0, sd_slhf, len(g)) + resp * a_deg * slope_db_per_deg * g
                diff = ys[gp].mean() - ys[gm].mean()
                se = np.hypot(ys[gp].std(ddof=1) / np.sqrt(n_p), ys[gm].std(ddof=1) / np.sqrt(n_m))
                hits += (diff / se > 1.96) if a_deg > 0 else (abs(diff / se) > 1.96)
            row[str(a_deg)] = round(100.0 * hits / reps, 1)
        out[label] = row
    return out


def cmd_score(args):
    with gzip.open(args.cal_csv, "rt", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(args.events, newline="") as f:
        ev_rows = list(csv.DictReader(f))
    summary = json.loads(Path(args.summary).read_text())

    g = np.array([float(r["g_head"]) for r in ev_rows], float)
    sd_slhf = float(summary["sd_slhf"])
    ci_hi = float(summary["ci95_slhf"][1])
    gp, gm = g > 0, g < 0
    g_span = float(g[gp].mean() - g[gm].mean())

    splits = {
        "dev_with_b3": [r for r in rows if r["split"] == "dev_with_b3"],
        "dev_no_b3": [r for r in rows if r["split"] == "dev_no_b3"],
        "test_all": [r for r in rows if r["split"] == "test"],
        "test_pre_dec11_no_b3": [r for r in rows if r["split"] == "test" and int(r["pre_move"]) == 1],
        "test_post_dec11_with_b3": [r for r in rows if r["split"] == "test" and int(r["pre_move"]) == 0],
    }

    rng = np.random.default_rng(BOOT_SEED)
    cal = {}
    for k, sub_rows in splits.items():
        cal[k] = _analyze_subset(sub_rows, rng)

    s_dev_b3 = cal["dev_with_b3"]["metrics"]["d_slhf"]["w_padj_slope"]
    s_dev_nob3 = cal["dev_no_b3"]["metrics"]["d_slhf"]["w_padj_slope"]
    s_test_post = cal["test_post_dec11_with_b3"]["metrics"]["d_slhf"]["w_raw_slope"]
    s_test_pre = cal["test_pre_dec11_no_b3"]["metrics"]["d_slhf"]["w_raw_slope"]
    s_test_pre_joint_lo = cal["test_pre_dec11_no_b3"]["metrics"]["d_slhf"]["joint_boot_ci95"][0]

    # Signal-weight check matching @GusevV1987's counterexample
    n_pos, n_neg = int(gp.sum()), int(gm.sum())
    w_ev = np.where(gp, np.abs(g) / n_pos, np.abs(g) / n_neg)
    by_night_tr = {}
    for r, w in zip(ev_rows, w_ev):
        by_night_tr.setdefault(r["night"], {}).setdefault(r["listener_id"], [0, 0.0])
        by_night_tr[r["night"]][r["listener_id"]][0] += 1
        by_night_tr[r["night"]][r["listener_id"]][1] += float(w)
    least_tr, least_ev, least_wt = 0, 0, 0.0
    for nt, trd in by_night_tr.items():
        ordered = sorted(trd.values(), key=lambda x: (x[0], -x[1]))
        half_k = (len(ordered) + 1) // 2
        least_tr += half_k
        least_ev += sum(x[0] for x in ordered[:half_k])
        least_wt += sum(x[1] for x in ordered[:half_k])

    bounds = {}
    for name, sl in [
        ("dev_with_b3", s_dev_b3),
        ("dev_no_b3", s_dev_nob3),
        ("test_post_dec11_with_b3", s_test_post),
        ("test_pre_dec11_no_b3", s_test_pre),
        ("test_pre_dec11_no_b3_ci_lo", s_test_pre_joint_lo),
    ]:
        deg_100 = ci_hi / (sl * g_span)
        bounds[name] = {
            "slope_db_per_deg": round(float(sl), 5),
            "deg_full_signal_weight": round(float(deg_100), 2),
            "deg_half_signal_weight": round(float(2.0 * deg_100), 2),
        }

    power_by_slope = {
        "dev_with_b3": _planted_power(g, sd_slhf, s_dev_b3),
        "test_pre_dec11_no_b3": _planted_power(g, sd_slhf, s_test_pre),
        "test_pre_dec11_no_b3_ci_lo": _planted_power(g, sd_slhf, s_test_pre_joint_lo),
    }

    result = {
        "events_n": int(len(g)),
        "events_ci95_upper_db": round(ci_hi, 4),
        "events_sd_slhf_db": round(sd_slhf, 4),
        "events_g_span": round(g_span, 5),
        "events_n_pos": n_pos,
        "events_n_neg": n_neg,
        "events_least_active_half": {
            "tracks": int(least_tr),
            "total_tracks": int(sum(len(d) for d in by_night_tr.values())),
            "events": int(least_ev),
            "signal_weight_frac": round(float(least_wt / g_span), 4),
            "expected_db_10deg_at_dev_b3": round(float(least_wt * 10.0 * s_dev_b3), 4),
            "expected_db_10deg_at_test_pre": round(float(least_wt * 10.0 * s_test_pre), 4),
        },
        "calibrations": cal,
        "degree_bounds": bounds,
        "power_by_slope": power_by_slope,
    }

    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2) + "\n")

    print("=== S09 CALIBRATION SUMMARY ===")
    print(f"events={len(g)}, g_span={g_span:.5f}, ci95_upper={ci_hi:+.4f} dB, sd_slhf={sd_slhf:.4f} dB")
    for k, v in cal.items():
        ds = v["metrics"]["d_slhf"]
        dh = v["metrics"]["d_hflf"]
        sa = v["metrics"]["sl_hf_A"]
        sb = v["metrics"]["sl_hf_B"]
        sl = v["metrics"]["sl_lf_A"]
        print(
            f"  {k:24s} n={v['n_win']:4d} ({v['n_tracks']:3d} tr, sd_wdth={v['sd_w_dth_deg']:4.1f}°) | "
            f"D_SLHF={ds['w_raw_slope']:+.4f} (p={ds['w_raw_p']:.2e}, joint={ds['joint_slope']:+.4f} {ds['joint_boot_ci95']}, dr={ds['dr_db_per_km']:+.2f}) | "
            f"D_HFLF={dh['w_raw_slope']:+.4f} (p={dh['w_raw_p']:.2e}) | "
            f"HF_A={sa['w_raw_slope']:+.4f} HF_B={sb['w_raw_slope']:+.4f} LF_A={sl['w_raw_slope']:+.4f}"
        )
    print("\n=== DEGREE BOUNDS (from +0.8564 dB upper 95% CI) ===")
    for k, b in bounds.items():
        print(f"  {k:28s} slope={b['slope_db_per_deg']:+.4f} dB/deg | full weight <= {b['deg_full_signal_weight']:5.2f}° | half weight <= {b['deg_half_signal_weight']:5.2f}°")
    print("\n=== PLANTED POWER (1,000 reps) ===")
    for k, pw in power_by_slope.items():
        print(f"  {k:28s} 50%/ev={pw['50%_per_event']} | 100%={pw['100%_of_events']}")
    print(f"\nLeast-active half of tracks per night: {result['events_least_active_half']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["extract", "score"], required=True)
    ap.add_argument("--dev-cache", default="")
    ap.add_argument("--test-cache", default="")
    ap.add_argument("--meta", default="")
    ap.add_argument("--out-csv", default="experiments/s09-poly-gaze/results/cal_windows.csv.gz")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--cal-csv", default="experiments/s09-poly-gaze/results/cal_windows.csv.gz")
    ap.add_argument("--events", default="experiments/s09-poly-gaze/results/events.csv")
    ap.add_argument("--summary", default="experiments/s09-poly-gaze/results/summary.json")
    ap.add_argument("--out-json", default="experiments/s09-poly-gaze/results/calibration.json")
    args = ap.parse_args()
    if args.mode == "extract":
        cmd_extract(args)
    else:
        cmd_score(args)


if __name__ == "__main__":
    main()
