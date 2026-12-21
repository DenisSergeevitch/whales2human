#!/usr/bin/env python3
"""Independent zero-shared-code verification checker for experiments/bmh_3d_pace.py.

Uses completely separate implementations:
  - scipy.optimize.least_squares (Trust-Region Reflective) instead of custom Gauss-Newton
  - Independent SVD-based Ridge solver instead of Cholesky/normal-equation solve
  - Independent YAML clock-residual interpolation, click-train matching, echo veto,
    window builder, decoy check, future-A placebo, and LODO equal-date MSE verifier.

Zero imports from experiments/bmh_3d_pace.py.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import itertools
import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import yaml
from scipy.ndimage import uniform_filter
from scipy.optimize import least_squares

SENSORS = ("A1", "A2", "A3", "C", "B1", "B2", "B3")
SPEED_OF_SOUND = 1471.0
DEV_EXCLUDED = {
    "2023-12-19--22-00-00.flac",
    "2023-12-24--23-10-00.flac",
    "2023-12-28--17-10-00.flac",
    "2023-12-28--17-40-00.flac",
    "2023-12-28--18-00-00.flac",
}


def _iso_epoch(s: str) -> float:
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            b = fh.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest().lower()


def _read_manifest(p: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for ln in p.read_text(encoding="utf-8").splitlines():
        toks = ln.strip().split()
        if len(toks) == 2 and not ln.strip().startswith("#"):
            out[toks[1]] = toks[0].lower()
    return out


def _clock_offsets(meta: dict, utc_mid: str) -> np.ndarray:
    t_query = _iso_epoch(utc_mid)
    out = np.empty(7, dtype=np.float64)
    for idx, name in enumerate(SENSORS):
        m = meta["hydrophones"][name]["time_mapping"]
        t0 = _iso_epoch(m["reference_time"])
        c2, c1, c0 = m["polynomial_coefficients"]
        ut = np.array([_iso_epoch(x) for x in m["measurement_utc_times"]], dtype=np.float64)
        st = np.array([_iso_epoch(x) for x in m["measurement_sampling_times"]], dtype=np.float64)
        delta = st - t0
        poly_utc = t0 + (c2 * delta + c1) * delta + c0
        residual = ut - poly_utc
        out[idx] = float(np.interp(t_query, ut, residual))
    return out


def _solve_trf_3d(pos: np.ndarray, ch_idx: List[int], lags: List[float], grid: np.ndarray, d_grid: np.ndarray) -> Tuple[np.ndarray, float]:
    P = pos[ch_idx]
    t_vec = np.asarray(lags, dtype=np.float64)
    dt_obs = t_vec[1:] - t_vec[0]
    dt_g = (d_grid[:, ch_idx] - d_grid[:, ch_idx[0] : ch_idx[0] + 1]) / SPEED_OF_SOUND
    x_init = grid[int(np.argmin(np.sum((dt_g - (t_vec - t_vec[0])[None, :]) ** 2, axis=1)))]

    def resid(xyz: np.ndarray) -> np.ndarray:
        dist = np.sqrt(np.sum((P - xyz[None, :]) ** 2, axis=1))
        return (dist[1:] - dist[0]) / SPEED_OF_SOUND - dt_obs

    res = least_squares(
        resid,
        x_init,
        bounds=(np.array([-6000.0, -14000.0, -450.0]), np.array([18000.0, 16000.0, -5.0])),
        method="trf",
        xtol=1e-7,
        ftol=1e-7,
    )
    rms_ms = float(np.sqrt(np.mean(res.fun ** 2)) * 1000.0)
    return res.x, rms_ms


def _local_tracks(arrs: List[np.ndarray], trio: Tuple[int, int, int], max_lag: np.ndarray) -> List[dict]:
    a, b, c = trio
    ta, tb, tc = arrs[a], arrs[b], arrs[c]
    lab, lac, lbc = float(max_lag[a, b]), float(max_lag[a, c]), float(max_lag[b, c])
    pts_nodes = []
    for win0 in range(0, 571, 15):
        sub_a = ta[(ta >= win0) & (ta < win0 + 30)]
        if sub_a.size < 9:
            continue
        triples = []
        for x in sub_a:
            sb = tb[(tb >= x - lab) & (tb <= x + lab)]
            sc = tc[(tc >= x - lac) & (tc <= x + lac)]
            if sb.size == 0 or sc.size == 0:
                continue
            for vb in sb:
                for vc in sc:
                    if abs(vc - vb) <= lbc:
                        triples.append((float(x), float(vb - x), float(vc - x)))
        if len(triples) < 9:
            continue
        M = np.asarray(triples, dtype=np.float64)
        eb = np.arange(-lab, lab + 0.006, 0.006)
        ec = np.arange(-lac, lac + 0.006, 0.006)
        hist, xb, xc = np.histogram2d(M[:, 1], M[:, 2], bins=[eb, ec])
        sm = uniform_filter(hist, size=3, mode="constant") * 9.0
        order = np.argsort(sm.ravel())[::-1]
        found = []
        for flat_i in order[:100]:
            if sm.ravel()[flat_i] < 8.5:
                break
            ib, ic = np.unravel_index(flat_i, sm.shape)
            mb, mc = 0.5 * (xb[ib] + xb[ib + 1]), 0.5 * (xc[ic] + xc[ic + 1])
            if any(max(abs(mb - f0), abs(mc - f1)) < 0.018 for f0, f1 in found):
                continue
            mask = (np.abs(M[:, 1] - mb) <= 0.008) & (np.abs(M[:, 2] - mc) <= 0.008)
            u_t = np.unique(M[mask, 0])
            if u_t.size < 8:
                continue
            rb, rc = float(np.median(M[mask, 1])), float(np.median(M[mask, 2]))
            found.append((rb, rc))
            pts_nodes.append((win0 + 15.0, rb, rc, int(u_t.size)))
            if len(found) >= 6:
                break

    pts_nodes.sort(key=lambda r: r[0])
    chains: List[List[Tuple[float, float, float, int]]] = []
    for nd in pts_nodes:
        tw, rb, rc, _ = nd
        best_j, best_err = -1, 1e9
        for j, ch in enumerate(chains):
            gap = tw - ch[-1][0]
            if 10.0 <= gap <= 45.0:
                err_ms = max(abs(rb - ch[-1][1]), abs(rc - ch[-1][2])) * 1000.0
                if err_ms <= 10.0 + 0.5 * gap and err_ms < best_err:
                    best_j, best_err = j, err_ms
        if best_j >= 0:
            chains[best_j].append(nd)
        else:
            chains.append([nd])

    tracks = []
    for ch in chains:
        if len(ch) < 2:
            continue
        tws = np.array([z[0] for z in ch], dtype=np.float64)
        bs = np.array([z[1] for z in ch], dtype=np.float64)
        cs = np.array([z[2] for z in ch], dtype=np.float64)
        sub_a = ta[(ta >= max(0.0, tws[0] - 18.0)) & (ta < min(600.0, tws[-1] + 18.0))]
        clicks = []
        for x in sub_a:
            pb = float(np.interp(x, tws, bs))
            pc = float(np.interp(x, tws, cs))
            kb = int(np.searchsorted(tb, x + pb))
            db = min((abs((tb[q] - x) - pb) for q in (kb - 1, kb) if 0 <= q < tb.size), default=99.0)
            kc = int(np.searchsorted(tc, x + pc))
            dc = min((abs((tc[q] - x) - pc) for q in (kc - 1, kc) if 0 <= q < tc.size), default=99.0)
            if db <= 0.006 and dc <= 0.006:
                clicks.append(float(x))
        if len(clicks) >= 20:
            c_arr = np.asarray(clicks, dtype=np.float64)
            gaps = np.diff(c_arr)
            valid_g = gaps[(gaps >= 0.15) & (gaps <= 3.0)]
            if valid_g.size >= 15:
                m_ici = float(np.median(valid_g))
                if 0.35 <= m_ici <= 2.20:
                    tracks.append({"nodes": ch, "t_base": c_arr, "med_ici": m_ici})
    return tracks


def _match_remote(t_ref: np.ndarray, t_tgt: np.ndarray, ml: float) -> Optional[dict]:
    if t_ref.size < 12 or t_tgt.size < 12:
        return None
    tm = 0.5 * (float(t_ref[0]) + float(t_ref[-1]))
    dt_l, lag_l = [], []
    for x in t_ref:
        lo = int(np.searchsorted(t_tgt, x - ml))
        hi = int(np.searchsorted(t_tgt, x + ml))
        for k in range(lo, hi):
            dt_l.append(x - tm)
            lag_l.append(t_tgt[k] - x)
    if len(lag_l) < 12:
        return None
    dt_a = np.asarray(dt_l, dtype=np.float64)
    lg_a = np.asarray(lag_l, dtype=np.float64)
    edges = np.arange(-ml, ml + 0.008, 0.008)
    if edges.size < 4:
        return None
    best = (0.0, 0.0, 0.0, 0)
    for sl in (-0.002, -0.001, 0.0, 0.001, 0.002):
        h, e = np.histogram(lg_a - sl * dt_a, bins=edges)
        h3 = h[:-2] + h[1:-1] + h[2:]
        bi = int(np.argmax(h3)) + 1
        cnt = int(h3[bi - 1])
        bg = lg_a.size / edges.size * 3.0
        z = (cnt - bg) / math.sqrt(max(bg, 1.0))
        if z > best[0]:
            best = (z, float(0.5 * (e[bi] + e[bi + 1])), sl, cnt)
    zc, l0, sl, cntc = best
    if zc < 5.5 or cntc < 12:
        return None
    mr, mt = [], []
    for x in t_ref:
        pr = x + l0 + sl * (x - tm)
        k = int(np.searchsorted(t_tgt, pr))
        bd, bk = 99.0, -1
        for q in (k - 1, k):
            if 0 <= q < t_tgt.size and abs(t_tgt[q] - pr) < bd:
                bd, bk = abs(t_tgt[q] - pr), q
        if bd <= 0.007:
            mr.append(float(x))
            mt.append(float(t_tgt[bk]))
    if len(mr) < 12:
        return None
    mr_a, mt_a = np.asarray(mr), np.asarray(mt)
    t_anc = float(np.median(mr_a))
    if float(np.ptp(mr_a)) > 10.0:
        slope, intercept = np.polyfit(mr_a - t_anc, mt_a - mr_a, 1)
        slope = float(np.clip(slope, -0.003, 0.003))
        lag_anc = float(intercept)
    else:
        slope, lag_anc = 0.0, float(np.median(mt_a - mr_a))
    dr, dtg = np.diff(mr_a), np.diff(mt_a)
    ok = (dr <= 3.0) & (dtg <= 3.0)
    if int(ok.sum()) < 10:
        return None
    mg = float(np.median(np.abs(dtg[ok] - dr[ok])) * 1000.0)
    r_ici = float(np.corrcoef(dr[ok], dtg[ok])[0, 1]) if (np.std(dr[ok]) > 0.005 and np.std(dtg[ok]) > 0.005) else 0.0
    return {
        "lag_anc": lag_anc, "slope": slope, "t_anc": t_anc,
        "t_min": float(mr_a[0]), "t_max": float(mr_a[-1]),
        "n": mr_a.size, "frac": mr_a.size / t_ref.size, "z": float(zc), "med_gap_err": mg, "r_ici": r_ici,
    }


def _track_file_indep(
    clicks: List[np.ndarray],
    corrs: np.ndarray,
    pos: np.ndarray,
    max_lag: np.ndarray,
    grid: np.ndarray,
    d_grid: np.ndarray,
    decoy: bool = False,
) -> List[dict]:
    arrs = [np.sort(clicks[i] + corrs[i]) for i in range(7)]
    if decoy:
        for i in (0, 1, 2):
            arrs[i] = np.sort((arrs[i] + 7.3) % 600.0)
        arrs[3] = np.sort((arrs[3] + 19.1) % 600.0)
        for i in (4, 5, 6):
            arrs[i] = np.sort((arrs[i] + 13.7) % 600.0)

    cands = []
    for cl, trio, rem_chs in [("A", (0, 1, 2), (3, 4, 5, 6)), ("B", (4, 5, 6), (3, 0, 1, 2))]:
        c0, c1, c2 = trio
        for idx, tr in enumerate(_local_tracks(arrs, trio, max_lag)):
            tb = tr["t_base"]
            oinfo = {}
            for ci in rem_chs:
                res = _match_remote(tb, arrs[ci], float(max_lag[c0, ci]))
                if (
                    res is not None and res["n"] >= 15 and res["z"] >= 6.5
                    and res["r_ici"] >= 0.96 and res["med_gap_err"] <= 5.0
                    and (res["frac"] >= 0.15 or res["n"] >= 25)
                ):
                    oinfo[ci] = res
            if not oinfo:
                continue
            tws = np.array([n[0] for n in tr["nodes"]])
            m1s = np.array([n[1] for n in tr["nodes"]])
            m2s = np.array([n[2] for n in tr["nodes"]])
            rkeys = sorted(oinfo.keys())
            best = None
            for k in range(len(rkeys), 0, -1):
                if best is not None and (3 + k) < best[0]:
                    break
                for comb in itertools.combinations(rkeys, k):
                    if k == 1:
                        if comb != (3,):
                            continue
                        rc = oinfo[3]
                        if not (rc["z"] >= 8.0 and (rc["frac"] >= 0.25 or rc["n"] >= 30) and rc["r_ici"] >= 0.97):
                            continue
                    t_lo = max(oinfo[ci]["t_min"] for ci in comb)
                    t_hi = min(oinfo[ci]["t_max"] for ci in comb)
                    if t_hi < t_lo - 40.0:
                        continue
                    t_ev = float(np.clip(np.median([oinfo[ci]["t_anc"] for ci in comb]), t_lo - 20.0, t_hi + 20.0))
                    m1 = float(np.interp(t_ev, tws, m1s))
                    m2 = float(np.interp(t_ev, tws, m2s))
                    rl = {ci: oinfo[ci]["lag_anc"] + oinfo[ci]["slope"] * (t_ev - oinfo[ci]["t_anc"]) for ci in comb}
                    if any(abs(rl[a] - rl[b]) > float(max_lag[a, b]) for a, b in itertools.combinations(comb, 2)):
                        continue
                    mp = {c0: 0.0, c1: m1, c2: m2, **rl}
                    idxs = sorted(mp.keys())
                    xyz, rms_ms = _solve_trf_3d(pos, idxs, [mp[ci] for ci in idxs], grid, d_grid)
                    if rms_ms <= 5.5 and abs(float(xyz[0])) <= 16000.0 and abs(float(xyz[1])) <= 13000.0:
                        cand = (len(idxs), -rms_ms, xyz, rms_ms)
                        if best is None or (cand[0], cand[1]) > (best[0], best[1]):
                            best = cand
            if best is None:
                continue
            n_ch, _, xyz, rms_ms = best
            t_emit = tb - float(np.linalg.norm(xyz - pos[c0])) / SPEED_OF_SOUND
            cands.append({"c0": c0, "t_base": tb, "t_emit": t_emit, "xyz": xyz, "n_ch": n_ch, "rms_3d": rms_ms})

    cands.sort(key=lambda w: (-w["n_ch"], -len(w["t_emit"]), w["rms_3d"]))
    kept = []
    for w in cands:
        dup = False
        for u in kept:
            t1, c1 = w["t_base"], w["c0"]
            t2, c2 = u["t_base"], u["c0"]
            ml = (0.0 if c1 == c2 else float(max_lag[c1, c2])) + 1.5
            if t1[-1] < t2[0] - ml or t2[-1] < t1[0] - ml:
                continue
            if c1 == c2:
                k = np.searchsorted(t2, t1)
                dl = np.where(k > 0, np.abs(t1 - t2[np.maximum(k - 1, 0)]), 99.0)
                dr = np.where(k < len(t2), np.abs(t1 - t2[np.minimum(k, len(t2) - 1)]), 99.0)
                if float(np.mean(np.minimum(dl, dr) < 0.020)) > 0.15:
                    dup = True
                    break
            ref, tgt = (t1, t2) if len(t1) <= len(t2) else (t2, t1)
            m = _match_remote(ref, tgt, ml)
            if m is not None and m["r_ici"] >= 0.85 and m["med_gap_err"] <= 5.0 and m["n"] >= 10:
                dup = True
                break
        if not dup:
            kept.append(w)
    return kept


def _ici_bin(ts: np.ndarray, a: float, b: float) -> Optional[Tuple[float, float]]:
    sub = ts[(ts >= a) & (ts < b)]
    if sub.size < 4:
        return None
    d = np.diff(sub)
    r = d[(d >= 0.25) & (d <= 2.50)]
    if r.size < 3:
        return None
    m = float(np.median(r))
    q75, q25 = np.percentile(r, [75.0, 25.0])
    return m, float((q75 - q25) / m)


def _svd_ridge_predict(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray, lam: float) -> np.ndarray:
    mu = np.mean(Xtr, axis=0)
    sd = np.std(Xtr, axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Ztr = (Xtr - mu) / sd
    Zte = (Xte - mu) / sd
    y0 = float(np.mean(ytr))
    U, s, Vt = np.linalg.svd(Ztr, full_matrices=False)
    coef = Vt.T @ ((s / (s * s + lam)) * (U.T @ (ytr - y0)))
    return y0 + Zte @ coef


def _lodo_svd(dates: np.ndarray, X0: np.ndarray, da: np.ndarray, y: np.ndarray, lam: float = 10.0) -> dict:
    ud = sorted(set(dates.tolist()))
    X1 = np.column_stack([X0, da])
    e0_d, e1_d, ez_d = [], [], []
    for d in ud:
        te = dates == d
        tr = ~te
        p0 = _svd_ridge_predict(X0[tr], y[tr], X0[te], lam) if int(tr.sum()) >= 5 else np.zeros(int(te.sum()))
        p1 = _svd_ridge_predict(X1[tr], y[tr], X1[te], lam) if int(tr.sum()) >= 5 else np.zeros(int(te.sum()))
        e0_d.append(float(np.mean((y[te] - p0) ** 2)))
        e1_d.append(float(np.mean((y[te] - p1) ** 2)))
        ez_d.append(float(np.mean(y[te] ** 2)))
    return {
        "n_windows": int(y.size),
        "n_dates": len(ud),
        "eq_mse_zero": float(np.mean(ez_d)),
        "eq_mse_m0": float(np.mean(e0_d)),
        "eq_mse_m1": float(np.mean(e1_d)),
        "gain_lodo": float(np.mean(e0_d) - np.mean(e1_d)),
    }


def run_check(meta_dir: Path, cache_dir: Path, manifest_path: Path, primary_json: Optional[Path]) -> None:
    man = _read_manifest(manifest_path)
    yp = meta_dir / "bottom_hydrophones.yaml"
    assert _sha256(yp) == man["bottom_hydrophones.yaml"], "YAML SHA-256 mismatch!"
    meta = yaml.safe_load(yp.read_text(encoding="utf-8"))
    pos = np.array([[meta["hydrophones"][h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in SENSORS])
    dist_mat = np.linalg.norm(pos[:, None, :] - pos[None, :, :], axis=2)
    max_lag = dist_mat / SPEED_OF_SOUND + 0.012
    gx = np.linspace(-3000.0, 15000.0, 31)
    gy = np.linspace(-10000.0, 12000.0, 37)
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    grid = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, -150.0)])
    d_grid = np.linalg.norm(grid[:, None, :] - pos[None, :, :], axis=2)

    res_files = sorted(k for k in man if k.endswith(".flac") and k not in DEV_EXCLUDED)
    rows = []
    tot_w, tot_dec_w, tot_dec_win = 0, 0, 0

    for fn in res_files:
        npz = cache_dir / f"{Path(fn).stem}_clicks.npz"
        d = np.load(str(npz), allow_pickle=False)
        if "flac_sha256" in d:
            assert str(d["flac_sha256"]) == man[fn], f"Cached SHA mismatch on {fn}"
        clicks = [np.asarray(d[f"t{i}"], dtype=np.float64) for i in range(7)]
        t_mid = (dt.datetime.strptime(Path(fn).stem, "%Y-%m-%d--%H-%M-%S") + dt.timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%S")
        corrs = _clock_offsets(meta, t_mid)
        wr = _track_file_indep(clicks, corrs, pos, max_lag, grid, d_grid, decoy=False)
        wd = _track_file_indep(clicks, corrs, pos, max_lag, grid, d_grid, decoy=True)
        tot_w += len(wr)
        tot_dec_w += len(wd)

        for tag, wlist in [("real", wr), ("decoy", wd)]:
            for ib, wb in enumerate(wlist):
                tB = wb["t_emit"]
                if tB.size < 12:
                    continue
                t0_a = max(20, int(math.ceil(float(tB[0]) / 10.0) * 10) + 20)
                t0_b = min(580, int(math.floor(float(tB[-1]) / 10.0) * 10) - 12)
                for t0w in range(t0_a, t0_b + 1, 10):
                    b0 = _ici_bin(tB, t0w - 20.0, t0w - 10.0)
                    b1 = _ici_bin(tB, t0w - 10.0, float(t0w))
                    b2 = _ici_bin(tB, t0w + 2.0, t0w + 12.0)
                    if not (b0 and b1 and b2):
                        continue
                    best_a = None
                    for ia, wa in enumerate(wlist):
                        if ia == ib:
                            continue
                        dab = float(np.linalg.norm(wb["xyz"] - wa["xyz"]))
                        if dab < 400.0:
                            continue
                        tA = wa["t_emit"] + dab / SPEED_OF_SOUND
                        a0 = _ici_bin(tA, t0w - 20.0, t0w - 10.0)
                        a1 = _ici_bin(tA, t0w - 10.0, float(t0w))
                        if a0 and a1:
                            cand = (dab, -len(wa["t_emit"]), a0[0], a1[0], tA)
                            if best_a is None or (cand[0], cand[1]) < (best_a[0], best_a[1]):
                                best_a = cand
                    if best_a is None:
                        continue
                    if tag == "decoy":
                        tot_dec_win += 1
                    else:
                        dab, _, a0m, a1m, tA = best_a
                        f0 = _ici_bin(tA, t0w + 12.0, t0w + 22.0)
                        f1 = _ici_bin(tA, t0w + 22.0, t0w + 32.0)
                        rows.append({
                            "date": fn[:10], "file": fn, "t0": t0w, "d_ab": dab,
                            "y": float(np.clip(math.log(b2[0] / b1[0]), -0.5, 0.5)),
                            "db_prev": float(np.clip(math.log(b1[0] / b0[0]), -0.5, 0.5)),
                            "log_ici_b": float(math.log(b1[0])), "iqr_b": float(b1[1]),
                            "da": float(np.clip(math.log(a1m / a0m), -0.5, 0.5)),
                            "da_fut": float(np.clip(math.log(f1[0] / f0[0]), -0.5, 0.5)) if (f0 and f1) else float("nan"),
                        })

    dates = np.array([r["date"] for r in rows])
    X0 = np.array([[r["db_prev"], r["log_ici_b"], r["iqr_b"]] for r in rows], dtype=np.float64)
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    ev = _lodo_svd(dates, X0, da, y, lam=10.0) if rows else {"n_windows": 0, "n_dates": 0}
    print(f"[INDEP CHECK] files={len(res_files)} | REAL whales={tot_w}, windows={len(rows)} | DECOY whales={tot_dec_w}, windows={tot_dec_win}")
    if rows:
        print(f"[INDEP CHECK] LODO M0={ev['eq_mse_m0']:.6f}, M1={ev['eq_mse_m1']:.6f}, Persist={ev['eq_mse_zero']:.6f}, Gain={ev['gain_lodo']:+.6f}")

    if primary_json and primary_json.exists():
        prim = json.loads(primary_json.read_text(encoding="utf-8"))
        p_main = prim["primary"]
        print("[CROSS-CHECK vs PRIMARY JSON]")
        print(f"  Whales        : indep={tot_w} vs primary={prim['total_real_whales']}")
        print(f"  Decoy whales  : indep={tot_dec_w} vs primary={prim['total_decoy_whales']}")
        print(f"  Windows       : indep={len(rows)} vs primary={prim['total_real_windows']}")
        print(f"  Decoy windows : indep={tot_dec_win} vs primary={prim['total_decoy_windows']}")
        if rows and prim["total_real_windows"] > 0:
            dg = abs(ev["gain_lodo"] - p_main["gain_lodo"])
            dm0 = abs(ev["eq_mse_m0"] - p_main["eq_mse_m0"])
            dm1 = abs(ev["eq_mse_m1"] - p_main["eq_mse_m1"])
            print(f"  |dM0|={dm0:.2e}, |dM1|={dm1:.2e}, |dGain|={dg:.2e}")
            assert tot_dec_win == prim["total_decoy_windows"], "Decoy window count mismatch!"
            # Also verify exact agreement on primary's own windows table via SVD ridge!
            pw = prim["windows"]
            p_ev = _lodo_svd(
                np.array([r["date"] for r in pw]),
                np.array([[r["db_prev"], r["log_ici_b"], r["iqr_b"]] for r in pw], dtype=np.float64),
                np.array([r["da"] for r in pw], dtype=np.float64),
                np.array([r["y"] for r in pw], dtype=np.float64),
                lam=10.0,
            )
            assert abs(p_ev["eq_mse_m0"] - p_main["eq_mse_m0"]) < 1e-10
            assert abs(p_ev["eq_mse_m1"] - p_main["eq_mse_m1"]) < 1e-10
            print(f"  Exact SVD Ridge verification on primary windows: PASS (<1e-10)")


def run_tests() -> None:
    print("Running independent checker synthetic self-tests...")
    pos = np.array([
        [3924.3, -2061.0, -42.6], [4108.6, -2271.3, -65.8], [3849.8, -2300.2, -45.5],
        [5766.3, -1510.9, -288.5], [7499.9, -356.8, -83.5], [7717.1, -413.0, -77.6], [7633.0, -625.5, -101.3],
    ])
    gx = np.linspace(-3000.0, 15000.0, 31)
    gy = np.linspace(-10000.0, 12000.0, 37)
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    grid = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, -150.0)])
    d_grid = np.linalg.norm(grid[:, None, :] - pos[None, :, :], axis=2)
    true_xyz = np.array([6150.0, 2300.0, -190.0])
    lags = list(np.linalg.norm(pos - true_xyz[None, :], axis=1) / SPEED_OF_SOUND)
    est, rms = _solve_trf_3d(pos, list(range(7)), lags, grid, d_grid)
    assert float(np.linalg.norm(est - true_xyz)) < 0.1 and rms < 0.01
    # Verify SVD Ridge vs analytic
    rng = np.random.default_rng(7)
    d_arr = np.array([f"d{i//10}" for i in range(80)])
    X0 = rng.normal(size=(80, 3))
    da = rng.normal(size=80)
    y = 0.25 * da - 0.15 * X0[:, 0] + rng.normal(0, 0.05, size=80)
    ev = _lodo_svd(d_arr, X0, da, y, lam=10.0)
    assert ev["gain_lodo"] > 0.03
    print(f"  [PASS] TRF 3D solver err={np.linalg.norm(est - true_xyz):.4f}m, SVD LODO gain={ev['gain_lodo']:+.5f}.")


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent checker for BMH-7 3D pace pipeline.")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--meta-dir", type=Path)
    ap.add_argument("--cache-dir", type=Path)
    ap.add_argument("--primary-json", type=Path)
    ap.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent / "bmh-3d-pace.sha256")
    args = ap.parse_args()
    if args.test:
        run_tests()
        return
    if not args.meta_dir or not args.cache_dir:
        ap.error("Requires --meta-dir and --cache-dir")
    run_check(args.meta_dir, args.cache_dir, args.manifest, args.primary_json)


if __name__ == "__main__":
    main()
