"""Test whether a caller speeding up its tempo predicts the partner speeding up in S01.

Uses only the Python standard library by default. Pass --z3 (requires z3-solver)
to run formal SMT checks on the tempo-comparison invariants.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import median

S01_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

DEV_DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}


def z3_verify_invariants():
    from z3 import And, Implies, Not, Or, Real, Solver, unsat
    m_curr, m_prev = Real("m_curr"), Real("m_prev")
    valid = And(m_curr > 0, m_prev > 0)
    # Trichotomy: faster (m_curr < m_prev) vs slower/equal (m_curr >= m_prev) is an exact partition
    s = Solver()
    s.add(Not(Implies(valid, And(Or(m_curr < m_prev, m_curr >= m_prev), Not(And(m_curr < m_prev, m_curr >= m_prev))))))
    assert s.check() == unsat
    # Equivalence with tempo ratio: (m_curr < m_prev) <=> (m_curr / m_prev < 1)
    s2 = Solver()
    s2.add(Not(Implies(valid, (m_curr < m_prev) == (m_curr / m_prev < 1))))
    assert s2.check() == unsat
    print("[Z3] Tempo-comparison trichotomy and ratio-equivalence invariants PROVED (UNSAT).")


def load_rows(path: Path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != S01_SHA256:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")
    by_rec = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            rec = row["REC"]
            tag = rec[:6]
            nc = int(row["nClicks"])
            icis = [float(row[f"ICI{i}"]) for i in range(1, nc)]
            med = median(icis) if icis and min(icis) > 0 else None
            by_rec[rec].append({
                "line": idx, "rec": rec, "tag": tag,
                "date": DEV_DATES.get(tag, f"later:{tag}"),
                "is_dev": tag in DEV_DATES,
                "tsto": float(row["TsTo"]), "dur": float(row["Duration"]),
                "whale": row["Whale"].strip(), "med_ici": med,
            })
    for rec in by_rec:
        by_rec[rec].sort(key=lambda r: (r["tsto"], r["line"]))
    return by_rec


def build_opps(by_rec, dev_only=True, horizon=10.0, lookback=30.0):
    opps = []
    for rec, rows in sorted(by_rec.items()):
        if dev_only and not rows[0]["is_dev"]:
            continue
        if not dev_only and rows[0]["is_dev"]:
            continue
        if len({r["whale"] for r in rows}) < 2:
            continue
        last_w = {}
        for i, r in enumerate(rows):
            prev_same = last_w.get(r["whale"])
            last_w[r["whale"]] = r
            if i + 1 >= len(rows) or not r["med_ici"] or not prev_same or not prev_same["med_ici"]:
                continue
            if (r["tsto"] - prev_same["tsto"]) > lookback:
                continue
            nxt = rows[i + 1]
            if nxt["whale"] == r["whale"] or nxt["tsto"] <= r["tsto"] or not nxt["med_ici"]:
                continue
            if (nxt["tsto"] - (r["tsto"] + r["dur"])) > horizon:
                continue
            prev_other = last_w.get(nxt["whale"])
            if not prev_other or not prev_other["med_ici"] or (nxt["tsto"] - prev_other["tsto"]) > lookback:
                continue
            opps.append({
                "rec": rec, "tag": r["tag"], "date": r["date"],
                "caller": r["whale"], "partner": nxt["whale"],
                "caller_faster": int(r["med_ici"] < prev_same["med_ici"]),
                "partner_faster": int(nxt["med_ici"] < prev_other["med_ici"]),
            })
    return opps


def dedup_one_tag_per_date(opps):
    by_dt = defaultdict(list)
    for o in opps:
        by_dt[(o["date"], o["tag"])].append(o)
    best = {}
    for (d, t), items in by_dt.items():
        if d not in best or len(items) > best[d][1]:
            best[d] = (t, len(items))
    return [o for o in opps if best[o["date"]][0] == o["tag"]]


def report(label, opps, n_perm=2000, seed=20261220):
    rng = random.Random(seed)
    y1 = [o["partner_faster"] for o in opps if o["caller_faster"] == 1]
    y0 = [o["partner_faster"] for o in opps if o["caller_faster"] == 0]
    p1, p0 = sum(y1) / len(y1), sum(y0) / len(y0)
    obs = p1 - p0
    groups = defaultdict(list)
    for idx, o in enumerate(opps):
        groups[(o["rec"], o["partner"])].append(idx)
    xs = [o["caller_faster"] for o in opps]
    ys = [o["partner_faster"] for o in opps]
    n1, n0 = len(y1), len(y0)
    nulls = []
    for _ in range(n_perm):
        px = xs[:]
        for idxs in groups.values():
            if len(idxs) > 1:
                vals = [px[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    px[i] = v
        nulls.append(sum(y for x, y in zip(px, ys) if x == 1) / n1 - sum(y for x, y in zip(px, ys) if x == 0) / n0)
    m = sum(nulls) / len(nulls)
    sd = math.sqrt(sum((d - m) ** 2 for d in nulls) / len(nulls))
    pval = (sum(1 for d in nulls if abs(d - m) >= abs(obs - m) - 1e-12) + 1) / (n_perm + 1)
    print(f"\n=== {label} ===")
    print(f"n={len(opps)} | Caller faster: {sum(y1)}/{n1} ({p1:.4f}) vs slower/eq: {sum(y0)}/{n0} ({p0:.4f}) | Delta={obs:+.4f}")
    print(f"Within-(REC,Partner) perm ({n_perm}): null={m:+.4f} +/- {sd:.4f}, two-sided p={pval:.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--z3", action="store_true")
    args = ap.parse_args()
    if args.z3:
        z3_verify_invariants()
    by_rec = load_rows(args.dominica)
    dev = build_opps(by_rec, dev_only=True)
    report("PRIMARY (exploratory): 7 dev dates, all tags", dev)
    report("DEDUPLICATED: 7 dev dates, 1 tag/date", dedup_one_tag_per_date(dev))
    later = build_opps(by_rec, dev_only=False)
    report("NON-UNSEEN CHECK: 6 later dates (scored in F04)", later)


if __name__ == "__main__":
    main()
