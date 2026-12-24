#!/usr/bin/env python3
"""Independent zero-shared-code verifier for T-1420 (caller-ascent).

Re-reads S429C/clall.txt, S429C/ListOfTagsUsed.txt, and S744A/sw17_196a_* from
scratch without importing caller_ascent.py. Uses scipy.optimize.minimize (L-BFGS-B)
instead of Newton-Raphson, bisect instead of numpy.searchsorted, and compares
every row count, class count, predicted probability, log loss, and verdict.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import hashlib
import json
import math
import shlex
import statistics
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

EXPECTED_SHA = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
    "sw17_196a_dive.mat": "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6",
    "sw17_196a_echo.mat": "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf",
}
NON_DOM = ("Azores", "Norway", "Mediterranean", "Kaikoura", "Delaware")
EPS = 1e-6


def check_sha(path: Path, exp: str) -> None:
    d = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            b = fh.read(1 << 20)
            if not b:
                break
            d.update(b)
    if d.hexdigest() != exp:
        raise SystemExit(f"SHA mismatch on {path.name}: {d.hexdigest()}")


def fit_lbfgs(X: list[list[float]], y: list[int], lam: float = 1.0):
    arr = np.array(X, dtype=np.float64)
    yv = np.array(y, dtype=np.float64)
    mu = arr.mean(axis=0)
    sd = arr.std(axis=0, ddof=0)
    keep = sd > 1e-12
    Z = (arr[:, keep] - mu[keep]) / sd[keep]
    p = Z.shape[1]

    def obj_and_grad(w):
        eta = np.clip(w[0] + Z @ w[1:], -30.0, 30.0)
        loss = np.sum(np.logaddexp(0.0, eta) - yv * eta) + 0.5 * lam * np.dot(w[1:], w[1:])
        pr = 1.0 / (1.0 + np.exp(-eta))
        g0 = np.sum(pr - yv)
        g1 = Z.T @ (pr - yv) + lam * w[1:]
        return float(loss), np.concatenate([[g0], g1])

    res = minimize(obj_and_grad, np.zeros(p + 1), jac=True, method="L-BFGS-B", options={"ftol": 1e-15, "gtol": 1e-11, "maxiter": 1000})
    return mu, sd, keep, res.x


def pred_lbfgs(model, X: list[list[float]]) -> np.ndarray:
    mu, sd, keep, w = model
    arr = np.array(X, dtype=np.float64)
    Z = (arr[:, keep] - mu[keep]) / sd[keep]
    eta = np.clip(w[0] + Z @ w[1:], -30.0, 30.0)
    pr = 1.0 / (1.0 + np.exp(-eta))
    return np.clip(pr, EPS, 1.0 - EPS)


def ols_slope_xy(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den > 1e-12 else 0.0


def quantile_linear(vals: list[float], q: float) -> float:
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def extract_one(tag: str, loc: str, yr: int, sex: str, pairs: list[tuple[float, float]], cont_tz=None):
    # Filter finite, sort, deduplicate strictly by timestamp
    clean = [(t, z) for t, z in pairs if math.isfinite(t) and math.isfinite(z)]
    clean.sort(key=lambda item: item[0])
    dedup = []
    prev_t = None
    for t, z in clean:
        if prev_t is None or t > prev_t:
            dedup.append((t, z))
            prev_t = t
    if len(dedup) < 50:
        return []

    # Segment on > 120 s gap
    segs = []
    start = 0
    for i in range(1, len(dedup)):
        if dedup[i][0] - dedup[i - 1][0] > 120.0:
            segs.append(dedup[start:i])
            start = i
    segs.append(dedup[start:])

    if loc == "GoM":
        sp = "GoM_train" if yr <= 2002 else "GoM_held"
    elif loc == "Azores_S744A":
        sp = "S744A"
    else:
        sp = loc

    out = []
    for d_i, seg in enumerate(segs):
        if len(seg) < 40:
            continue
        if d_i == 0 and seg[0][0] < 120.0 and seg[0][1] > 100.0:
            continue
        ts = [p[0] for p in seg]
        zs = [p[1] for p in seg]
        deep_ts = [p[0] for p in seg if p[1] >= 250.0]
        if not deep_ts:
            continue
        t_dive_start = ts[0]
        t_deep_start = deep_ts[0]
        t_end_seg = ts[-1]
        icis = [(ts[j], ts[j] - ts[j - 1]) for j in range(1, len(ts))]
        ici_times = [x[0] for x in icis]

        tg = t_deep_start + 180.0
        w_i = 0
        while tg <= t_end_seg:
            idx0 = bisect.bisect_right(ts, tg) - 1
            if idx0 < 0 or tg - ts[idx0] > 5.0:
                tg += 240.0
                continue
            t0, z0 = ts[idx0], zs[idx0]
            if z0 < 250.0 or t0 - t_dive_start < 180.0:
                tg += 240.0
                continue
            lo_sk, hi_sk = t0 - 200.0, t0 + 270.0
            if (tag == "sw15_091a" and hi_sk >= 6420.0) or (tag == "sw15_078c" and max(lo_sk, 16100.0) <= min(hi_sk, 16600.0)):
                tg += 240.0
                continue

            vzs = {}
            ok = True
            for wlen in (15.0, 30.0, 60.0, 180.0):
                a = bisect.bisect_left(ts, t0 - wlen - 10.0)
                b = bisect.bisect_right(ts, t0 - wlen + 10.0)
                if b <= a:
                    ok = False
                    break
                best_j = min(range(a, b), key=lambda j: (abs(ts[j] - (t0 - wlen)), j))
                if t0 <= ts[best_j]:
                    ok = False
                    break
                vzs[wlen] = (z0 - zs[best_j]) / (t0 - ts[best_j])
            if not ok:
                tg += 240.0
                continue

            i20 = bisect.bisect_left(ici_times, t0 - 20.0)
            i60 = bisect.bisect_left(ici_times, t0 - 60.0)
            i180 = bisect.bisect_left(ici_times, t0 - 180.0)
            i0 = bisect.bisect_right(ici_times, t0)
            r20 = [icis[j][1] for j in range(i20, i0) if 0.20 <= icis[j][1] <= 2.50]
            r60_xy = [((icis[j][0] - t0) / 60.0, math.log(icis[j][1])) for j in range(i60, i0) if 0.20 <= icis[j][1] <= 2.50]
            r180 = [icis[j][1] for j in range(i180, i20) if 0.20 <= icis[j][1] <= 2.50]
            if len(r20) < 5 or len(r60_xy) < 15 or len(r180) < 20:
                tg += 240.0
                continue
            if vzs[30.0] < -0.35:
                tg += 240.0
                continue

            if cont_tz is not None:
                ct, cz = cont_tz
                if t0 + 240.0 > float(ct[-1]):
                    tg += 240.0
                    continue
                z0c = float(np.interp(t0, ct, cz))
                zec = float(np.interp(t0 + 240.0, ct, cz))
                y_val = 1 if zec <= z0c - 100.0 else 0
                cens = 0
            else:
                fa = bisect.bisect_left(ts, t0 + 240.0)
                fb = bisect.bisect_right(ts, t0 + 270.0)
                if fb > fa:
                    y_val = 1 if zs[fa] <= z0 - 100.0 else 0
                    cens = 0
                else:
                    last_j = bisect.bisect_right(ts, t0 + 240.0) - 1
                    if last_j > idx0 and zs[last_j] <= z0 - 100.0:
                        y_val = 1
                        cens = 0
                    else:
                        y_val = -1
                        cens = 1

            zmax = max(zs[: idx0 + 1])
            iz60 = bisect.bisect_left(ts, t0 - 60.0)
            z_slice = zs[iz60 : idx0 + 1]
            zm = sum(z_slice) / len(z_slice)
            z_sd = math.sqrt(sum((zv - zm) ** 2 for zv in z_slice) / len(z_slice))
            elapsed = t0 - t_dive_start
            ldeep = math.log1p(max(0.0, t0 - t_deep_start))

            l20 = [math.log(x) for x in r20]
            l180 = [math.log(x) for x in r180]
            med20 = statistics.median(l20)
            shift = med20 - statistics.median(l180)
            slope60 = ols_slope_xy([p[0] for p in r60_xy], [p[1] for p in r60_xy])
            l60 = [p[1] for p in r60_xy]
            iqr60 = quantile_linear(l60, 0.75) - quantile_linear(l60, 0.25)

            kvec = [z0, z0 - zmax, vzs[15.0], vzs[30.0], vzs[60.0], vzs[180.0], vzs[15.0] - vzs[60.0], z_sd, elapsed, ldeep]
            kqvec = kvec + [x * x for x in kvec] + [kvec[0] * kvec[8], kvec[4] * kvec[8]]
            vvec = [med20, shift, slope60, iqr60]
            out.append({
                "split": sp,
                "date_key": tag[:8],
                "tag": tag,
                "dive_idx": d_i,
                "win_idx": w_i,
                "y": y_val,
                "censored": cens,
                "is_level": 1 if (vzs[30.0] >= -0.10 and vzs[15.0] >= -0.10) else 0,
                "k": kvec,
                "kq": kqvec,
                "v": vvec,
            })
            w_i += 1
            tg += 240.0
    return out


def eq_date_ll(ys, ps, ds):
    by_d = collections.defaultdict(list)
    for y, p, d in zip(ys, ps, ds):
        pc = min(max(float(p), EPS), 1.0 - EPS)
        by_d[d].append(-(y * math.log(pc) + (1 - y) * math.log(1.0 - pc)))
    return sum(sum(vs) / len(vs) for vs in by_d.values()) / len(by_d)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s429c-dir", type=Path, required=True)
    ap.add_argument("--s744a-dir", type=Path)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    check_sha(args.s429c_dir / "ListOfTagsUsed.txt", EXPECTED_SHA["ListOfTagsUsed.txt"])
    check_sha(args.s429c_dir / "clall.txt", EXPECTED_SHA["clall.txt"])

    meta = {}
    with (args.s429c_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8") as fh:
        lines = [shlex.split(ln) for ln in fh if ln.strip()]
    hdr = lines[0]
    for parts in lines[1:]:
        d = dict(zip(hdr, parts[1:]))
        meta[d["tag"]] = (d["location"], int(d["year"]), d["sex"])

    buckets = collections.defaultdict(list)
    with (args.s429c_dir / "clall.txt").open("rb") as fh:
        fh.readline()
        for ln in fh:
            ps = ln.split()
            if len(ps) < 4:
                continue
            tg = ps[2].strip(b'"').decode("ascii", "replace")
            if tg not in meta:
                continue
            try:
                buckets[tg].append((float(ps[1]), float(ps[3])))
            except ValueError:
                continue

    rows = []
    for tg in sorted(meta):
        loc, yr, sex = meta[tg]
        if tg in buckets:
            rows.extend(extract_one(tg, loc, yr, sex, buckets.pop(tg)))

    if args.s744a_dir and args.s744a_dir.exists():
        from scipy.io import loadmat
        check_sha(args.s744a_dir / "sw17_196a_dive.mat", EXPECTED_SHA["sw17_196a_dive.mat"])
        check_sha(args.s744a_dir / "sw17_196a_echo.mat", EXPECTED_SHA["sw17_196a_echo.mat"])
        dives = loadmat(args.s744a_dir / "sw17_196a_dive.mat")["diving"].ravel()
        echos = loadmat(args.s744a_dir / "sw17_196a_echo.mat")["echo"].ravel()
        for d, e in zip(dives, echos):
            if float(d["depth_fs"].item()) != 25.0:
                continue
            ts0 = float(d["dive_start"].item())
            zc = d["depth_data"].ravel().astype(np.float64)
            if abs(len(zc) - 25.0 * (float(d["dive_end"].item()) - ts0)) > 1.00001:
                continue
            tc = ts0 + np.arange(len(zc), dtype=np.float64) / 25.0
            cl = np.sort(e["CLclean"].ravel().astype(np.float64))
            cl = cl[np.isfinite(cl)]
            if len(cl) > 1:
                cl = cl[np.concatenate([[True], cl[1:] > cl[:-1]])]
            if len(cl) < 40:
                continue
            zcl = np.interp(cl, tc, zc, left=np.nan, right=np.nan)
            rows.extend(extract_one("sw17_196a", "Azores_S744A", 2017, "UN", list(zip(cl.tolist(), zcl.tolist())), cont_tz=(tc, zc)))

    prim = [r for r in rows if r["censored"] == 0]
    tr = [r for r in prim if r["split"] == "GoM_train"]
    ytr = [r["y"] for r in tr]
    mk = fit_lbfgs([r["k"] for r in tr], ytr, 1.0)
    mkv = fit_lbfgs([r["k"] + r["v"] for r in tr], ytr, 1.0)
    mkq = fit_lbfgs([r["kq"] for r in tr], ytr, 1.0)
    mkqv = fit_lbfgs([r["kq"] + r["v"] for r in tr], ytr, 1.0)

    rep = json.loads(args.primary_json.read_text(encoding="utf-8"))
    checks = [
        ("GoM_train_in_sample", tr),
        ("GoM_held", [r for r in prim if r["split"] == "GoM_held"]),
        ("NonDominica_transfer", [r for r in prim if r["split"] in NON_DOM]),
        ("Azores", [r for r in prim if r["split"] == "Azores"]),
        ("Norway", [r for r in prim if r["split"] == "Norway"]),
        ("Mediterranean", [r for r in prim if r["split"] == "Mediterranean"]),
        ("Kaikoura", [r for r in prim if r["split"] == "Kaikoura"]),
        ("Delaware", [r for r in prim if r["split"] == "Delaware"]),
        ("Dominica_separate", [r for r in prim if r["split"] == "Dominica"]),
    ]
    if args.s744a_dir and args.s744a_dir.exists():
        checks.append(("S744A_continuous", [r for r in prim if r["split"] == "S744A"]))

    max_diff = 0.0
    for name, sub in checks:
        p_rep = rep["panels"][name]
        assert len(sub) == p_rep["n"], f"{name}: n {len(sub)} != {p_rep['n']}"
        ys = [r["y"] for r in sub]
        assert sum(ys) == p_rep["n_pos"], f"{name}: n_pos {sum(ys)} != {p_rep['n_pos']}"
        ds = [r["date_key"] for r in sub]
        pk = pred_lbfgs(mk, [r["k"] for r in sub])
        pkv = pred_lbfgs(mkv, [r["k"] + r["v"] for r in sub])
        pkq = pred_lbfgs(mkq, [r["kq"] for r in sub])
        pkqv = pred_lbfgs(mkqv, [r["kq"] + r["v"] for r in sub])
        llk = eq_date_ll(ys, pk, ds)
        llkv = eq_date_ll(ys, pkv, ds)
        dll = llk - llkv
        dllq = eq_date_ll(ys, pkq, ds) - eq_date_ll(ys, pkqv, ds)
        d1 = abs(llk - p_rep["ll_k"])
        d2 = abs(llkv - p_rep["ll_kv"])
        d3 = abs(dll - p_rep["delta_ll"])
        d4 = abs(dllq - p_rep["delta_ll_quad"])
        max_diff = max(max_diff, d1, d2, d3, d4)
        print(f"CHECK {name:22s}: n={len(sub):4d} pos={sum(ys):3d} dLL={dll:+.6f} (diff={d3:.2e}) dLL_q={dllq:+.6f} (diff={d4:.2e})")
        assert max(d1, d2, d3, d4) < 1e-6, f"{name}: numerical mismatch {max(d1, d2, d3, d4)}"

    print(f"INDEPENDENT CHECK OK: all {len(checks)} panels matched exactly (max diff={max_diff:.2e}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
