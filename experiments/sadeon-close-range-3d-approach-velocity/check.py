#!/usr/bin/env python3
"""Independent verification for sadeon-close-range-3d-approach-velocity."""

from __future__ import annotations
import argparse, csv, gzip, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010215
N_PERM = 10000


def sm64(seed: int):
    s = seed & 0xFFFFFFFFFFFFFFFF
    while True:
        s = (s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        yield (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF


def flt(v: str | None) -> float | None:
    if not v:
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def arc(a: float, b: float) -> float:
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def euc(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2])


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
        rec_fit = {}
        with gzip.open(wm_dir / "recordings" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec_fit[r["recording"]] = flt(r["fit"])

        raw = []
        with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                iv = flt(r["interval"])
                lo = flt(r["low"])
                is_dbl = (
                    rec_name in ("VAC2018-510", "VAC2019-510")
                    and iv is not None and iv >= 1.4
                    and lo is not None and lo >= 0.9
                )
                raw.append((
                    r["recording"], r["recording"][:8], r["whale"],
                    flt(r["uneven"]), flt(r["steady"]), flt(r["pulses"]), is_dbl,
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
                br = flt(r["bearing"])
                rg = flt(r["range"])
                dp = flt(r["depth"])
                iv = flt(r["interval"])
                pt = None
                if br is not None and rg is not None and dp is not None:
                    rad = math.radians(br)
                    pt = (rg * math.sin(rad), rg * math.cos(rad), dp)
                by_rw[key][int(r["minute"])] = (br, pt, math.log(iv) if (iv is not None and iv > 0.0) else None)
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
                        if not ((t - 1) in da and (t + 1) in da and (t + 2) in da and (t - 1) in db and t in db and (t + 1) in db):
                            continue
                        ba, pta = da[t][0], da[t][1]
                        bb = db[t][0]
                        p0, p1, p2 = db[t - 1][1], db[t][1], db[t + 1][1]
                        l0, l1, l2, l3 = da[t - 1][2], da[t][2], da[t + 1][2], da[t + 2][2]
                        if None in (ba, pta, bb, p0, p1, p2, l0, l1, l2, l3):
                            continue
                        if round(arc(bb, ba), 9) < 15.0:
                            continue
                        d1 = euc(p1, pta)
                        if not (50.0 <= round(d1, 6) <= 3000.0):
                            continue
                        d0 = euc(p0, pta)
                        d2 = euc(p2, pta)
                        rows.append({
                            "recorder": rec_name,
                            "cluster": f"{rec_name}|{day}",
                            "kind": k,
                            "dist3d": d1,
                            "dpulses": dp_ms,
                            "y": d1 - d2,
                            "xs": d0 - d1,
                            "xc": l1 - l0,
                            "xco": l2 - l1,
                            "xf": l3 - l2,
                        })
    return rows


def check_spec(rows, ckey, off):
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

    sse_c = {"base": [], "xc": [], "xco": [], "xf": []}
    for c in cids:
        rs = groups[c]
        n, sx, sxx, sy, sxy = (t2[i] - c2[c][i] for i in range(5))
        b0, b1 = cramer_2(n, sx, sx, sxx, sy, sxy)
        sse_c["base"].append(sum((r["y"] - (b0 + b1 * r["xs"])) ** 2 for r in rs))
        for fld in ("xc", "xco", "xf"):
            n, sx, sz, sxx, sxz, szz, sy, sxy, szy = (t3[fld][i] - c3[fld][c][i] for i in range(9))
            b0, b1, b2 = cramer_3([[n, sx, sz], [sx, sxx, sxz], [sz, sxz, szz]], [sy, sxy, szy])
            sse_c[fld].append(sum((r["y"] - (b0 + b1 * r["xs"] + b2 * r[fld])) ** 2 for r in rs))

    btot = sum(sse_c["base"])
    sc = [a - b for a, b in zip(sse_c["base"], sse_c["xc"])]
    sco = [a - b for a, b in zip(sse_c["base"], sse_c["xco"])]
    sf = [a - b for a, b in zip(sse_c["base"], sse_c["xf"])]
    sn = [a - b for a, b in zip(sse_c["xf"], sse_c["xc"])]

    gen = sm64(SEED + off)
    def perm_p(vals):
        obs = abs(sum(vals))
        cnt = 0
        for _ in range(N_PERM):
            s = sum(v if (next(gen) & 1) else -v for v in vals)
            if abs(s) >= obs - 1e-12:
                cnt += 1
        return (cnt + 1) / (N_PERM + 1)

    p_c = perm_p(sc)
    p_co = perm_p(sco)
    p_f = perm_p(sf)
    p_n = perm_p(sn)

    return {
        "n_quads": len(rows),
        "n_clusters": len(cids),
        "gain_causal": 100.0 * sum(sc) / btot,
        "gain_future": 100.0 * sum(sf) / btot,
        "gain_net": 100.0 * sum(sn) / btot,
        "p_causal": p_c,
        "p_future": p_f,
        "p_net": p_n,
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
        "G3_angle_45": ([r for r in rows if round(r["dist3d"], 6) <= 2000.0], "cluster", 4),
        "G4_leave_one_site_out": (rows, "recorder", 5),
    }

    max_diff = 0.0
    for name, (rs, ckey, off) in specs.items():
        got = check_spec(rs, ckey, off)
        exp = ref["results"][name]
        assert got["n_quads"] == exp["n_quads"], f"{name} n_quads mismatch"
        assert got["n_clusters"] == exp["n_clusters"], f"{name} n_clusters mismatch"
        for a, b in [
            (got["gain_causal"], exp["pooled_gain_pct"]["causal"]),
            (got["gain_future"], exp["pooled_gain_pct"]["future"]),
            (got["gain_net"], exp["pooled_gain_pct"]["net"]),
            (got["p_causal"], exp["p_causal"]),
            (got["p_future"], exp["p_future"]),
            (got["p_net"], exp["p_net"]),
        ]:
            max_diff = max(max_diff, abs(a - b))
    assert max_diff < 1e-10, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
