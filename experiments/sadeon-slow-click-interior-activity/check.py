#!/usr/bin/env python3
"""Independent verification for sadeon-slow-click-interior-activity."""

from __future__ import annotations
import argparse, csv, gzip, json, math, sys
from collections import defaultdict
from pathlib import Path

SEED = 2027010211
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
                mmap[key][int(r["minute"])] = (flt(r["bearing"]), flt(r["clicks"]))
                rec_w[r["recording"]].add(r["whale"])

        srows = []
        onsets = defaultdict(set)
        with gzip.open(wm_dir / "slow" / p.name, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                sb = flt(r["bearing"])
                beg = flt(r["begin"])
                if sb is None or beg is None:
                    continue
                t = int(beg // 60.0)
                onsets[r["recording"]].add(t)
                sc = flt(r["scatter"])
                srows.append((r["recording"], t, sb, flt(r["clicks"]) or 0.0, 999.0 if sc is None else sc))

        bvals = []
        for (rec, w), bm in mmap.items():
            on = onsets.get(rec, set())
            for m in bm:
                if all((m + k) in bm and bm[m + k][1] is not None and bm[m + k][1] >= 0.0 for k in (-2, -1, 0, 1, 2)):
                    if not any(abs(m - o) <= 2 for o in on):
                        bvals.append(math.log((bm[m + 1][1] + 1.0) / (bm[m - 1][1] + 1.0)))
        brec = sum(bvals) / len(bvals) if bvals else 0.0

        for rec, t, sb, cl_s, sc_s in srows:
            if rec not in rec_w:
                continue
            for w in sorted(rec_w[rec]):
                bm = mmap[(rec, w)]
                if not all((t + k) in bm and bm[t + k][1] is not None and bm[t + k][1] >= 0.0 for k in (-2, -1, 0, 1, 2)):
                    continue
                bt = bm[t][0]
                if bt is None:
                    continue
                sep = arc(bt, sb)
                if round(sep, 9) < 15.0:
                    continue
                dr = math.log((bm[t + 1][1] + 1.0) / (bm[t - 1][1] + 1.0))
                d, k = elig[(rec, w)]
                out.append({
                    "site": site, "cluster": f"{rec_name}|{d}", "kind": k,
                    "sep": sep, "clicks": cl_s, "scatter": sc_s,
                    "d_raw": dr, "d_adj": dr - brec,
                })
    return out


def verify_spec(rows, ckey, off):
    grp = defaultdict(list)
    for r in rows:
        grp[r[ckey]].append(r)
    cids = sorted(grp.keys())
    cs = [sum(r["d_adj"] for r in grp[c]) for c in cids]
    cr = [sum(r["d_raw"] for r in grp[c]) for c in cids]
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

    p_adj = perm_p(cs)
    for _ in range(5000 * len(cids)):
        next(gen)
    p_raw = perm_p(cr)
    return {
        "n_pairs": len(rows), "n_clusters": len(cids),
        "d_adj_mean": sum(cs) / sum(cn), "d_adj_p": p_adj,
        "d_raw_mean": sum(cr) / sum(cn), "d_raw_p": p_raw,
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
        for a, b in [
            (got["d_adj_mean"], exp["d_adj_mean"]),
            (got["d_adj_p"], exp["d_adj_p"]),
            (got["d_raw_mean"], exp["d_raw_mean"]),
            (got["d_raw_p"], exp["d_raw_p"]),
        ]:
            max_diff = max(max_diff, abs(a - b))
    assert max_diff < 1e-10, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
