#!/usr/bin/env python3
"""DSWP 2014-18 3-D inter-buzz path, chord, tortuosity & speed decomposition (S590Z).

Reads ONLY buzz_events.csv, trajectory_index.csv, and data/dswp/trajectories/T*.npz
(all SHA-256 verified where pinned; .npz loaded with allow_pickle=False).
Never deanonymizes D001.. deployment IDs. Implements plan.md verbatim.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from typing import Any

import numpy as np

SHA_BUZZ = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
SHA_TIDX = "441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6"
SHA_T001 = "327df03345db029cf11ace7fdbbb745056be128f96613ee158380bb6630eb75e"
NA_TOKENS = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}
BOOT_DRAWS = 2000
IND_SEED = 20261228

X_COLS = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m", "log_mrate", "log_xrate"]
MOVE_COLS = ["avg_speed_3d_m_s", "avg_vertical_speed_m_s", "avg_roll_speed_deg_s"]
TARGETS = ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pf(val: str | None) -> float | None:
    if val is None or val in NA_TOKENS:
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def segment_metrics(xyz: np.ndarray, i0: int, i1: int, dt_s: float) -> dict[str, float] | None:
    if i0 < 0 or i1 <= i0 or i1 >= xyz.shape[0] or dt_s <= 0.0:
        return None
    seg = xyz[i0 : i1 + 1]
    if not np.all(np.isfinite(seg)):
        return None
    steps = np.linalg.norm(np.diff(seg, axis=0), axis=1)
    path_m = float(np.sum(steps))
    delta = seg[-1] - seg[0]
    chord_m = float(np.linalg.norm(delta))
    if path_m <= 0.0 or chord_m <= 0.0:
        return None
    horiz_m = float(math.hypot(float(delta[0]), float(delta[1])))
    abs_dz_m = float(abs(float(delta[2])))
    return {
        "path_m": path_m,
        "chord_m": chord_m,
        "tortuosity": path_m / chord_m,
        "speed_mps": path_m / dt_s,
        "horiz_m": horiz_m,
        "abs_dz_m": abs_dz_m,
        "log_path": math.log(path_m),
        "log_chord": math.log(chord_m),
        "log_tort": math.log(path_m) - math.log(chord_m),
        "log_speed": math.log(path_m) - math.log(dt_s),
    }


def build_pairs(
    buzz_csv: str,
    tidx_csv: str,
    traj_dir: str,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    with open(tidx_csv, encoding="utf-8") as fh:
        tidx = {r["trajectory_id"]: r for r in csv.DictReader(fh)}
    with open(buzz_csv, encoding="utf-8") as fh:
        raw_rows = list(csv.DictReader(fh))

    by_dive: dict[str, list[dict[str, str]]] = {}
    for r in raw_rows:
        by_dive.setdefault(r["dive_id"], []).append(r)

    rows: list[dict[str, Any]] = []
    skipped_no_traj = 0
    skipped_bad_gap = 0
    skipped_bad_seg = 0
    skipped_bad_pred = 0
    n_tot_pairs = 0

    for did, bl in sorted(by_dive.items()):
        bl_s = sorted(bl, key=lambda x: int(x["buzz_order_in_dive"]))
        tid = bl_s[0]["trajectory_id"]
        npz_path = os.path.join(traj_dir, f"{tid}.npz")
        has_traj = (tid in tidx) and os.path.exists(npz_path)
        xyz = None
        fs = 25.0
        if has_traj:
            fs = float(tidx[tid]["sampling_rate_hz"])
            xyz = np.load(npz_path, allow_pickle=False)["xyz_m"]

        for i in range(len(bl_s) - 1):
            n_tot_pairs += 1
            b0, b1 = bl_s[i], bl_s[i + 1]
            if not has_traj or xyz is None:
                skipped_no_traj += 1
                continue
            pause = pf(b0["post_buzz_pause_s"])
            st0 = pf(b0["buzz_start_s"])
            en0 = pf(b0["buzz_end_s"])
            st1 = pf(b1["buzz_start_s"])
            if None in (pause, st0, en0, st1):
                skipped_bad_gap += 1
                continue
            assert pause is not None and st0 is not None and en0 is not None and st1 is not None
            next_search = st1 - en0 - pause
            ttnb = st1 - en0
            if pause <= 0.0 or next_search <= 0.0 or ttnb <= 0.0:
                skipped_bad_gap += 1
                continue

            ramp = pf(b0["ramp_up_duration_s"])
            plat = pf(b0["plateau_duration_s"])
            term = pf(b0["terminal_duration_s"])
            dep = pf(b0["avg_depth_m"])
            mr = pf(b0["median_click_rate_hz"])
            xr = pf(b0["max_click_rate_hz"])
            if None in (ramp, plat, term, dep, mr, xr):
                skipped_bad_pred += 1
                continue
            assert ramp is not None and plat is not None and term is not None
            assert dep is not None and mr is not None and xr is not None
            if ramp < 0.0 or plat < 0.0 or term < 0.0 or mr <= 0.0 or xr <= 0.0:
                skipped_bad_pred += 1
                continue

            i_end = int(round(en0 * fs))
            i_reg = int(round((en0 + pause) * fs))
            i_next = int(round(st1 * fs))
            sm = segment_metrics(xyz, i_reg, i_next, next_search)
            if sm is None:
                skipped_bad_seg += 1
                continue
            fm = segment_metrics(xyz, i_end, i_next, ttnb)

            is_comb = (b0.get("comeback_buzz") == "True") or (b0.get("reference_comeback") == "True")
            rows.append(
                {
                    "individual_id": b0["individual_id"],
                    "dive_id": did,
                    "is_comeback": is_comb,
                    "log1p_ramp": math.log1p(ramp),
                    "log1p_plat": math.log1p(plat),
                    "log1p_term": math.log1p(term),
                    "depth_m": dep,
                    "log_mrate": math.log(mr),
                    "log_xrate": math.log(xr),
                    "avg_speed_3d_m_s": pf(b0.get("avg_speed_3d_m_s")),
                    "avg_vertical_speed_m_s": pf(b0.get("avg_vertical_speed_m_s")),
                    "avg_roll_speed_deg_s": pf(b0.get("avg_roll_speed_deg_s")),
                    "pause_s": pause,
                    "next_search_s": next_search,
                    "ttnb_s": ttnb,
                    "log_next_search": math.log(next_search),
                    "log_ttnb": math.log(ttnb),
                    "path_m": sm["path_m"],
                    "chord_m": sm["chord_m"],
                    "tortuosity": sm["tortuosity"],
                    "speed_mps": sm["speed_mps"],
                    "horiz_m": sm["horiz_m"],
                    "abs_dz_m": sm["abs_dz_m"],
                    "log_path": sm["log_path"],
                    "log_chord": sm["log_chord"],
                    "log_tort": sm["log_tort"],
                    "log_speed": sm["log_speed"],
                    "log_horiz": math.log(sm["horiz_m"]) if sm["horiz_m"] > 0.0 else None,
                    "log_abs_dz": math.log(sm["abs_dz_m"]) if sm["abs_dz_m"] > 0.0 else None,
                    "full_ok": fm is not None,
                    "full_log_path": fm["log_path"] if fm is not None else None,
                    "full_log_chord": fm["log_chord"] if fm is not None else None,
                    "full_log_tort": fm["log_tort"] if fm is not None else None,
                    "full_log_speed": fm["log_speed"] if fm is not None else None,
                }
            )

    counts = {
        "raw_buzz_rows": len(raw_rows),
        "raw_pairs": n_tot_pairs,
        "skipped_no_traj": skipped_no_traj,
        "skipped_bad_gap": skipped_bad_gap,
        "skipped_bad_pred": skipped_bad_pred,
        "skipped_bad_seg": skipped_bad_seg,
        "valid_pairs": len(rows),
        "n_individuals": len({r["individual_id"] for r in rows}),
        "n_dives": len({r["dive_id"] for r in rows}),
        "n_cap_600": sum(1 for r in rows if r["ttnb_s"] <= 600.0),
        "n_no_comb": sum(1 for r in rows if not r["is_comeback"]),
        "n_full_ok": sum(1 for r in rows if r["full_ok"]),
        "n_log_horiz": sum(1 for r in rows if r["log_horiz"] is not None),
        "n_log_abs_dz": sum(1 for r in rows if r["log_abs_dz"] is not None),
        "n_move_ok": sum(1 for r in rows if all(r[c] is not None for c in MOVE_COLS)),
    }
    return rows, counts


def demean_groups(X: np.ndarray, y: np.ndarray, w: np.ndarray, groups: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    Xc = X.copy()
    yc = y.copy()
    for g in np.unique(groups):
        idx = groups == g
        wg = w[idx]
        ws = float(np.sum(wg))
        if ws <= 0.0:
            continue
        Xc[idx] -= np.sum(Xc[idx] * wg[:, None], axis=0) / ws
        yc[idx] -= float(np.sum(yc[idx] * wg)) / ws
    return Xc, yc


def solve_normal_scaled(XtX: np.ndarray, Xty: np.ndarray) -> np.ndarray | None:
    d = np.sqrt(np.maximum(np.diag(XtX), 0.0))
    if np.any(d <= 0.0):
        return None
    inv_d = 1.0 / d
    A = XtX * np.outer(inv_d, inv_d)
    b = Xty * inv_d
    try:
        sol = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        sol, _, rank, _ = np.linalg.lstsq(A, b, rcond=None)
        if rank < A.shape[0]:
            return None
    out = sol * inv_d
    return out if np.all(np.isfinite(out)) else None


def fit_wls_direct(X: np.ndarray, y: np.ndarray, w: np.ndarray, groups: np.ndarray) -> np.ndarray | None:
    Xc, yc = demean_groups(X, y, w, groups)
    sw = np.sqrt(w)
    Xw = Xc * sw[:, None]
    yw = yc * sw
    if np.linalg.matrix_rank(Xw) < X.shape[1]:
        return None
    beta, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    return beta


def summarize_model(
    rows: list[dict[str, Any]],
    x_cols: list[str],
    y_col: str,
    fe_mode: str = "dive",
    weight_mode: str = "ind_eq",
    boot_draws: int = BOOT_DRAWS,
    seed: int = IND_SEED,
) -> dict[str, Any]:
    """Exact fast cluster bootstrap using precomputed per-individual normal equations."""
    n = len(rows)
    inds = sorted({r["individual_id"] for r in rows})
    dives = sorted({r["dive_id"] for r in rows})
    imap = {u: i for i, u in enumerate(inds)}
    dmap = {d: i for i, d in enumerate(dives)}
    u_arr = np.array([imap[r["individual_id"]] for r in rows], dtype=np.int64)
    d_arr = np.array([dmap[r["dive_id"]] for r in rows], dtype=np.int64)
    n_inds = len(inds)
    n_dives = len(dives)

    if weight_mode == "ind_eq":
        uc = {u: sum(1 for r in rows if r["individual_id"] == u) for u in inds}
        w = np.array([1.0 / uc[r["individual_id"]] for r in rows], dtype=np.float64)
    elif weight_mode == "dive_eq":
        dc = {d: sum(1 for r in rows if r["dive_id"] == d) for d in dives}
        w = np.array([1.0 / dc[r["dive_id"]] for r in rows], dtype=np.float64)
    else:
        w = np.ones(n, dtype=np.float64)

    X = np.array([[float(r[c]) for c in x_cols] for r in rows], dtype=np.float64)
    y = np.array([float(r[y_col]) for r in rows], dtype=np.float64)
    g_arr = d_arr if fe_mode == "dive" else u_arr

    # Since dive_id is strictly nested inside individual_id, demeaning inside each group
    # depends ONLY on rows within that individual_id.
    Xc, yc = demean_groups(X, y, w, g_arr)
    p = X.shape[1]
    xtx_u = np.zeros((n_inds, p, p), dtype=np.float64)
    xty_u = np.zeros((n_inds, p), dtype=np.float64)
    for ui in range(n_inds):
        m = u_arr == ui
        Xwu = Xc[m] * w[m, None]
        xtx_u[ui] = Xwu.T @ Xc[m]
        xty_u[ui] = Xwu.T @ yc[m]

    xtx_all = np.sum(xtx_u, axis=0)
    xty_all = np.sum(xty_u, axis=0)
    point = solve_normal_scaled(xtx_all, xty_all)
    if point is None:
        return {"n": n, "n_inds": n_inds, "n_dives": n_dives, "ok": False}

    resid = yc - Xc @ point
    sst = float(np.sum(w * yc ** 2))
    sse = float(np.sum(w * resid ** 2))
    r2 = 1.0 - sse / sst if sst > 0.0 else float("nan")

    rng = np.random.default_rng(seed)
    draws: list[np.ndarray] = []
    if boot_draws > 0 and n_inds >= 2:
        for _ in range(boot_draws):
            counts = np.bincount(rng.integers(0, n_inds, size=n_inds), minlength=n_inds).astype(np.float64)
            A = np.tensordot(counts, xtx_u, axes=(0, 0))
            b = np.tensordot(counts, xty_u, axes=(0, 0))
            sol = solve_normal_scaled(A, b)
            if sol is not None:
                draws.append(sol)

    loio_list: list[np.ndarray] = []
    if n_inds >= 2:
        for ui in range(n_inds):
            sol = solve_normal_scaled(xtx_all - xtx_u[ui], xty_all - xty_u[ui])
            if sol is not None:
                loio_list.append(sol)

    arr_b = np.vstack(draws) if draws else None
    arr_l = np.vstack(loio_list) if loio_list else None

    coefs: dict[str, Any] = {}
    for j, c in enumerate(x_cols):
        entry: dict[str, Any] = {"beta": float(point[j])}
        if arr_b is not None:
            entry["ci_lo"] = float(np.percentile(arr_b[:, j], 2.5))
            entry["ci_hi"] = float(np.percentile(arr_b[:, j], 97.5))
            entry["n_boot"] = int(arr_b.shape[0])
        if arr_l is not None:
            entry["loio_min"] = float(np.min(arr_l[:, j]))
            entry["loio_max"] = float(np.max(arr_l[:, j]))
            entry["n_loio"] = int(arr_l.shape[0])
        coefs[c] = entry

    return {
        "n": n,
        "n_inds": n_inds,
        "n_dives": n_dives,
        "fe_mode": fe_mode,
        "weight_mode": weight_mode,
        "r2": r2,
        "ok": True,
        "coefs": coefs,
    }


def compute_verdicts(primary: dict[str, Any]) -> dict[str, Any]:
    ds = primary["log_next_search"]["coefs"]["depth_m"]
    dp = primary["log_path"]["coefs"]["depth_m"]
    dc = primary["log_chord"]["coefs"]["depth_m"]
    dt = primary["log_tort"]["coefs"]["depth_m"]
    dv = primary["log_speed"]["coefs"]["depth_m"]

    depth_dist_share = dp["beta"] / ds["beta"] if ds["beta"] != 0.0 else float("nan")
    depth_speed_share = (-dv["beta"]) / ds["beta"] if ds["beta"] != 0.0 else float("nan")
    if dp["ci_hi"] < 0.0 and depth_dist_share > 0.50:
        p1 = "DISTANCE_DOMINATES_REPLICATED"
    elif dv["ci_lo"] > 0.0 and depth_speed_share > 0.50:
        p1 = "SPEED_DOMINATES"
    else:
        p1 = "MIXED_OR_NULL"

    if dc["ci_hi"] < 0.0 and abs(dc["beta"]) > abs(dt["beta"]):
        p2 = "CLOSER_SPACING"
    elif dt["ci_hi"] < 0.0 and abs(dt["beta"]) > abs(dc["beta"]):
        p2 = "STRAIGHTER_PATH"
    else:
        p2 = "SPACING_MIXED_OR_NULL"

    ps = primary["log_next_search"]["coefs"]["log1p_plat"]
    pp = primary["log_path"]["coefs"]["log1p_plat"]
    pv = primary["log_speed"]["coefs"]["log1p_plat"]
    plat_dist_share = pp["beta"] / ps["beta"] if ps["beta"] != 0.0 else float("nan")
    plat_speed_share = (-pv["beta"]) / ps["beta"] if ps["beta"] != 0.0 else float("nan")
    if pp["ci_lo"] > 0.0 and plat_dist_share > 0.50:
        p3 = "PLAT_LONGER_DISTANCE"
    elif pv["ci_hi"] < 0.0 and plat_speed_share > 0.50:
        p3 = "PLAT_SLOWER_SPEED"
    else:
        p3 = "PLAT_MIXED_OR_NULL"

    return {
        "P1_depth_mechanism": p1,
        "P2_spacing_vs_straightness": p2,
        "P3_plat_mechanism": p3,
        "shares": {
            "depth_distance_share": float(depth_dist_share),
            "depth_speed_share": float(depth_speed_share),
            "plat_distance_share": float(plat_dist_share),
            "plat_speed_share": float(plat_speed_share),
        },
    }


def descriptives(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k in ["next_search_s", "path_m", "chord_m", "tortuosity", "speed_mps", "horiz_m", "abs_dz_m", "depth_m"]:
        vals = np.array([float(r[k]) for r in rows], dtype=np.float64)
        out[k] = {
            "min": float(np.min(vals)),
            "p10": float(np.percentile(vals, 10)),
            "med": float(np.median(vals)),
            "p90": float(np.percentile(vals, 90)),
            "max": float(np.max(vals)),
        }
    return out


def run_analysis(
    buzz_csv: str,
    tidx_csv: str,
    traj_dir: str,
    verify_hash: bool = True,
    boot_draws: int = BOOT_DRAWS,
) -> dict[str, Any]:
    digests = {
        "buzz_events_csv": sha256_file(buzz_csv),
        "trajectory_index_csv": sha256_file(tidx_csv),
        "T001_npz": sha256_file(os.path.join(traj_dir, "T001.npz")),
    }
    if verify_hash:
        assert digests["buzz_events_csv"] == SHA_BUZZ, f"buzz sha mismatch: {digests['buzz_events_csv']}"
        assert digests["trajectory_index_csv"] == SHA_TIDX, f"tidx sha mismatch: {digests['trajectory_index_csv']}"
        assert digests["T001_npz"] == SHA_T001, f"T001 sha mismatch: {digests['T001_npz']}"

    rows, counts = build_pairs(buzz_csv, tidx_csv, traj_dir)
    primary = {t: summarize_model(rows, X_COLS, t, fe_mode="dive", weight_mode="ind_eq", boot_draws=boot_draws) for t in TARGETS}

    # Check exact additive identities across all predictors
    max_id_err = 0.0
    for c in X_COLS:
        bs = primary["log_next_search"]["coefs"][c]["beta"]
        bp = primary["log_path"]["coefs"][c]["beta"]
        bc = primary["log_chord"]["coefs"][c]["beta"]
        bt = primary["log_tort"]["coefs"][c]["beta"]
        bv = primary["log_speed"]["coefs"][c]["beta"]
        max_id_err = max(max_id_err, abs(bs - (bp - bv)), abs(bp - (bc + bt)))

    verdicts = compute_verdicts(primary)

    # P4 descriptive horizontal vs vertical displacement
    rows_h = [r for r in rows if r["log_horiz"] is not None]
    rows_z = [r for r in rows if r["log_abs_dz"] is not None]
    p4_extra = {
        "log_horiz": summarize_model(rows_h, X_COLS, "log_horiz", fe_mode="dive", weight_mode="ind_eq", boot_draws=boot_draws),
        "log_abs_dz": summarize_model(rows_z, X_COLS, "log_abs_dz", fe_mode="dive", weight_mode="ind_eq", boot_draws=boot_draws),
    }

    rows_600 = [r for r in rows if r["ttnb_s"] <= 600.0]
    rows_nc = [r for r in rows if not r["is_comeback"]]
    rows_full = [r for r in rows if r["full_ok"]]
    rows_mv = [r for r in rows if all(r[c] is not None for c in MOVE_COLS)]

    sens: dict[str, Any] = {}
    for label, sub, cols, fe, wt, tgts in [
        ("IND_FE", rows, X_COLS, "ind", "ind_eq", ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]),
        ("S_UNWEIGHTED", rows, X_COLS, "dive", "unweighted", ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]),
        ("S_DIVE_EQ", rows, X_COLS, "dive", "dive_eq", ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]),
        ("S_CAP_600", rows_600, X_COLS, "dive", "ind_eq", ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]),
        ("S_NO_COMB", rows_nc, X_COLS, "dive", "ind_eq", ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]),
        ("S_MOVE_CTRL", rows_mv, X_COLS + MOVE_COLS, "dive", "ind_eq", ["log_next_search", "log_path", "log_chord", "log_tort", "log_speed"]),
        ("S_FULL_INTERVAL", rows_full, X_COLS, "dive", "ind_eq", ["log_ttnb", "full_log_path", "full_log_chord", "full_log_tort", "full_log_speed"]),
    ]:
        sens[label] = {t: summarize_model(sub, cols, t, fe_mode=fe, weight_mode=wt, boot_draws=boot_draws) for t in tgts}

    return {
        "meta": {
            "source_id": "S590Z",
            "cohort": "DSWP 2014-2018 trajectories",
            "pinned_commit": "8ae26d84773c1748a65d23e0a3a6799161f6f79e",
            "sha256": digests,
            "boot_draws": boot_draws,
            "ind_seed": IND_SEED,
            "max_additive_identity_error": float(max_id_err),
        },
        "counts": counts,
        "descriptives": descriptives(rows),
        "verdicts": verdicts,
        "primary": primary,
        "p4_displacement": p4_extra,
        "sensitivities": sens,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz-csv", required=True)
    ap.add_argument("--tidx-csv", required=True)
    ap.add_argument("--traj-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    res = run_analysis(args.buzz_csv, args.tidx_csv, args.traj_dir, verify_hash=True, boot_draws=BOOT_DRAWS)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2)
        fh.write("\n")

    c = res["counts"]
    print(f"VALID={c['valid_pairs']} ({c['n_individuals']}i/{c['n_dives']}d) MAX_ID_ERR={res['meta']['max_additive_identity_error']:.3e}")
    print(f"VERDICTS: {res['verdicts']}")
    for col in ["depth_m", "log1p_plat", "log1p_ramp", "log1p_term"]:
        print(f"  [{col}]")
        for t in TARGETS:
            e = res["primary"][t]["coefs"][col]
            print(f"    {t:16s}: {e['beta']:+.6f} [{e['ci_lo']:+.6f}, {e['ci_hi']:+.6f}] LOIO [{e['loio_min']:+.6f}, {e['loio_max']:+.6f}]")


if __name__ == "__main__":
    main()
