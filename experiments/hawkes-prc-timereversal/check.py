#!/usr/bin/env python3
"""Independent second implementation for T-2369 (Hawkes & Bipolar PRC time-reversal).

Rebuilt directly from experiments/hawkes-prc-timereversal/plan.md with zero imports
from run.py. Independently verifies SHA-256 digests, deduplication, date normalization,
M0/M1/M2 Forward vs. Reversed LODO gains, and survival-conditioned PRC (phi_0 = 0.25,
0.50, 0.75) on S01 and S19A.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

PIN_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PIN_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTH_MAP = {"מרץ": "03", "מאי": "05"}


def check_sha(path: Path, digest: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != digest:
        raise SystemExit(f"Digest mismatch for {path.name}: {h.hexdigest()} != {digest}")


def norm_date(s: str) -> str:
    p = s.strip().split("-")
    if len(p) == 3 and len(p[0]) == 2 and len(p[2]) == 4:
        return f"{p[2]}-{MONTH_MAP.get(p[1], p[1])}-{p[0]}"
    return s.strip()


def dedup(rows: list[tuple]) -> list[tuple]:
    # Tuple: (date, tag, rec, caller, t, n, icis)
    seen_date: dict[str, list[tuple]] = {}
    out: list[tuple] = []
    for r in rows:
        d, tag, rec, _, t, n, icis = r
        bucket = seen_date.setdefault(d, [])
        is_dup = False
        for o in bucket:
            if o[5] != n:
                continue
            if o[1] == tag and (o[2] != rec or abs(o[4] - t) >= 0.5):
                continue
            if all(abs(x - y) <= 0.002 for x, y in zip(o[6], icis)):
                is_dup = True
                break
        if not is_dup:
            bucket.append(r)
            out.append(r)
    return out


def parse_s19a(path: Path) -> tuple[list[tuple], dict[str, str]]:
    check_sha(path, PIN_S19A)
    rows: list[tuple] = []
    tmap: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = (r.get("Tag") or "").strip()
            dt = norm_date(r.get("Date") or "")
            if tag and dt:
                tmap[tag] = dt
            try:
                n = int(float(r["nClicks"]))
                t = float(r["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if n < 3:
                continue
            caller = (r.get("Whale") or "").strip()
            rec = (r.get("REC") or "").strip()
            if not caller or not rec or not tag or not dt:
                continue
            icis = []
            valid = True
            for j in range(1, n):
                try:
                    g = float(r[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    valid = False
                    break
                if not math.isfinite(g) or g <= 0.0:
                    valid = False
                    break
                icis.append(g)
            if valid:
                rows.append((dt, tag, rec, caller, t, n, tuple(icis)))
    return dedup(rows), tmap


def parse_s01(path: Path, tmap: dict[str, str]) -> list[tuple]:
    check_sha(path, PIN_S01)
    rows: list[tuple] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rec = (r.get("REC") or "").strip()
            tag = rec[:6]
            dt = tmap[tag]
            try:
                n = int(float(r["nClicks"]))
                t = float(r["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if n < 3:
                continue
            caller = (r.get("Whale") or "").strip()
            if not caller or not rec:
                continue
            icis = []
            valid = True
            for j in range(1, n):
                try:
                    g = float(r[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    valid = False
                    break
                if not math.isfinite(g) or g <= 0.0:
                    valid = False
                    break
                icis.append(g)
            if valid:
                rows.append((dt, tag, rec, caller, t, n, tuple(icis)))
    return dedup(rows)


def flip_p(vals: list[float]) -> float:
    d = len(vals)
    obs = abs(sum(vals) / d)
    if obs == 0.0:
        return 1.0
    hits = 0
    for s in itertools.product((-1.0, 1.0), repeat=d):
        if abs(sum(a * b for a, b in zip(s, vals)) / d) >= obs - 1e-15:
            hits += 1
    return hits / (1 << d)


def group_episodes(rows: list[tuple]) -> dict[str, tuple[str, dict[str, np.ndarray]]]:
    tmp: dict[str, list[tuple[str, str, float]]] = {}
    for dt, _, rec, caller, t, _, _ in rows:
        tmp.setdefault(rec, []).append((dt, caller, t))
    eps = {}
    for rec, items in tmp.items():
        dt = items[0][0]
        by_c: dict[str, list[float]] = {}
        for _, c, t in items:
            by_c.setdefault(c, []).append(t)
        if len(by_c) >= 2:
            eps[rec] = (dt, {c: np.sort(np.array(ts, dtype=float)) for c, ts in by_c.items()})
    return eps


def build_design(eps: dict, rev: bool) -> tuple[list[str], np.ndarray, np.ndarray]:
    # Columns: [1, refrac, cad, own_f, own_s, act_b, cos_b, sin_b, cp_fast, prc_cos, prc_sin]
    all_d, all_y, all_X = [], [], []
    dt_bin = 0.25
    for dt, by_c in eps.values():
        ts_all = np.concatenate(list(by_c.values()))
        tmin, tmax = float(ts_all.min()), float(ts_all.max())
        if tmax - tmin < 15.0:
            continue
        ts_map = {c: (np.sort((tmin + tmax) - v) if rev else v) for c, v in by_c.items()}
        grid = np.arange(tmin + 5.0, tmax - 5.0, dt_bin)
        if len(grid) < 10:
            continue
        for c, own in ts_map.items():
            if len(own) < 3:
                continue
            oth = np.sort(np.concatenate([v for o, v in ts_map.items() if o != c]))
            ie = np.searchsorted(own, grid, side="left")
            y = ((ie < len(own)) & (own[np.minimum(ie, len(own) - 1)] < grid + dt_bin)).astype(float)

            i1 = ie - 1
            i0 = i1 - 1
            t1 = own[np.maximum(i1, 0)]
            t0 = own[np.maximum(i0, 0)]
            per = np.clip(t1 - t0, 1.0, 20.0)
            el = np.where(i1 >= 0, grid - t1, 60.0)
            act = ((i0 >= 0) & (el <= 2.0 * per)).astype(float)
            phi = 2.0 * math.pi * (el / per)
            cb = np.where(act > 0.5, np.cos(phi), 0.0)
            sb = np.where(act > 0.5, np.sin(phi), 0.0)

            ref = (el < 1.5).astype(float)
            cad = np.exp(-0.5 * ((np.log(np.clip(el, 0.2, 60.0)) - math.log(3.5)) / 0.6) ** 2)

            do = grid[:, None] - own[None, :]
            mo = (do > 0.0) & (do <= 20.0)
            kof = np.where(mo, np.exp(-np.clip(do, 0.0, 20.0) / 2.0), 0.0).sum(axis=1)
            kos = np.where(mo, np.exp(-np.clip(do, 0.0, 20.0) / 10.0), 0.0).sum(axis=1)

            da = grid[:, None] - oth[None, :]
            ma = (da > 0.0) & (da <= 20.0)
            cpf = np.where(ma, np.exp(-np.clip(da, 0.0, 20.0) / 0.75), 0.0).sum(axis=1)

            X = np.column_stack([np.ones(len(grid)), ref, cad, kof, kos, act, cb, sb, cpf, cpf * cb, cpf * sb])
            all_d.extend([dt] * len(grid))
            all_y.append(y)
            all_X.append(X)
    return all_d, np.concatenate(all_y), np.vstack(all_X)


def pois_ll(Xtr, ytr, Xte, yte) -> float:
    w0 = np.zeros(Xtr.shape[1])
    w0[0] = math.log(max(float(ytr.mean()), 1e-6))

    def obj(w):
        eta = np.clip(Xtr @ w, -12.0, 5.0)
        lam = np.exp(eta)
        val = float(np.sum(lam - ytr * eta) + 0.005 * np.sum(w[1:] ** 2))
        g = Xtr.T @ (lam - ytr)
        g[1:] += 0.01 * w[1:]
        return val, g

    r = minimize(obj, w0, jac=True, method="L-BFGS-B")
    et = np.clip(Xte @ r.x, -12.0, 5.0)
    return float(np.sum(yte * et - np.exp(et)) / math.log(2.0))


def check_corpus(name: str, rows: list[tuple]) -> None:
    eps = group_episodes(rows)
    print(f"=== INDEPENDENT RECOUNT: {name} (surviving calls={len(rows)}, multi-voice eps={len(eps)}) ===")
    res_ll = {}
    for label, rev in (("Fwd", False), ("Rev", True)):
        ds, y, X = build_design(eps, rev)
        d_arr = np.array(ds)
        udates = sorted(set(ds))
        m0_m, m1_m, m2_m = {}, {}, {}
        for d in udates:
            te = d_arr == d
            tr = ~te
            nev = float(y[te].sum())
            if nev < 5:
                continue
            m0_m[d] = pois_ll(X[tr, :8], y[tr], X[te, :8], y[te]) / nev
            m1_m[d] = pois_ll(X[tr, :9], y[tr], X[te, :9], y[te]) / nev
            m2_m[d] = pois_ll(X[tr, :11], y[tr], X[te, :11], y[te]) / nev
        res_ll[label] = (m0_m, m1_m, m2_m)
    dates = sorted(res_ll["Fwd"][0].keys())
    for kname, i_hi, i_lo in (("M1 vs M0", 1, 0), ("M2 vs M1", 2, 1)):
        fv = [res_ll["Fwd"][i_hi][d] - res_ll["Fwd"][i_lo][d] for d in dates]
        rv = [res_ll["Rev"][i_hi][d] - res_ll["Rev"][i_lo][d] for d in dates]
        av = [a - b for a, b in zip(fv, rv)]
        print(
            f"  {kname:10s}: Fwd={np.mean(fv):+.5f} (p={flip_p(fv):.4f}) | "
            f"Rev={np.mean(rv):+.5f} (p={flip_p(rv):.4f}) | "
            f"F-R={np.mean(av):+.5f} (p={flip_p(av):.4f})"
        )

    for phi0 in (0.25, 0.50, 0.75):
        out_r = {}
        for label, rev in (("Fwd", False), ("Rev", True)):
            dmap: dict[str, tuple[list[float], list[float]]] = {}
            ntr = nct = 0
            for dt, by_c in eps.values():
                ts_all = np.concatenate(list(by_c.values()))
                tmin, tmax = float(ts_all.min()), float(ts_all.max())
                ts_map = {c: (np.sort((tmin + tmax) - v) if rev else v) for c, v in by_c.items()}
                for c, own in ts_map.items():
                    if len(own) < 3:
                        continue
                    oth = np.sort(np.concatenate([v for o, v in ts_map.items() if o != c]))
                    for k in range(1, len(own) - 1):
                        tp = own[k] - own[k - 1]
                        tn = own[k + 1] - own[k]
                        if not (1.5 <= tp <= 15.0) or tn > 30.0:
                            continue
                        tl = own[k] + phi0 * tp
                        if own[k + 1] <= tl:
                            continue
                        lo = own[k] + max(0.05, (phi0 - 0.15) * tp)
                        rem = (tn / tp) - phi0
                        pair = dmap.setdefault(dt, ([], []))
                        if np.any((oth >= lo) & (oth < tl)):
                            pair[0].append(float(rem))
                            ntr += 1
                        else:
                            pair[1].append(float(rem))
                            nct += 1
            vals = [float(np.mean(a) - np.mean(b)) for _, (a, b) in sorted(dmap.items()) if a and b]
            out_r[label] = (ntr, nct, len(vals), float(np.mean(vals)), flip_p(vals))
        f = out_r["Fwd"]
        r = out_r["Rev"]
        print(
            f"  surv phi0={phi0:.2f}: Fwd(tr={f[0]},ct={f[1]},d={f[2]})={f[3]:+.4f} (p={f[4]:.4f}) | "
            f"Rev(tr={r[0]},ct={r[1]},d={r[2]})={r[3]:+.4f} (p={r[4]:.4f})"
        )


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent recount for T-2369")
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    args = ap.parse_args()

    s19a_rows, tmap = parse_s19a(args.s19a)
    s01_rows = parse_s01(args.s01, tmap)
    check_corpus("S01", s01_rows)
    check_corpus("S19A", s19a_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
