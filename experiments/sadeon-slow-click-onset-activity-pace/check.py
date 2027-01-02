#!/usr/bin/env python3
"""Independent verification for sadeon-slow-click-onset-activity-pace."""

from __future__ import annotations
import argparse, csv, gzip, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010210
N_PERM = 10000


def sm64(seed: int):
    s = seed & 0xFFFFFFFFFFFFFFFF
    while True:
        s = (s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        yield (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF


def flt(x: str | None) -> float | None:
    if not x:
        return None
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def arc(a: float, b: float) -> float:
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def load_all(wm_dir: Path):
    day_map = {}
    with (wm_dir / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            day_map[(r["recorder"], r["day"])] = r["kind"]

    out = []
    for p in sorted((wm_dir / "whales").glob("*.csv.gz")):
        rec_name = p.name[:-7]
        site = "".join(ch for ch in rec_name.split("-")[0] if ch.isalpha()) or "AEON"
        fits = {}
        with gzip.open(wm_dir / "recordings" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                fits[r["recording"]] = flt(r["fit"])

        raw = []
        with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                iv = flt(r["interval"])
                lo = flt(r["low"])
                dbl = (
                    rec_name in ("VAC2018-510", "VAC2019-510")
                    and iv is not None and iv >= 1.4
                    and lo is not None and lo >= 0.9
                )
                raw.append((r["recording"], r["recording"][:8], r["whale"], flt(r["uneven"]), flt(r["steady"]), flt(r["pulses"]), dbl))

        by_day = defaultdict(list)
        for rec, d, w, un, st, pu, dbl in raw:
            if not dbl:
                by_day[d].append(pu is not None)
        low_days = {d for d, arr in by_day.items() if arr and sum(arr) / len(arr) < 0.15}

        elig = {}
        for rec, d, w, un, st, pu, dbl in raw:
            k = day_map.get((rec_name, d), "")
            if k == "sperm" and d in low_days:
                k = ""
            ft = fits.get(rec)
            if k == "other" or ft is None or ft < 70.0 or dbl:
                continue
            if un is None or un < 0.5 or un >= 10.0 or st is None or st < 60.0:
                continue
            elig[(rec, w)] = (d, k)

        mmap = defaultdict(dict)
        rec_w = defaultdict(set)
        with gzip.open(wm_dir / "minutes" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r["recording"], r["whale"])
                if key not in elig:
                    continue
                b = flt(r["bearing"])
                cl = flt(r["clicks"])
                iv = flt(r["interval"])
                mmap[key][int(r["minute"])] = (b, cl, iv if (iv is not None and iv > 0.0) else None)
                rec_w[r["recording"]].add(r["whale"])

        with gzip.open(wm_dir / "slow" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rec = r["recording"]
                if rec not in rec_w:
                    continue
                sb = flt(r["bearing"])
                beg = flt(r["begin"])
                if sb is None or beg is None:
                    continue
                t = int(beg // 60.0)
                cl_s = flt(r["clicks"]) or 0.0
                sc_s = flt(r["scatter"])
                if sc_s is None:
                    sc_s = 999.0
                for w in sorted(rec_w[rec]):
                    bm = mmap[(rec, w)]
                    if (t - 1) in bm and t in bm and (t + 1) in bm:
                        bt = bm[t][0]
                        c0, c2 = bm[t - 1][1], bm[t + 1][1]
                        if bt is None or c0 is None or c2 is None or c0 < 0.0 or c2 < 0.0:
                            continue
                        sep = arc(bt, sb)
                        if round(sep, 9) < 15.0:
                            continue
                        iv0, iv2 = bm[t - 1][2], bm[t + 1][2]
                        dp = math.log(iv2 / iv0) if (iv0 is not None and iv2 is not None) else None
                        d, k = elig[(rec, w)]
                        out.append({
                            "site": site, "cluster": f"{rec_name}|{d}", "kind": k,
                            "sep": sep, "clicks": cl_s, "scatter": sc_s,
                            "dc": math.log((c2 + 1.0) / (c0 + 1.0)), "dp": dp,
                        })
    return out


def verify_spec(rows, ckey, off):
    grp = defaultdict(list)
    for r in rows:
        grp[r[ckey]].append(r)
    cids = sorted(grp.keys())
    cs = [sum(r["dc"] for r in grp[c]) for c in cids]
    cn = [len(grp[c]) for c in cids]
    gen = sm64(SEED + off)

    def perm_p(vals):
        obs = abs(sum(vals))
        cnt = 0
        for _ in range(N_PERM):
            s = sum(v if (next(gen) & 1) else -v for v in vals)
            if abs(s) >= obs - 1e-12:
                cnt += 1
        return (cnt + 1) / (N_PERM + 1)

    p_c = perm_p(cs)
    for _ in range(5000 * len(cids)):
        next(gen)

    pgrp = defaultdict(list)
    for r in rows:
        if r["dp"] is not None:
            pgrp[r[ckey]].append(r["dp"])
    pcids = sorted(pgrp.keys())
    ps = [sum(pgrp[c]) for c in pcids]
    pn = [len(pgrp[c]) for c in pcids]
    p_p = perm_p(ps) if len(pcids) >= 2 else 1.0
    pm = sum(ps) / sum(pn) if sum(pn) > 0 else 0.0

    return {
        "n_pairs": len(rows),
        "n_clusters": len(cids),
        "dc_mean": sum(cs) / sum(cn),
        "dc_p": p_c,
        "dp_n": sum(pn),
        "dp_mean": pm,
        "dp_p": p_p,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--whale-minutes", default="experiments/whale-minutes")
    ap.add_argument("--json-in", required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.json_in).read_text(encoding="utf-8"))
    rows = load_all(Path(args.whale_minutes))

    specs = {
        "P1": (rows, "cluster", 1),
        "G1_sperm_days": ([r for r in rows if r["kind"] == "sperm"], "cluster", 2),
        "G2_clear_bouts": ([r for r in rows if r["clicks"] >= 7.0 and r["scatter"] <= 0.15], "cluster", 3),
        "G3_angle_45": ([r for r in rows if round(r["sep"], 9) >= 45.0], "cluster", 4),
        "G4_by_site": (rows, "site", 5),
    }

    max_diff = 0.0
    for name, (rs, ckey, off) in specs.items():
        got = verify_spec(rs, ckey, off)
        exp = ref["results"][name]
        assert got["n_pairs"] == exp["n_pairs"], f"{name} n_pairs mismatch"
        assert got["n_clusters"] == exp["n_clusters"], f"{name} n_clusters mismatch"
        assert got["dp_n"] == exp["d_pace_n"], f"{name} d_pace_n mismatch"
        for a, b in [
            (got["dc_mean"], exp["d_clicks_mean"]),
            (got["dc_p"], exp["d_clicks_p"]),
            (got["dp_mean"], exp["d_pace_mean"]),
            (got["dp_p"], exp["d_pace_p"]),
        ]:
            max_diff = max(max_diff, abs(a - b))
    assert max_diff < 1e-10, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
