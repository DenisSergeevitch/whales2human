#!/usr/bin/env python3
"""Cross-ocean log1p_term x depth_km interaction test (Dominica S590Z vs Norway S243C).

Reads ONLY:
- S590Z buzz_events.csv (individual_id, dive_id only; never deanonymizes D001..)
- S101B Data_Sheet_1.ZIP (IsojunnoMiller_2018_btab.csv ONLY; never loads .Rd)
- S243C data_sheet_2.zip & data_sheet_3.zip (C_table_*.mat)
All SHA-256 verified. Implements plan.md verbatim.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import os
import zipfile
from typing import Any

import numpy as np
import scipy.io

SHA_S590Z = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
SHA_DS1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA_DS2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA_DS3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
NA_TOKENS = {"", "NA", "NaN", "nan", "None", "Inf", "-Inf", "inf", "-inf"}
BOOT_DRAWS = 2000
SEED = 20261227
DAY_SEED = 20261228

H_COLS = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_c", "term_x_dc", "log_mrate", "log_xrate"]
STRATA_COLS = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_c", "log_mrate", "log_xrate"]
NO_RICH_COLS = H_COLS + ["log_odba", "abs_vs", "log_pv", "log_hv"]
NO_RICH_PP_COLS = NO_RICH_COLS + ["plat_pp"]


def _pf(val: str | None) -> float | None:
    if val is None or val in NA_TOKENS:
        return None
    try:
        out = float(val)
    except ValueError:
        return None
    return out if math.isfinite(out) else None


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rolling_median_5(x: np.ndarray) -> np.ndarray:
    m = x.size
    if m == 0:
        return x.copy()
    padded = np.full(m + 4, np.nan, dtype=np.float64)
    padded[2 : m + 2] = x
    win = np.column_stack([padded[j : j + m] for j in range(5)])
    return np.nanmedian(win, axis=1)


def segment_buzz(t: np.ndarray, pp: np.ndarray) -> dict[str, float] | None:
    if t.size < 11:
        return None
    dt = np.diff(t)
    vi = np.flatnonzero(dt > 1e-6)
    if vi.size < 10:
        return None
    tl, tr = t[vi], t[vi + 1]
    inst_rate = 1.0 / dt[vi]
    sig = rolling_median_5(inst_rate)
    p90 = float(np.percentile(sig, 90.0))
    mr = float(np.median(inst_rate))
    if p90 <= 0.0 or mr <= 0.0 or not (math.isfinite(p90) and math.isfinite(mr)):
        return None
    hi = np.flatnonzero(sig >= 0.70 * p90)
    if hi.size == 0:
        return None
    a, b = int(hi[0]), int(hi[-1])
    ps, pe = int(vi[a]), int(vi[b]) + 1
    return {
        "ramp_s": float(tl[a] - tl[0]),
        "plat_s": float(tr[b] - tl[a]),
        "term_s": float(tr[-1] - tr[b]),
        "med_rate": mr,
        "p90_rate": p90,
        "plat_pp": float(np.median(pp[ps : pe + 1])),
    }


def load_s590z_pairs(csv_path: str, verify_hash: bool = True) -> tuple[list[dict[str, Any]], str]:
    digest = sha256_file(csv_path)
    if verify_hash:
        assert digest == SHA_S590Z
    by_dive: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    with open(csv_path, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            by_dive[r["dive_id"]].append(r)

    pairs: list[dict[str, Any]] = []
    for did in sorted(by_dive):
        rs = sorted(by_dive[did], key=lambda r: float(r["buzz_start_s"]))
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [
                _pf(a.get("ramp_up_duration_s")), _pf(a.get("plateau_duration_s")),
                _pf(a.get("terminal_duration_s")), _pf(a.get("buzz_duration_s")),
                _pf(a.get("post_buzz_pause_s")), _pf(a.get("buzz_end_s")),
                _pf(b.get("buzz_start_s")), _pf(a.get("avg_depth_m")),
                _pf(a.get("median_click_rate_hz")), _pf(a.get("max_click_rate_hz")),
            ]
            if any(v is None for v in vals):
                continue
            ramp, plat, term, dur, pause, tend, tnext, dep, mr, xr = vals
            if min(ramp, plat, term, dur, pause, mr, xr) <= 0.0:
                continue
            ttnb = tnext - tend
            srch = ttnb - pause
            if ttnb <= 0.0 or srch <= 0.0:
                continue
            dc = dep / 1000.0 - 0.55
            lt = math.log1p(term)
            pairs.append({
                "cluster": a["individual_id"],
                "day": a["individual_id"],
                "dive_id": did,
                "comeback": a.get("comeback_buzz", "").strip().lower() == "true",
                "ttnb": ttnb,
                "depth_m": dep,
                "depth_c": dc,
                "log1p_ramp": math.log1p(ramp),
                "log1p_plat": math.log1p(plat),
                "log1p_term": lt,
                "term_x_dc": lt * dc,
                "log_mrate": math.log(mr),
                "log_xrate": math.log(xr),
                "log_search": math.log(srch),
                "log_pause": math.log(pause),
            })
    return pairs, digest


def load_norway_pairs(ds1: str, ds2: str, ds3: str, verify_hash: bool = True) -> tuple[list[dict[str, Any]], dict[str, str]]:
    digests = {"ds1": sha256_file(ds1), "ds2": sha256_file(ds2), "ds3": sha256_file(ds3)}
    if verify_hash:
        assert digests["ds1"] == SHA_DS1
        assert digests["ds2"] == SHA_DS2
        assert digests["ds3"] == SHA_DS3
    with zipfile.ZipFile(ds1, "r") as zf:
        braw = zf.read("IsojunnoMiller_2018_btab.csv").decode("utf-8-sig")
    b_by_ind: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in csv.DictReader(io.StringIO(braw)):
        if _pf(r.get("sfromtot")) is not None:
            b_by_ind[r["ind"]].append(r)

    clicks: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for zp in (ds2, ds3):
        with zipfile.ZipFile(zp, "r") as zf:
            for fn in sorted(zf.namelist()):
                if not fn.endswith(".mat"):
                    continue
                ind = fn.replace("C_table_", "").replace(".mat", "")
                m = scipy.io.loadmat(io.BytesIO(zf.read(fn)), struct_as_record=False, squeeze_me=True)
                t = np.asarray(m["sfromtot"], dtype=np.float64).ravel()
                pp = np.asarray(m["ppeak"], dtype=np.float64).ravel()
                ok = np.isfinite(t) & np.isfinite(pp)
                t, pp = t[ok], pp[ok]
                ord_i = np.argsort(t, kind="mergesort")
                clicks[ind] = (t[ord_i], pp[ord_i])

    pairs: list[dict[str, Any]] = []
    for ind in sorted(b_by_ind):
        rs = sorted(b_by_ind[ind], key=lambda r: float(r["sfromtot"]))
        ta, pa = clicks[ind]
        dids: list[str] = []
        di = 0
        pe: float | None = None
        for r in rs:
            s, d = float(r["sfromtot"]), float(r["duration"])
            if pe is None or s - pe > 600.0:
                di += 1
            dids.append(f"{ind}_d{di}")
            pe = s + d
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [
                _pf(a.get("duration")), _pf(a.get("pausedurl")), _pf(b.get("IBI")),
                _pf(a.get("depth_mean")), _pf(a.get("odba_rms")), _pf(a.get("vspeed_mean")),
                _pf(a.get("pitch_var")), _pf(a.get("head_var")),
            ]
            if any(v is None for v in vals):
                continue
            dur, pause, ibi_n, dep, odba, vs, pv, hv = vals
            if dur <= 0 or pause < 0 or odba <= 0 or pv < 0 or hv < 0 or ibi_n <= 0:
                continue
            ttnb = pause + ibi_n
            if ttnb <= 0 or ttnb > 600.0:
                continue
            sk = float(a["sfromtot"])
            i0 = int(np.searchsorted(ta, sk - 1e-3, side="left"))
            i1 = int(np.searchsorted(ta, sk + dur + 1e-3, side="right"))
            seg = segment_buzz(ta[i0:i1], pa[i0:i1])
            if seg is None:
                continue
            dc = dep / 1000.0 - 0.55
            lt = math.log1p(seg["term_s"])
            pairs.append({
                "cluster": ind,
                "day": ind[:8],
                "dive_id": dids[k],
                "filt": a.get("filtBool1", "").strip().upper() == "TRUE",
                "depth_m": dep,
                "depth_c": dc,
                "log1p_ramp": math.log1p(seg["ramp_s"]),
                "log1p_plat": math.log1p(seg["plat_s"]),
                "log1p_term": lt,
                "term_x_dc": lt * dc,
                "log_mrate": math.log(seg["med_rate"]),
                "log_xrate": math.log(seg["p90_rate"]),
                "log_odba": math.log(odba),
                "abs_vs": abs(vs),
                "log_pv": math.log(pv + 1e-4),
                "log_hv": math.log(hv + 1e-4),
                "plat_pp": seg["plat_pp"],
                "log_search": math.log(ibi_n),
                "log_pause": math.log(pause) if pause > 0.0 else None,
            })
    return pairs, digests


def _weights(records: list[dict[str, Any]], mode: str) -> np.ndarray:
    if mode == "unweighted":
        return np.ones(len(records), dtype=np.float64)
    key = "cluster" if mode == "cluster_eq" else ("dive_id" if mode == "dive_eq" else "day")
    cnt = collections.Counter(r[key] for r in records)
    return np.array([1.0 / cnt[r[key]] for r in records], dtype=np.float64)


def fit_fe_ols(
    records: list[dict[str, Any]],
    x_cols: list[str],
    y_col: str,
    fe_key: str = "cluster",
    weight_mode: str = "cluster_eq",
    do_loio: bool = True,
    seed: int = SEED,
) -> dict[str, Any]:
    w_all = _weights(records, weight_mode)
    by_fe: dict[str, list[int]] = collections.defaultdict(list)
    for i, r in enumerate(records):
        by_fe[r[fe_key]].append(i)
    X_raw = np.array([[float(r[c]) for c in x_cols] for r in records], dtype=np.float64)
    y_raw = np.array([float(r[y_col]) for r in records], dtype=np.float64)
    p = len(x_cols)

    Gc: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros((p, p), dtype=np.float64))
    hc: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros(p, dtype=np.float64))
    n_rows = 0
    n_fe = 0
    for grp in sorted(by_fe):
        idx = by_fe[grp]
        if len(idx) < 2:
            continue
        w = w_all[idx]
        ws = float(w.sum())
        Xi, yi = X_raw[idx], y_raw[idx]
        X_dm = Xi - (w @ Xi) / ws
        y_dm = yi - float(w @ yi) / ws
        Xw = X_dm * np.sqrt(w)[:, None]
        yw = y_dm * np.sqrt(w)
        cl = records[idx[0]]["cluster"]
        Gc[cl] += Xw.T @ Xw
        hc[cl] += Xw.T @ yw
        n_rows += len(idx)
        n_fe += 1

    cls = sorted(Gc)
    Gt = sum(Gc[g] for g in cls)
    ht = sum(hc[g] for g in cls)
    beta = np.linalg.solve(Gt, ht)

    out: dict[str, Any] = {
        "n_rows": n_rows,
        "n_fe_groups": n_fe,
        "n_clusters": len(cls),
        "fe_key": fe_key,
        "weight_mode": weight_mode,
        "y": y_col,
        "beta": {c: float(beta[j]) for j, c in enumerate(x_cols)},
    }
    if do_loio and len(cls) > 2:
        arr = []
        for g in cls:
            try:
                arr.append(np.linalg.solve(Gt - Gc[g], ht - hc[g]))
            except np.linalg.LinAlgError:
                continue
        mat = np.vstack(arr)
        out["loio_min"] = {c: float(mat[:, j].min()) for j, c in enumerate(x_cols)}
        out["loio_max"] = {c: float(mat[:, j].max()) for j, c in enumerate(x_cols)}

    if len(cls) >= 2:
        Gs = np.stack([Gc[g] for g in cls], axis=0)
        hs = np.stack([hc[g] for g in cls], axis=0)
        ng = len(cls)
        rng = np.random.default_rng(seed)
        draws = np.empty((BOOT_DRAWS, p), dtype=np.float64)
        valid = 0
        for _ in range(BOOT_DRAWS):
            mult = np.bincount(rng.integers(0, ng, size=ng), minlength=ng).astype(np.float64)
            try:
                draws[valid] = np.linalg.solve(
                    np.tensordot(mult, Gs, axes=(0, 0)),
                    np.tensordot(mult, hs, axes=(0, 0)),
                )
                valid += 1
            except np.linalg.LinAlgError:
                continue
        mat = draws[:valid]
        out["ci95"] = {
            c: [float(np.percentile(mat[:, j], 2.5)), float(np.percentile(mat[:, j], 97.5))]
            for j, c in enumerate(x_cols)
        }
        out["boot_valid"] = valid
    return out


def compute_verdicts(
    sz_dive: dict[str, Any],
    no_ind: dict[str, Any],
    sz_pause_dive: dict[str, Any],
    no_pause_ind: dict[str, Any],
) -> dict[str, str]:
    c1 = sz_dive["ci95"]["term_x_dc"]
    if c1[0] > 0.0 and sz_dive["loio_min"]["term_x_dc"] > 0.0:
        d1 = "S590Z_DEPTH_INTERACTION_POS"
    elif c1[1] < 0.0 and sz_dive["loio_max"]["term_x_dc"] < 0.0:
        d1 = "S590Z_DEPTH_INTERACTION_NEG"
    else:
        d1 = "S590Z_DEPTH_INTERACTION_NULL"

    c2 = no_ind["ci95"]["term_x_dc"]
    if c2[0] > 0.0 and no_ind["loio_min"]["term_x_dc"] > 0.0:
        d2 = "NORWAY_DEPTH_INTERACTION_POS"
    elif c2[1] < 0.0 and no_ind["loio_max"]["term_x_dc"] < 0.0:
        d2 = "NORWAY_DEPTH_INTERACTION_NEG"
    else:
        d2 = "NORWAY_DEPTH_INTERACTION_NULL"

    if d1 == "S590Z_DEPTH_INTERACTION_POS" and d2 == "NORWAY_DEPTH_INTERACTION_POS":
        d3 = "CROSS_OCEAN_DEPTH_LAW"
    elif d2 == "NORWAY_DEPTH_INTERACTION_POS":
        d3 = "NORWAY_ONLY_DEPTH_LAW"
    elif d1 == "S590Z_DEPTH_INTERACTION_POS":
        d3 = "DOMINICA_ONLY_DEPTH_LAW"
    else:
        d3 = "DEPTH_LAW_NULL_OR_OPPOSITE"

    def _sig(res: dict[str, Any]) -> int:
        ci = res["ci95"]["term_x_dc"]
        if ci[0] > 0.0:
            return 1
        if ci[1] < 0.0:
            return -1
        return 0

    s_sz, s_no = _sig(sz_pause_dive), _sig(no_pause_ind)
    if s_sz == 1 and s_no == 1:
        d4 = "BOTH_PAUSE_POS"
    elif s_sz == -1 and s_no == -1:
        d4 = "BOTH_PAUSE_NEG"
    elif s_sz != 0 or s_no != 0:
        d4 = "SINGLE_OCEAN_PAUSE_MOD"
    else:
        d4 = "PAUSE_DEPTH_INVARIANT"

    return {"D1": d1, "D2": d2, "D3": d3, "D4": d4}


def run_analysis(s590z_csv: str, ds1: str, ds2: str, ds3: str, verify_hash: bool = True) -> dict[str, Any]:
    sz, sz_sha = load_s590z_pairs(s590z_csv, verify_hash=verify_hash)
    no, no_sha = load_norway_pairs(ds1, ds2, ds3, verify_hash=verify_hash)
    no_ppos = [p for p in no if p["log_pause"] is not None]

    sz_ind = fit_fe_ols(sz, H_COLS, "log_search", "cluster", "cluster_eq")
    sz_dive = fit_fe_ols(sz, H_COLS, "log_search", "dive_id", "cluster_eq")
    sz_p_ind = fit_fe_ols(sz, H_COLS, "log_pause", "cluster", "cluster_eq")
    sz_p_dive = fit_fe_ols(sz, H_COLS, "log_pause", "dive_id", "cluster_eq")

    no_ind = fit_fe_ols(no, H_COLS, "log_search", "cluster", "cluster_eq")
    no_dive = fit_fe_ols(no, H_COLS, "log_search", "dive_id", "cluster_eq")
    no_p_ind = fit_fe_ols(no_ppos, H_COLS, "log_pause", "cluster", "cluster_eq")
    no_p_dive = fit_fe_ols(no_ppos, H_COLS, "log_pause", "dive_id", "cluster_eq")

    verdicts = compute_verdicts(sz_dive, no_ind, sz_p_dive, no_p_ind)

    bins = {
        "<550": lambda d: d < 550.0,
        "550-750": lambda d: 550.0 <= d < 750.0,
        ">=750": lambda d: d >= 750.0,
    }
    sz_strata = {
        bn: fit_fe_ols([p for p in sz if fn(p["depth_m"])], STRATA_COLS, "log_search", "cluster", "cluster_eq", do_loio=False)
        for bn, fn in bins.items()
    }
    no_strata = {
        bn: fit_fe_ols([p for p in no if fn(p["depth_m"])], STRATA_COLS, "log_search", "cluster", "cluster_eq", do_loio=False)
        for bn, fn in bins.items()
    }
    no_strata["<300"] = fit_fe_ols([p for p in no if p["depth_m"] < 300.0], STRATA_COLS, "log_search", "cluster", "cluster_eq", do_loio=False)

    sens = {
        "S590Z": {
            "S_CAP_600": fit_fe_ols([p for p in sz if p["ttnb"] <= 600.0], H_COLS, "log_search", "dive_id", "cluster_eq", do_loio=False),
            "S_NO_COMB": fit_fe_ols([p for p in sz if not p["comeback"]], H_COLS, "log_search", "dive_id", "cluster_eq", do_loio=False),
            "S_UNWEIGHTED": fit_fe_ols(sz, H_COLS, "log_search", "dive_id", "unweighted", do_loio=False),
            "S_DIVE_EQ": fit_fe_ols(sz, H_COLS, "log_search", "dive_id", "dive_eq", do_loio=False),
        },
        "NORWAY": {
            "NO_RICH": fit_fe_ols(no, NO_RICH_COLS, "log_search", "cluster", "cluster_eq", do_loio=False),
            "NO_RICH_PP": fit_fe_ols(no, NO_RICH_PP_COLS, "log_search", "cluster", "cluster_eq", do_loio=False),
            "S_FILT_TRUE": fit_fe_ols([p for p in no if p["filt"]], H_COLS, "log_search", "cluster", "cluster_eq", do_loio=False),
            "S_UNWEIGHTED": fit_fe_ols(no, H_COLS, "log_search", "cluster", "unweighted", do_loio=False),
            "S_DAY_EQ": fit_fe_ols(no, H_COLS, "log_search", "cluster", "day_eq", do_loio=False),
        },
    }

    return {
        "digests": {"s590z": sz_sha, **no_sha},
        "counts": {
            "s590z_pairs": len(sz),
            "s590z_inds": len({p["cluster"] for p in sz}),
            "s590z_dives": len({p["dive_id"] for p in sz}),
            "norway_pairs": len(no),
            "norway_pause_pos": len(no_ppos),
            "norway_deps": len({p["cluster"] for p in no}),
            "norway_days": len({p["day"] for p in no}),
        },
        "verdicts": verdicts,
        "primary": {
            "s590z_search_ind": sz_ind,
            "s590z_search_dive": sz_dive,
            "s590z_pause_ind": sz_p_ind,
            "s590z_pause_dive": sz_p_dive,
            "norway_search_ind": no_ind,
            "norway_search_dive": no_dive,
            "norway_pause_ind": no_p_ind,
            "norway_pause_dive": no_p_dive,
        },
        "strata": {"s590z": sz_strata, "norway": no_strata},
        "sensitivities": sens,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--s590z", default=os.environ.get("S590Z_BUZZ_CSV", ""))
    ap.add_argument("--ds1", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--ds2", default=os.environ.get("S243C_DS2", ""))
    ap.add_argument("--ds3", default=os.environ.get("S243C_DS3", ""))
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()
    if not (args.s590z and args.ds1 and args.ds2 and args.ds3):
        raise SystemExit("Provide --s590z, --ds1, --ds2, --ds3.")
    res = run_analysis(args.s590z, args.ds1, args.ds2, args.ds3, verify_hash=True)
    text = json.dumps(res, indent=2)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
