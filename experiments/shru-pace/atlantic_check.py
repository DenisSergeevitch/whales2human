#!/usr/bin/env python3
"""Cross-ocean Atlantic ADEON check of the P1 pace-change listener test.

Reuses calibrated ADEON3/ADEON4 4-channel 16 kHz recordings (BLE, WIL, JAX)
from T-1152 / T-1254 for a *different* endpoint: 30-second-window click-pace
change d_log_ICI_A(t-1->t) predicting d_log_ICI_B(t->t+1) with a +3 s guard band,
>= 15 deg 3D bearing separation, and pairwise lag-lock echo veto.
Explicitly labeled reused/cross-ocean check (not an unseen holdout).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt

GCS_BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
WIN_S = 30.0
GUARD_S = 3.0
MIN_ICI = 6
MIN_SEP_DEG = 15.0
TRK_MAX_DT_S = 12.0
TRK_MAX_DEG = 6.5
ECHO_BIN_S = 60.0
ECHO_MIN_CLICKS = 8
ECHO_HALF_MS = 500.0
ECHO_STEP_MS = 4.0
ECHO_BIN_PEAK_MIN = 8
ECHO_BIN_ENRICH_MIN = 5.0
ECHO_POOL_PEAK_MIN = 15
ECHO_POOL_ENRICH_MIN = 4.0
RIDGE_LAMBDA = 1.0
N_SHIFT = 999
N_BOOT = 5000
SEED = 20261224


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while ch := f.read(4 * 1024 * 1024):
            h.update(ch)
    return h.hexdigest()


def download_gcs(gcs_path: str, dest: Path) -> None:
    tmp = dest.with_suffix(".part")
    subprocess.run(
        ["curl", "-fLsS", "--retry", "2", "--max-time", "300", GCS_BASE + gcs_path, "-o", str(tmp)],
        check=True,
    )
    tmp.rename(dest)


def echo_veto_tracks(trks: list[dict]) -> list[tuple[int, int]]:
    edges = np.arange(-ECHO_HALF_MS, ECHO_HALF_MS + ECHO_STEP_MS, ECHO_STEP_MS)
    n_bins = len(edges) - 1
    vetoed = []
    for i in range(len(trks)):
        ti = np.array(trks[i]["ts"], dtype=np.float64)
        for j in range(i + 1, len(trks)):
            tj = np.array(trks[j]["ts"], dtype=np.float64)
            lo = max(float(ti[0]), float(tj[0]))
            hi = min(float(ti[-1]), float(tj[-1]))
            if hi - lo < ECHO_BIN_S:
                continue
            pool = np.zeros(n_bins, dtype=np.int64)
            hit = False
            b0 = lo
            while b0 < hi:
                b1 = b0 + ECHO_BIN_S
                ai = ti[(ti >= b0) & (ti < b1)]
                aj = tj[(tj >= b0) & (tj < b1)]
                if len(ai) >= ECHO_MIN_CLICKS and len(aj) >= ECHO_MIN_CLICKS:
                    dts = []
                    for ta in ai:
                        a = int(np.searchsorted(aj, ta - ECHO_HALF_MS / 1000.0))
                        b = int(np.searchsorted(aj, ta + ECHO_HALF_MS / 1000.0))
                        if b > a:
                            dts.extend(((aj[a:b] - ta) * 1000.0).tolist())
                    if dts:
                        h, _ = np.histogram(dts, bins=edges)
                        pool += h
                        pk = int(h.max())
                        mn = max(float(len(dts)) / n_bins, 0.25)
                        if pk >= ECHO_BIN_PEAK_MIN and pk >= ECHO_BIN_ENRICH_MIN * mn:
                            hit = True
                            break
                b0 = b1
            if not hit and pool.sum() > 0:
                pk = int(pool.max())
                mn = max(float(pool.sum()) / n_bins, 0.5)
                if pk >= ECHO_POOL_PEAK_MIN and pk >= ECHO_POOL_ENRICH_MIN * mn:
                    hit = True
            if hit:
                vetoed.append((int(trks[i]["tid"]), int(trks[j]["tid"])))
    return vetoed


def extract_adeon_tracks(flac_path: Path, c_mps: float = 1494.0, arm_m: float = 0.49) -> tuple[list[dict], list[tuple[int, int]]]:
    info = sf.info(str(flac_path))
    sr = int(info.samplerate)
    if info.channels != 4:
        return [], []
    sos = butter(4, [2000.0, 6800.0], btype="bandpass", fs=sr, output="sos")
    win_e = np.ones(9, dtype=np.float32) / 9.0
    max_lag_s = arm_m / c_mps * 1.15
    max_lag_samp = int(math.ceil(max_lag_s * sr)) + 2
    expected_norm = arm_m / c_mps * sr

    x, _ = sf.read(str(flac_path), dtype="float32", always_2d=True)
    y = sosfiltfilt(sos, x, axis=0)
    start_idx = min(len(y), 5 * sr)
    y = y[start_idx:]
    env = np.empty_like(y)
    for ch in range(4):
        env[:, ch] = np.sqrt(np.convolve(y[:, ch] ** 2, win_e, mode="same") + 1e-20)
    med = np.median(env[::16], axis=0)
    mad = np.median(np.abs(env[::16] - med), axis=0) * 1.4826
    thr = med + 7.5 * mad

    pks, _ = find_peaks(env[:, 2], height=thr[2], distance=int(0.025 * sr))
    hw = int(0.0025 * sr)
    hits = []
    for p in pks:
        if p < hw + max_lag_samp or p + hw + max_lag_samp >= len(y):
            continue
        ok = True
        for ch in (0, 1, 3):
            if env[p - max_lag_samp : p + max_lag_samp + 1, ch].max() < thr[ch]:
                ok = False
                break
        if not ok:
            continue
        ref = env[p - hw : p + hw + 1, 2]
        ref_z = ref - ref.mean()
        rn = float(np.linalg.norm(ref_z))
        if rn < 1e-9:
            continue
        taus = {}
        min_ncc = 1.0
        for ch in (0, 1, 3):
            seg = env[p - hw - max_lag_samp : p + hw + max_lag_samp + 1, ch]
            cc = np.correlate(seg - seg.mean(), ref_z, mode="valid")
            idx = int(np.argmax(cc))
            lag = float(idx - max_lag_samp)
            if 0 < idx < len(cc) - 1:
                a, b, c = float(cc[idx - 1]), float(cc[idx]), float(cc[idx + 1])
                denom = a - 2 * b + c
                if abs(denom) > 1e-12:
                    lag += 0.5 * (a - c) / denom
            taus[ch] = lag
            sub = seg[idx : idx + len(ref_z)]
            sn = float(np.linalg.norm(sub - sub.mean()))
            ncc = float(np.dot(sub - sub.mean(), ref_z) / (sn * rn + 1e-15))
            if ncc < min_ncc:
                min_ncc = ncc
        if min_ncc < 0.60:
            continue
        vec = np.array([taus[0], taus[1], taus[3]], dtype=np.float64)
        nm = float(np.linalg.norm(vec))
        if not (0.70 * expected_norm <= nm <= 1.30 * expected_norm):
            continue
        u = vec / nm
        hits.append((5.0 + p / sr, u[0], u[1], u[2]))

    if not hits:
        return [], []

    tracks = []
    active = []
    cos_thr = math.cos(math.radians(TRK_MAX_DEG))
    for t, ux, uy, uz in hits:
        u = np.array([ux, uy, uz], dtype=np.float64)
        new_act = []
        best_tid, best_dot = None, cos_thr
        for tid in active:
            tr = tracks[tid]
            if t - tr[2] <= TRK_MAX_DT_S:
                new_act.append(tid)
                d = float(np.dot(u, tr[1]))
                if d >= best_dot:
                    best_dot = d
                    best_tid = tid
        active = new_act
        if best_tid is not None:
            tr = tracks[best_tid]
            nu = 0.85 * tr[1] + 0.15 * u
            tr[1] = nu / (np.linalg.norm(nu) + 1e-12)
            tr[2] = t
            tr[3].append(t)
        else:
            tracks.append([len(tracks), u, t, [t]])
            active.append(len(tracks) - 1)

    out = []
    for tid, u, _, ts in tracks:
        if len(ts) < 25 or ts[-1] - ts[0] < 90.0:
            continue
        arr = np.array(ts)
        icis = np.diff(arr)
        ok = icis[(icis >= 0.04) & (icis <= 4.0)]
        if len(ok) < 10:
            continue
        med_ici = float(np.median(ok))
        if 0.25 <= med_ici <= 1.80:
            out.append({"tid": tid, "u": u.tolist(), "ts": ts, "med_ici": med_ici})
    vetoed = echo_veto_tracks(out)
    return out, vetoed


def partial_r(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
    if len(x) < z.shape[1] + 3:
        return float("nan")
    rx = x - z @ np.linalg.lstsq(z, x, rcond=None)[0]
    ry = y - z @ np.linalg.lstsq(z, y, rcond=None)[0]
    den = float(np.linalg.norm(rx) * np.linalg.norm(ry))
    return float(np.dot(rx, ry) / den) if den > 1e-12 else float("nan")


def lodo_ridge(X0: np.ndarray, X1: np.ndarray, y: np.ndarray, groups: list[str]) -> dict[str, float | None]:
    uniq = sorted(set(groups))
    garr = np.array(groups)
    e0, e1 = [], []
    for g in uniq:
        te = garr == g
        tr = ~te
        if tr.sum() < X1.shape[1] + 2 or te.sum() == 0:
            continue
        def pred(X):
            mu = X[tr, 1:].mean(axis=0)
            sd = X[tr, 1:].std(axis=0)
            sd = np.where(sd < 1e-9, 1.0, sd)
            Xtr = np.column_stack([np.ones(tr.sum()), (X[tr, 1:] - mu) / sd])
            Xte = np.column_stack([np.ones(te.sum()), (X[te, 1:] - mu) / sd])
            reg = np.eye(Xtr.shape[1]) * RIDGE_LAMBDA
            reg[0, 0] = 0.0
            beta = np.linalg.solve(Xtr.T @ Xtr + reg, Xtr.T @ y[tr])
            return Xte @ beta
        e0.extend(((y[te] - pred(X0)) ** 2).tolist())
        e1.extend(((y[te] - pred(X1)) ** 2).tolist())
    if not e0:
        return {"mse0": None, "mse1": None, "delta_mse": None}
    m0, m1 = float(np.mean(e0)), float(np.mean(e1))
    return {"mse0": round(m0, 7), "mse1": round(m1, 7), "delta_mse": round(m0 - m1, 7)}


def score_windows(win_rows: list[dict], veto_map: dict[str, set[tuple[int, int]]]) -> dict:
    cos_sep = math.cos(math.radians(MIN_SEP_DEG))
    by_file = defaultdict(lambda: defaultdict(dict))
    u_map = {}
    for r in win_rows:
        fk = r["file"]
        tid = int(r["track_id"])
        b = int(r["bin_30s"])
        by_file[fk][tid][b] = {
            "site": r["site"],
            "date": r["date"],
            "cn": int(r["n_valid_ici"]),
            "cl": float(r["med_log_ici"]) if r["med_log_ici"] != "" else None,
            "gn": int(r["g_n_valid_ici"]),
            "gl": float(r["g_med_log_ici"]) if r["g_med_log_ici"] != "" else None,
        }
        u_map[(fk, tid)] = np.array([float(r["ux"]), float(r["uy"]), float(r["uz"])])

    recs = []
    for fk, tmap in sorted(by_file.items()):
        vset = veto_map.get(fk, set())
        tids = sorted(tmap.keys())
        for tb in tids:
            ub = u_map[(fk, tb)]
            mb = tmap[tb]
            for b, bc in mb.items():
                # Target for decision at end of 30-s bin b (t0 = (b+1)*30) is row b+1's guarded
                # window [t0+3, t0+33) — zero overlap with bin b.
                bn = mb.get(b + 1)
                if bn is None or bc["cn"] < MIN_ICI or bn["gn"] < MIN_ICI or bc["cl"] is None or bn["gl"] is None:
                    continue
                bp = mb.get(b - 1)
                if bp is None or bp["cn"] < MIN_ICI or bp["cl"] is None:
                    continue
                for ta in tids:
                    if ta == tb or (min(ta, tb), max(ta, tb)) in vset:
                        continue
                    if float(np.dot(u_map[(fk, ta)], ub)) > cos_sep:
                        continue
                    ma = tmap[ta]
                    ac = ma.get(b)
                    ap = ma.get(b - 1)
                    if ac is None or ap is None or ac["cn"] < MIN_ICI or ap["cn"] < MIN_ICI or ac["cl"] is None or ap["cl"] is None:
                        continue
                    an1 = ma.get(b + 1)
                    an2 = ma.get(b + 2)
                    d_fut = (an2["gl"] - an1["gl"]) if (an1 is not None and an1["gn"] >= MIN_ICI and an1["gl"] is not None and an2 is not None and an2["gn"] >= MIN_ICI and an2["gl"] is not None) else None
                    recs.append({
                        "file": fk,
                        "ta": ta,
                        "tb": tb,
                        "b": b,
                        "sdate": f"{bc['site']}:{bc['date']}",
                        "ici_b_cur": bc["cl"],
                        "d_ici_b_prev": bc["cl"] - bp["cl"],
                        "d_ici_b_next": bn["gl"] - bc["cl"],
                        "ici_a_cur": ac["cl"],
                        "d_ici_a": ac["cl"] - ap["cl"],
                        "d_ici_a_fut": d_fut,
                    })

    by_d = defaultdict(list)
    for q in recs:
        by_d[q["sdate"]].append(q)
    keys = sorted(by_d.keys())
    out = {
        "n_rows": len(recs),
        "n_dates": len(keys),
        "n_dates_ge5": sum(1 for k in keys if len(by_d[k]) >= 5),
        "date_counts": {k: len(by_d[k]) for k in keys},
    }
    if len(recs) < 12:
        return out

    def eval_boot(sub_recs, key_x="d_ici_a", nb=N_BOOT):
        x = np.array([q[key_x] for q in sub_recs])
        y = np.array([q["d_ici_b_next"] for q in sub_recs])
        z = np.column_stack([np.ones(len(sub_recs)), [q["ici_b_cur"] for q in sub_recs], [q["d_ici_b_prev"] for q in sub_recs]])
        obs = partial_r(x, y, z)
        bd = defaultdict(list)
        for q in sub_recs:
            bd[q["sdate"]].append(q)
        ks = sorted(bd.keys())
        rng = np.random.default_rng(SEED)
        bvals = []
        if len(ks) >= 2:
            mats = [(np.array([q[key_x] for q in bd[k]]), np.array([q["d_ici_b_next"] for q in bd[k]]),
                     np.column_stack([np.ones(len(bd[k])), [q["ici_b_cur"] for q in bd[k]], [q["d_ici_b_prev"] for q in bd[k]]])) for k in ks]
            for _ in range(nb):
                pick = rng.integers(0, len(ks), size=len(ks))
                v = partial_r(np.concatenate([mats[i][0] for i in pick]), np.concatenate([mats[i][1] for i in pick]), np.vstack([mats[i][2] for i in pick]))
                if math.isfinite(v):
                    bvals.append(v)
        return obs, (float(np.percentile(bvals, 2.5)) if bvals else None), (float(np.percentile(bvals, 97.5)) if bvals else None)

    rp, lo, hi = eval_boot(recs)
    # Per-date r
    per_d = {}
    for k in keys:
        if len(by_d[k]) >= 8:
            rs = by_d[k]
            rk = partial_r(np.array([q["d_ici_a"] for q in rs]), np.array([q["d_ici_b_next"] for q in rs]),
                           np.column_stack([np.ones(len(rs)), [q["ici_b_cur"] for q in rs], [q["d_ici_b_prev"] for q in rs]]))
            if math.isfinite(rk):
                per_d[k] = {"n": len(rs), "r": round(rk, 4)}
    eq_r = float(np.mean([v["r"] for v in per_d.values()])) if per_d else None

    # LODO M1 vs M0
    X0 = np.column_stack([np.ones(len(recs)), [q["ici_b_cur"] for q in recs], [q["d_ici_b_prev"] for q in recs]])
    X1 = np.column_stack([X0, [q["d_ici_a"] for q in recs]])
    y = np.array([q["d_ici_b_next"] for q in recs])
    lodo = lodo_ridge(X0, X1, y, [q["sdate"] for q in recs])

    # Anti-causal future A control (matched rows)
    fsub = [q for q in recs if q["d_ici_a_fut"] is not None]
    rfut_info = {"n_rows": len(fsub), "r_fwd": None, "r_fut": None, "diff": None}
    if len(fsub) >= 12:
        rf, _, _ = eval_boot(fsub, "d_ici_a", nb=0)
        rb, _, _ = eval_boot(fsub, "d_ici_a_fut", nb=0)
        rfut_info = {"n_rows": len(fsub), "r_fwd": round(rf, 5), "r_fut": round(rb, 5), "diff": round(rf - rb, 5)}

    # Circular shift null within (file, ta)
    a_dvals = {}
    for fk, tmap in by_file.items():
        for ta, ma in tmap.items():
            dmap = {}
            for b, ac in ma.items():
                ap = ma.get(b - 1)
                if ap and ac["cn"] >= MIN_ICI and ap["cn"] >= MIN_ICI and ac["cl"] is not None and ap["cl"] is not None:
                    dmap[b] = ac["cl"] - ap["cl"]
            if len(dmap) >= 3:
                ks = sorted(dmap)
                a_dvals[(fk, ta)] = (ks, {k: i for i, k in enumerate(ks)}, np.array([dmap[k] for k in ks]))
    slot_grp = defaultdict(list)
    for si, q in enumerate(recs):
        slot_grp[(q["file"], q["ta"])].append(si)
    rng = np.random.default_rng(SEED + 31)
    null_rs = []
    for _ in range(N_SHIFT):
        xs, idxs = [], []
        for key, sis in slot_grp.items():
            if key not in a_dvals:
                continue
            ks, pos, vals = a_dvals[key]
            L = len(ks)
            sh = int(rng.integers(max(1, L // 4), max(2, L - L // 4))) if L >= 4 else int(rng.integers(1, L))
            for si in sis:
                xs.append(vals[(pos[recs[si]["b"]] + sh) % L])
                idxs.append(si)
        if len(xs) >= 12:
            rsh = partial_r(np.array(xs), y[idxs], X0[idxs])
            if math.isfinite(rsh):
                null_rs.append(rsh)
    max_span_bins = max((ks[-1] - ks[0] + 1 for ks, _, _ in a_dvals.values()), default=0)
    sh_info = {"p_shift": None, "null_mean": None, "null_sd": None, "null_q95": None}
    if null_rs:
        na = np.array(null_rs)
        sh_info = {
            "n_shifts": len(na),
            "p_shift": round(float((1 + np.sum(na >= rp)) / (1 + len(na))), 5),
            "null_mean": round(float(na.mean()), 5),
            "null_sd": round(float(na.std()), 5),
            "null_q95": round(float(np.percentile(na, 95)), 5),
            "max_track_span_min": round(max_span_bins * WIN_S / 60.0, 2),
            "shift_rule": "within-track circular shift over [L//4, L-L//4] 30-s bins (9-min ADEON files cannot support 15-min shifts)",
        }

    # Drop top-2 dates
    d2_info = None
    dc = sorted(out["date_counts"].items(), key=lambda kv: -kv[1])
    if len(dc) > 4:
        drop2 = {dc[0][0], dc[1][0]}
        dsub = [q for q in recs if q["sdate"] not in drop2]
        if len(dsub) >= 12:
            r2, lo2, hi2 = eval_boot(dsub, nb=2000)
            d2_info = {"dropped": sorted(drop2), "n_rows": len(dsub), "pooled_r": round(r2, 5), "ci_lo": round(lo2, 5) if lo2 is not None else None, "ci_hi": round(hi2, 5) if hi2 is not None else None}

    ia = np.array([q["ici_a_cur"] for q in recs])
    ib = np.array([q["ici_b_cur"] for q in recs])
    r_p4 = float(np.corrcoef(ia, ib)[0, 1]) if ia.std() > 0 and ib.std() > 0 else None

    out |= {
        "p1_pooled_r": round(rp, 5) if math.isfinite(rp) else None,
        "p1_ci_lo": round(lo, 5) if lo is not None else None,
        "p1_ci_hi": round(hi, 5) if hi is not None else None,
        "p1_eq_date_r": round(eq_r, 5) if eq_r is not None else None,
        "per_date": per_d,
        "lodo_m1_vs_m0": lodo,
        "fwd_vs_fut": rfut_info,
        "shift_null": sh_info,
        "drop_top2": d2_info,
        "p4_ici_r": round(r_p4, 5) if r_p4 is not None else None,
    }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="experiments/shru-pace/atlantic_files.csv")
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--replay-csv", default=None, help="Score offline from committed windows CSV")
    ap.add_argument("--out-json", default="experiments/shru-pace/atlantic-summary.json")
    ap.add_argument("--out-sha", default="experiments/shru-pace/atlantic.sha256")
    ap.add_argument("--out-csv", default="experiments/shru-pace/atlantic-windows.csv")
    ap.add_argument("--out-veto", default=None)
    args = ap.parse_args()

    if args.replay_csv:
        win_rows = list(csv.DictReader(open(args.replay_csv)))
        vmap = defaultdict(set)
        if args.out_veto and Path(args.out_veto).exists():
            raw_v = json.loads(Path(args.out_veto).read_text())
            for fk, pairs in raw_v.items():
                for a, b in pairs:
                    vmap[fk].add((min(int(a), int(b)), max(int(a), int(b))))
        res = score_windows(win_rows, vmap)
        print("ATLANTIC REPLAY:", json.dumps(res, indent=2))
        if args.out_json:
            Path(args.out_json).write_text(json.dumps(res, indent=2))
        return

    assert args.work_dir, "--work-dir required when not using --replay-csv"
    work = Path(args.work_dir)
    work.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(args.manifest)))
    sha_lines, win_rows, file_qc = [], [], []
    veto_map: dict[str, set[tuple[int, int]]] = defaultdict(set)
    veto_json: dict[str, list[list[int]]] = {}

    for r in rows:
        t0 = time.time()
        fn = r["file"]
        fp = work / fn
        if not fp.exists():
            download_gcs(r["gcs_path"], fp)
        sh = sha256_file(fp)
        sha_lines.append(f"{sh}  {r['site']}/{fn}")
        trks, vetoed = extract_adeon_tracks(fp)
        fp.unlink(missing_ok=True)
        veto_json[fn] = [[a, b] for a, b in vetoed]
        for a, b in vetoed:
            veto_map[fn].add((min(a, b), max(a, b)))
        n_wb = 0
        for tr in trks:
            ts = np.array(tr["ts"])
            bmin, bmax = int(ts[0] // WIN_S), int(ts[-1] // WIN_S)
            for b in range(bmin, bmax + 1):
                lo = b * WIN_S
                c_ts = ts[(ts >= lo) & (ts < lo + WIN_S)]
                # Row b's guarded bin covers [b*30+3, (b+1)*30+3); score_windows reads row b+1
                # for a decision at the end of bin b.
                g_ts = ts[(ts >= lo + GUARD_S) & (ts < lo + WIN_S + GUARD_S)]
                def stat(a):
                    if len(a) < 2:
                        return 0, None
                    d = np.diff(a)
                    ok = d[(d >= 0.15) & (d <= 2.50)]
                    return int(len(ok)), (float(np.median(np.log(ok))) if len(ok) else None)
                cn, cl = stat(c_ts)
                gn, gl = stat(g_ts)
                if cn > 0 or gn > 0:
                    n_wb += 1
                    win_rows.append({
                        "site": r["site"], "dep": r["dep"], "date": r["date"], "file": fn,
                        "bin_30s": b, "track_id": tr["tid"], "ux": round(tr["u"][0], 4), "uy": round(tr["u"][1], 4), "uz": round(tr["u"][2], 4),
                        "n_valid_ici": cn, "med_log_ici": round(cl, 5) if cl is not None else "",
                        "g_n_valid_ici": gn, "g_med_log_ici": round(gl, 5) if gl is not None else "",
                    })
        file_qc.append({"site": r["site"], "date": r["date"], "file": fn, "tracks": len(trks), "echo_vetoed": len(vetoed), "win_rows": n_wb, "elapsed_s": round(time.time() - t0, 1)})
        print(f"[ATL] {r['site']} {r['date']} {fn}: trks={len(trks)} echo_v={len(vetoed)} wins={n_wb} ({time.time()-t0:.1f}s)", flush=True)

    Path(args.out_sha).write_text("\n".join(sha_lines) + "\n")
    with open(args.out_csv, "w", newline="") as f:
        cols = ["site", "dep", "date", "file", "bin_30s", "track_id", "ux", "uy", "uz", "n_valid_ici", "med_log_ici", "g_n_valid_ici", "g_med_log_ici"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(win_rows)
    if args.out_veto:
        Path(args.out_veto).write_text(json.dumps(veto_json, indent=2))
    res = score_windows(win_rows, veto_map) | {"n_files": len(rows), "files": file_qc, "echo_veto": veto_json}
    Path(args.out_json).write_text(json.dumps(res, indent=2))
    print("ATLANTIC SUMMARY:", json.dumps({k: v for k, v in res.items() if k not in ("files", "echo_veto")}, indent=2))


if __name__ == "__main__":
    main()
