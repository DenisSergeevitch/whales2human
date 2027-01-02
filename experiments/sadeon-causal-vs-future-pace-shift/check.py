#!/usr/bin/env python3
"""Independent pure-stdlib verification for sadeon-causal-vs-future-pace-shift.
Rebuilds all quads from raw whale-minutes tables and independently verifies counts,
pooled MSEs, and cluster-mean causal/concurrent/future/net MSE reductions (max_diff < 1e-12).
"""

from __future__ import annotations
import argparse, csv, gzip, json, math, sys
from collections import defaultdict
from pathlib import Path


def pf(s):
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def solve2(s00, s01, s11, t0, t1):
    det = s00 * s11 - s01 * s01
    if abs(det) < 1e-15:
        return (0.0, 0.0)
    return ((s11 * t0 - s01 * t1) / det, (-s01 * t0 + s00 * t1) / det)


def solve3(M, v):
    # Cramer's rule for independent verification (different algorithm from score.py)
    def det3(a):
        return (
            a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
            - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
            + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
        )
    D = det3(M)
    if abs(D) < 1e-15:
        return (0.0, 0.0, 0.0)
    res = []
    for col in range(3):
        C = [row[:] for row in M]
        for r in range(3):
            C[r][col] = v[r]
        res.append(det3(C) / D)
    return tuple(res)


def loco_mse_indep(rows, ckey, x_field):
    groups = defaultdict(list)
    for r in rows:
        groups[r[ckey]].append(r)
    if x_field is None:
        g = [0.0, 0.0, 0.0, 0.0, 0.0]
        cs = {}
        for k, arr in groups.items():
            s00 = float(len(arr))
            s01 = sum(r["x_self"] for r in arr)
            s11 = sum(r["x_self"] ** 2 for r in arr)
            t0 = sum(r["y"] for r in arr)
            t1 = sum(r["x_self"] * r["y"] for r in arr)
            cs[k] = (s00, s01, s11, t0, t1)
            for idx, val in enumerate(cs[k]):
                g[idx] += val
        out = {}
        for k, arr in groups.items():
            b0, b1 = solve2(*(g[i] - cs[k][i] for i in range(5)))
            out[k] = (sum((r["y"] - (b0 + b1 * r["x_self"])) ** 2 for r in arr) / len(arr), len(arr))
        return out
    else:
        gM = [[0.0] * 3 for _ in range(3)]
        gv = [0.0] * 3
        cs = {}
        for k, arr in groups.items():
            M = [[0.0] * 3 for _ in range(3)]
            v = [0.0] * 3
            for r in arr:
                xs = (1.0, r["x_self"], r[x_field])
                y = r["y"]
                for i in range(3):
                    v[i] += xs[i] * y
                    for j in range(3):
                        M[i][j] += xs[i] * xs[j]
            cs[k] = (M, v)
            for i in range(3):
                gv[i] += v[i]
                for j in range(3):
                    gM[i][j] += M[i][j]
        out = {}
        for k, arr in groups.items():
            M = [[gM[i][j] - cs[k][0][i][j] for j in range(3)] for i in range(3)]
            v = [gv[i] - cs[k][1][i] for i in range(3)]
            b0, b1, b2 = solve3(M, v)
            out[k] = (sum((r["y"] - (b0 + b1 * r["x_self"] + b2 * r[x_field])) ** 2 for r in arr) / len(arr), len(arr))
        return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wm-dir", type=Path, default=Path(__file__).resolve().parents[2] / "experiments" / "whale-minutes")
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()

    day_kind = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader((args.wm_dir / "days.csv").open("r", encoding="utf-8", newline=""))}
    quads = []
    for wf in sorted((args.wm_dir / "whales").glob("*.csv.gz")):
        rn = wf.name[:-7]
        site = rn[:3]
        fits = {r["recording"]: pf(r["fit"]) for r in csv.DictReader(gzip.open(args.wm_dir / "recordings" / wf.name, "rt", encoding="utf-8", newline=""))}
        w_rows = []
        for r in csv.DictReader(gzip.open(wf, "rt", encoding="utf-8", newline="")):
            rec, day = r["recording"], r["recording"][:8]
            iv, low = pf(r["interval"]), pf(r["low"])
            dbl = rn in ("VAC2018-510", "VAC2019-510") and iv is not None and iv >= 1.4 and low is not None and low >= 0.9
            w_rows.append((rec, day, day_kind.get((rn, day), ""), fits.get(rec), r["whale"], pf(r["uneven"]), pf(r["steady"]), pf(r["pulses"]), dbl))
        bd = defaultdict(list)
        for rec, day, k, ft, w, u, st, p, dbl in w_rows:
            if not dbl:
                bd[day].append(p is not None)
        lowd = {d for d, a in bd.items() if a and sum(a) / len(a) < 0.15}
        pw = {}
        for rec, day, k, ft, w, u, st, p, dbl in w_rows:
            ek = "" if (k == "sperm" and day in lowd) else k
            if ek == "other" or ft is None or ft < 70.0 or dbl or u is None or not (0.5 <= u < 10.0) or st is None or st < 60.0:
                continue
            pw[(rec, w)] = (day, ek, p)
        mins = defaultdict(dict)
        by_rec = defaultdict(list)
        for r in csv.DictReader(gzip.open(args.wm_dir / "minutes" / wf.name, "rt", encoding="utf-8", newline="")):
            key = (r["recording"], r["whale"])
            if key not in pw:
                continue
            iv, b = pf(r["interval"]), pf(r["bearing"])
            if iv is not None and iv > 0.0 and b is not None:
                mins[key][int(r["minute"])] = (iv, b)
        for rec, w in mins:
            by_rec[rec].append(w)
        for rec, wl in by_rec.items():
            if len(wl) < 2:
                continue
            for wa in wl:
                for wb in wl:
                    if wa == wb:
                        continue
                    ma, mb = mins[(rec, wa)], mins[(rec, wb)]
                    day, ek, pa = pw[(rec, wa)]
                    _, _, pb = pw[(rec, wb)]
                    dipi = abs(pa - pb) if (pa is not None and pb is not None) else None
                    for t in ma:
                        if all(m in ma for m in (t - 1, t, t + 1, t + 2)) and all(m in mb for m in (t - 1, t, t + 1)):
                            ad = abs((ma[t][1] - mb[t][1] + 180.0) % 360.0 - 180.0)
                            if ad >= 15.0:
                                quads.append({
                                    "cluster": f"{rn}:{day}", "site": site, "kind": ek, "diff_ipi": dipi, "angle": ad,
                                    "y": math.log(mb[t + 1][0] / mb[t][0]),
                                    "x_self": math.log(mb[t][0] / mb[t - 1][0]),
                                    "x_past": math.log(ma[t][0] / ma[t - 1][0]),
                                    "x_conc": math.log(ma[t + 1][0] / ma[t][0]),
                                    "x_fut": math.log(ma[t + 2][0] / ma[t + 1][0]),
                                })

    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        if spec == "P1":
            rows, ckey = quads, "cluster"
        elif spec == "G1":
            rows, ckey = [r for r in quads if r["kind"] == "sperm"], "cluster"
        elif spec == "G2":
            rows, ckey = [r for r in quads if r["diff_ipi"] is not None and r["diff_ipi"] >= 0.5], "cluster"
        elif spec == "G3":
            rows, ckey = [r for r in quads if r["angle"] >= 45.0], "cluster"
        else:
            rows, ckey = quads, "site"
        mb = loco_mse_indep(rows, ckey, None)
        mc = loco_mse_indep(rows, ckey, "x_past")
        mk = loco_mse_indep(rows, ckey, "x_conc")
        mf = loco_mse_indep(rows, ckey, "x_fut")
        keys = sorted(mb)
        rs = ref["specs"][spec]
        assert len(keys) == rs["units"] and sum(mb[k][1] for k in keys) == rs["items"], f"Count mismatch in {spec}"
        mu_caus = sum(mb[k][0] - mc[k][0] for k in keys) / len(keys)
        mu_conc = sum(mb[k][0] - mk[k][0] for k in keys) / len(keys)
        mu_fut = sum(mb[k][0] - mf[k][0] for k in keys) / len(keys)
        mu_net = mu_caus - mu_fut
        max_diff = max(
            max_diff,
            abs(mu_caus - rs["causal"]["mean"]),
            abs(mu_conc - rs["concurrent"]["mean"]),
            abs(mu_fut - rs["future"]["mean"]),
            abs(mu_net - rs["net_causal_minus_future"]["mean"]),
        )
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
