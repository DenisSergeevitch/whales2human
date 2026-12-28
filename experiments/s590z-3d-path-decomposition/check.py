#!/usr/bin/env python3
"""Zero-import independent verifier for DSWP 2014-18 3-D path decomposition."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys

import numpy as np

EXP_BUZZ = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
EXP_TIDX = "441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6"
EXP_T001 = "327df03345db029cf11ace7fdbbb745056be128f96613ee158380bb6630eb75e"


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def pf(s: str) -> float | None:
    if s in ("", "NA", "NaN", "nan", "Inf", "-Inf"):
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def fe_wls(X: np.ndarray, y: np.ndarray, w: np.ndarray, g: np.ndarray) -> np.ndarray:
    Xc = X.copy()
    yc = y.copy()
    for gi in np.unique(g):
        m = g == gi
        wg = w[m]
        ws = float(np.sum(wg))
        Xc[m] -= np.sum(Xc[m] * wg[:, None], axis=0) / ws
        yc[m] -= float(np.sum(yc[m] * wg)) / ws
    sw = np.sqrt(w)
    b, _, _, _ = np.linalg.lstsq(Xc * sw[:, None], yc * sw, rcond=None)
    return b


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz-csv", required=True)
    ap.add_argument("--tidx-csv", required=True)
    ap.add_argument("--traj-dir", required=True)
    ap.add_argument("--results", required=True)
    args = ap.parse_args()

    assert sha256_of(args.buzz_csv) == EXP_BUZZ
    assert sha256_of(args.tidx_csv) == EXP_TIDX
    assert sha256_of(os.path.join(args.traj_dir, "T001.npz")) == EXP_T001
    res = json.load(open(args.results, encoding="utf-8"))

    tidx = {r["trajectory_id"]: r for r in csv.DictReader(open(args.tidx_csv, encoding="utf-8"))}
    by_d: dict[str, list[dict[str, str]]] = {}
    for r in csv.DictReader(open(args.buzz_csv, encoding="utf-8")):
        by_d.setdefault(r["dive_id"], []).append(r)

    recs = []
    for did, bl in sorted(by_d.items()):
        bl = sorted(bl, key=lambda x: int(x["buzz_order_in_dive"]))
        tid = bl[0]["trajectory_id"]
        tp = os.path.join(args.traj_dir, f"{tid}.npz")
        if tid not in tidx or not os.path.exists(tp):
            continue
        fs = float(tidx[tid]["sampling_rate_hz"])
        xyz = np.load(tp, allow_pickle=False)["xyz_m"]
        for i in range(len(bl) - 1):
            b0, b1 = bl[i], bl[i + 1]
            pause, en0, st1 = pf(b0["post_buzz_pause_s"]), pf(b0["buzz_end_s"]), pf(b1["buzz_start_s"])
            ramp, plat, term = pf(b0["ramp_up_duration_s"]), pf(b0["plateau_duration_s"]), pf(b0["terminal_duration_s"])
            dep, mr, xr = pf(b0["avg_depth_m"]), pf(b0["median_click_rate_hz"]), pf(b0["max_click_rate_hz"])
            if None in (pause, en0, st1, ramp, plat, term, dep, mr, xr):
                continue
            assert pause is not None and en0 is not None and st1 is not None
            assert ramp is not None and plat is not None and term is not None
            assert dep is not None and mr is not None and xr is not None
            if ramp < 0 or plat < 0 or term < 0 or mr <= 0 or xr <= 0:
                continue
            srch = st1 - en0 - pause
            if pause <= 0 or srch <= 0:
                continue
            i0, i1 = int(round((en0 + pause) * fs)), int(round(st1 * fs))
            seg = xyz[i0 : i1 + 1]
            path_m = float(np.sum(np.linalg.norm(np.diff(seg, axis=0), axis=1)))
            chord_m = float(np.linalg.norm(seg[-1] - seg[0]))
            recs.append((
                b0["individual_id"], did,
                math.log1p(ramp),
                math.log1p(plat),
                math.log1p(term),
                dep,
                math.log(mr),
                math.log(xr),
                math.log(srch),
                math.log(path_m),
                math.log(chord_m),
                math.log(path_m) - math.log(chord_m),
                math.log(path_m) - math.log(srch),
            ))

    cnt: dict[str, int] = {}
    for r in recs:
        cnt[r[0]] = cnt.get(r[0], 0) + 1
    w = np.array([1.0 / cnt[r[0]] for r in recs], dtype=np.float64)
    dmap = {d: i for i, d in enumerate(sorted({r[1] for r in recs}))}
    g = np.array([dmap[r[1]] for r in recs], dtype=np.int64)
    X = np.array([[r[2], r[3], r[4], r[5], r[6], r[7]] for r in recs], dtype=np.float64)

    bs = fe_wls(X, np.array([r[8] for r in recs]), w, g)
    bp = fe_wls(X, np.array([r[9] for r in recs]), w, g)
    bc = fe_wls(X, np.array([r[10] for r in recs]), w, g)
    bt = fe_wls(X, np.array([r[11] for r in recs]), w, g)
    bv = fe_wls(X, np.array([r[12] for r in recs]), w, g)

    checks = [
        ("n_pairs", float(len(recs)), float(res["counts"]["valid_pairs"])),
        ("n_dives", float(len(dmap)), float(res["counts"]["n_dives"])),
        ("depth_search", float(bs[3]), float(res["primary"]["log_next_search"]["coefs"]["depth_m"]["beta"])),
        ("depth_path", float(bp[3]), float(res["primary"]["log_path"]["coefs"]["depth_m"]["beta"])),
        ("depth_chord", float(bc[3]), float(res["primary"]["log_chord"]["coefs"]["depth_m"]["beta"])),
        ("depth_tort", float(bt[3]), float(res["primary"]["log_tort"]["coefs"]["depth_m"]["beta"])),
        ("depth_speed", float(bv[3]), float(res["primary"]["log_speed"]["coefs"]["depth_m"]["beta"])),
        ("plat_search", float(bs[1]), float(res["primary"]["log_next_search"]["coefs"]["log1p_plat"]["beta"])),
        ("plat_path", float(bp[1]), float(res["primary"]["log_path"]["coefs"]["log1p_plat"]["beta"])),
        ("ramp_path", float(bp[0]), float(res["primary"]["log_path"]["coefs"]["log1p_ramp"]["beta"])),
    ]

    max_diff = 0.0
    for name, got, want in checks:
        d = abs(got - want)
        max_diff = max(max_diff, d)
        ok = d < 1e-12
        print(f"[{'OK' if ok else 'FAIL'}] {name:16s} got={got:+.12f} want={want:+.12f} diff={d:.3e}")
        if not ok:
            sys.exit(1)
    print(f"CHECK {len(checks)}/{len(checks)} MAX ABS DIFF: {max_diff:.3e}")


if __name__ == "__main__":
    main()
