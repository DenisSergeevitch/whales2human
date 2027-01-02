#!/usr/bin/env python3
"""Independent verification for sadeon-causal-vs-future-bearing-turn.

Reimplements data loading, filtering, leave-one-cluster-out OLS via explicit
2x2 / 3x3 Cramer's rule (independent of score.py's Gaussian elimination), and
exact SplitMix64 sign-flip permutation p-values from scratch.
"""

from __future__ import annotations
import argparse, csv, gzip, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010203
N_PERM = 10000


def splitmix_stream(seed: int):
    s = seed & 0xFFFFFFFFFFFFFFFF
    while True:
        s = (s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        yield (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF


def to_float(v: str | None) -> float | None:
    if not v:
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def wrap_angle(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0


def cramer_2(a00, a01, a10, a11, b0, b1):
    det = a00 * a11 - a01 * a10
    if abs(det) < 1e-15:
        return 0.0, 0.0
    return (b0 * a11 - a01 * b1) / det, (a00 * b1 - b0 * a10) / det


def det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def cramer_3(M, b):
    d = det3(M)
    if abs(d) < 1e-15:
        return 0.0, 0.0, 0.0
    out = []
    for col in range(3):
        C = [row[:] for row in M]
        for r in range(3):
            C[r][col] = b[r]
        out.append(det3(C) / d)
    return tuple(out)


def load_records(wm_dir: Path):
    days = {}
    with (wm_dir / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            days[(row["recorder"], row["day"])] = row["kind"]

    rows = []
    for p in sorted((wm_dir / "whales").glob("*.csv.gz")):
        rec_name = p.name[:-7]
        site = "".join(c for c in rec_name.split("-")[0] if c.isalpha()) or "AEON"
        rec_fit = {}
        with gzip.open(wm_dir / "recordings" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec_fit[r["recording"]] = to_float(r["fit"])

        raw = []
        with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                iv = to_float(r["interval"])
                lo = to_float(r["low"])
                is_dbl = (
                    rec_name in ("VAC2018-510", "VAC2019-510")
                    and iv is not None and iv >= 1.4
                    and lo is not None and lo >= 0.9
                )
                raw.append((
                    r["recording"], r["recording"][:8], r["whale"],
                    to_float(r["uneven"]), to_float(r["steady"]), to_float(r["pulses"]), is_dbl,
                ))

        day_pulses = defaultdict(list)
        for rec, day, w, un, st, pu, is_dbl in raw:
            if not is_dbl:
                day_pulses[day].append(pu is not None)
        low_days = {d for d, arr in day_pulses.items() if arr and sum(arr) / len(arr) < 0.15}

        eligible = {}
        for rec, day, w, un, st, pu, is_dbl in raw:
            k = days.get((rec_name, day), "")
            if k == "sperm" and day in low_days:
                k = ""
            ft = rec_fit.get(rec)
            if k == "other" or ft is None or ft < 70.0 or is_dbl:
                continue
            if un is None or un < 0.5 or un >= 10.0 or st is None or st < 60.0:
                continue
            eligible[(rec, w)] = (day, k, pu)

        by_rw = defaultdict(dict)
        rec_whales = defaultdict(set)
        with gzip.open(wm_dir / "minutes" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r["recording"], r["whale"])
                if key not in eligible:
                    continue
                br = to_float(r["bearing"])
                if br is None:
                    continue
                by_rw[key][int(r["minute"])] = br
                rec_whales[r["recording"]].add(r["whale"])

        for rec in sorted(rec_whales.keys()):
            wl = sorted(rec_whales[rec])
            for wa in wl:
                da = by_rw[(rec, wa)]
                day, k, pa = eligible[(rec, wa)]
                for wb in wl:
                    if wa == wb:
                        continue
                    db = by_rw[(rec, wb)]
                    _, _, pb = eligible[(rec, wb)]
                    dp_ms = abs(pa - pb) if (pa is not None and pb is not None) else None
                    for t in sorted(da.keys()):
                        if (t - 1) in da and (t + 1) in da and (t + 2) in da and (t - 1) in db and t in db and (t + 1) in db:
                            sep = abs(wrap_angle(da[t] - db[t]))
                            if sep < 15.0:
                                continue
                            rows.append({
                                "site": site,
                                "cluster": f"{rec_name}|{day}",
                                "kind": k,
                                "angle": sep,
                                "dpulses": dp_ms,
                                "y": wrap_angle(db[t + 1] - db[t]),
                                "xs": wrap_angle(db[t] - db[t - 1]),
                                "xc": wrap_angle(da[t] - da[t - 1]),
                                "xco": wrap_angle(da[t + 1] - da[t]),
                                "xf": wrap_angle(da[t + 2] - da[t + 1]),
                            })
    return rows


def check_spec(rows, ckey, seed_offset):
    groups = defaultdict(list)
    for r in rows:
        groups[r[ckey]].append(r)
    cids = sorted(groups.keys())

    def sums2(rs):
        n = len(rs)
        sx = sum(r["xs"] for r in rs)
        sxx = sum(r["xs"] * r["xs"] for r in rs)
        sy = sum(r["y"] for r in rs)
        sxy = sum(r["xs"] * r["y"] for r in rs)
        return (n, sx, sxx, sy, sxy)

    def sums3(rs, fld):
        n = len(rs)
        sx = sum(r["xs"] for r in rs)
        sz = sum(r[fld] for r in rs)
        sxx = sum(r["xs"] * r["xs"] for r in rs)
        sxz = sum(r["xs"] * r[fld] for r in rs)
        szz = sum(r[fld] * r[fld] for r in rs)
        sy = sum(r["y"] for r in rs)
        sxy = sum(r["xs"] * r["y"] for r in rs)
        szy = sum(r[fld] * r["y"] for r in rs)
        return (n, sx, sz, sxx, sxz, szz, sy, sxy, szy)

    c2 = {c: sums2(groups[c]) for c in cids}
    t2 = tuple(sum(c2[c][i] for c in cids) for i in range(5))

    c3 = {fld: {c: sums3(groups[c], fld) for c in cids} for fld in ("xc", "xco", "xf")}
    t3 = {fld: tuple(sum(c3[fld][c][i] for c in cids) for i in range(9)) for fld in ("xc", "xco", "xf")}

    sse_tot = {"base": 0.0, "xc": 0.0, "xco": 0.0, "xf": 0.0}
    mse_c = {"base": [], "xc": [], "xco": [], "xf": []}

    for c in cids:
        rs = groups[c]
        nc = len(rs)
        n, sx, sxx, sy, sxy = (t2[i] - c2[c][i] for i in range(5))
        b0, b1 = cramer_2(n, sx, sx, sxx, sy, sxy)
        e2 = sum((r["y"] - (b0 + b1 * r["xs"])) ** 2 for r in rs)
        sse_tot["base"] += e2
        mse_c["base"].append(e2 / nc)

        for fld in ("xc", "xco", "xf"):
            n, sx, sz, sxx, sxz, szz, sy, sxy, szy = (t3[fld][i] - c3[fld][c][i] for i in range(9))
            b0, b1, b2 = cramer_3([[n, sx, sz], [sx, sxx, sxz], [sz, sxz, szz]], [sy, sxy, szy])
            ef = sum((r["y"] - (b0 + b1 * r["xs"] + b2 * r[fld])) ** 2 for r in rs)
            sse_tot[fld] += ef
            mse_c[fld].append(ef / nc)

    dc = [a - b for a, b in zip(mse_c["base"], mse_c["xc"])]
    dco = [a - b for a, b in zip(mse_c["base"], mse_c["xco"])]
    df = [a - b for a, b in zip(mse_c["base"], mse_c["xf"])]
    dn = [a - b for a, b in zip(mse_c["xf"], mse_c["xc"])]

    gen = splitmix_stream(SEED + seed_offset)
    def perm_p(vals):
        n = len(vals)
        obs = abs(sum(vals) / n)
        cnt = 0
        for _ in range(N_PERM):
            s = sum(v if (next(gen) & 1) else -v for v in vals)
            if abs(s / n) >= obs - 1e-15:
                cnt += 1
        return (cnt + 1) / (N_PERM + 1)

    p_c = perm_p(dc)
    p_co = perm_p(dco)
    p_f = perm_p(df)
    p_n = perm_p(dn)

    return {
        "n_quads": len(rows),
        "n_clusters": len(cids),
        "pooled_gain_causal": 100.0 * (sse_tot["base"] - sse_tot["xc"]) / sse_tot["base"],
        "pooled_gain_future": 100.0 * (sse_tot["base"] - sse_tot["xf"]) / sse_tot["base"],
        "delta_causal_mean": sum(dc) / len(dc),
        "delta_causal_p": p_c,
        "delta_future_mean": sum(df) / len(df),
        "delta_future_p": p_f,
        "delta_net_mean": sum(dn) / len(dn),
        "delta_net_p": p_n,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--whale-minutes", default="experiments/whale-minutes")
    ap.add_argument("--json-in", required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.json_in).read_text(encoding="utf-8"))
    rows = load_records(Path(args.whale_minutes))

    specs = {
        "P1": (rows, "cluster", 1),
        "G1_sperm_days": ([r for r in rows if r["kind"] == "sperm"], "cluster", 2),
        "G2_distinct_size": ([r for r in rows if r["dpulses"] is not None and r["dpulses"] >= 0.5], "cluster", 3),
        "G3_angle_45": ([r for r in rows if r["angle"] >= 45.0], "cluster", 4),
        "G4_leave_one_site_out": (rows, "site", 5),
    }

    max_diff = 0.0
    for name, (rs, ckey, off) in specs.items():
        got = check_spec(rs, ckey, off)
        exp = ref["results"][name]
        assert got["n_quads"] == exp["n_quads"], f"{name} n_quads mismatch"
        assert got["n_clusters"] == exp["n_clusters"], f"{name} n_clusters mismatch"
        pairs = [
            (got["pooled_gain_causal"], exp["pooled_gain_pct"]["causal"]),
            (got["pooled_gain_future"], exp["pooled_gain_pct"]["future"]),
            (got["delta_causal_mean"], exp["delta_causal_mean"]),
            (got["delta_causal_p"], exp["delta_causal_p"]),
            (got["delta_future_mean"], exp["delta_future_mean"]),
            (got["delta_future_p"], exp["delta_future_p"]),
            (got["delta_net_mean"], exp["delta_net_mean"]),
            (got["delta_net_p"], exp["delta_net_p"]),
        ]
        for a, b in pairs:
            max_diff = max(max_diff, abs(a - b))
    assert max_diff < 1e-10, f"Max diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
