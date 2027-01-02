"""Close-delay diagnostic with all track offers retained."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys

import numpy as np

P = runpy.run_path(str(Path(__file__).resolve().parents[1]/"bearing-neighbors"/"check.py"))


def key(row):
    return tuple(row[k] for k in ("wave", "date", "file", "seg_start", "ref"))


def select(rows, snapshot, order):
    candidates = {}
    for r in rows:
        t = float(r["t_abs_s"])
        rank = abs(t-float(snapshot["t0_abs"])), t
        values = [r["tau_"+j+"_ms"] for j in order]
        delay = np.array(values, dtype=float)
        if rank[0] > 1 or not np.isfinite(delay).all():
            continue
        if r["tid"] not in candidates or rank < candidates[r["tid"]][0]:
            exact = [Decimal(x)-Decimal(values[0]) for x in values]
            candidates[r["tid"]] = rank, delay-delay[0], exact
    return list(candidates.values())


def count(pass_mask, i):
    rivals = int(pass_mask.sum()) - int(pass_mask[i])
    return np.array([1, pass_mask[i] and not rivals, not pass_mask[i] and rivals == 1,
                     pass_mask.sum() != 1, rivals > 0, rivals == 1], dtype=int)


def evaluate():
    clicks = defaultdict(list)
    for r in P["table"]("s09-3of4-pace-clicks.tsv"):
        if r["is_3of4"] == "0" and all(r["tau_"+j+"_ms"] for j in "ABCD"):
            clicks[key(r)].append(r)
    totals = defaultdict(lambda: np.zeros(6, dtype=int))
    dates = set()
    for s in P["table"]("s09-3of4-pace-buoys.tsv"):
        day = s["date"]
        dates.add(day)
        order, b, ms = P["geometry"](s)
        pool = select(clicks[key(s)], s, order)
        if len(pool) < 2:
            continue
        for i, (_, delay, exact) in enumerate(pool):
            for h in (1, 2, 3):
                close = any(abs(alt[h]-exact[h]) <= 30 for j, (_, _, alt) in enumerate(pool) if j != i)
                offers = np.array([item[1][h] for item in pool])
                _, pred = P["surface"](b, delay, h, ms, True)
                fit = np.any(abs(offers[:, None]-pred) <= 2.5, axis=1)
                bound = np.ones(len(pool), dtype=bool)
                for k in range(4):
                    if k != h:
                        limit = ms*np.linalg.norm(b[h]-b[k]) + (3 if k else 2.5)
                        bound &= abs(offers-delay[k]) <= limit
                for rule, mask in (("expanded", fit), ("bounds", bound)):
                    result = count(mask, i)
                    totals["all", rule, day] += result
                    if close:
                        totals["close", rule, day] += result
    return totals, sorted(dates)


def main():
    totals, dates = evaluate()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("panel rule date_ordinal queries correct wrong abstain rival absent_unique coverage correct_rate absent_rate".split())
    for panel in ("all", "close"):
        rates = {}
        for rule in ("expanded", "bounds"):
            rates[rule] = []
            rows = [totals[panel, rule, d] for d in dates]
            for i, row in enumerate(rows + [sum(rows)]):
                n,c,w,a,r,u = row
                assert c+w+a == n and w <= u <= r
                ratio = [(c+w)/n,c/n,u/n] if n else []
                writer.writerow([panel,rule,i+1 if i<len(rows) else "all",*row,
                                 *([f"{z:.6f}" for z in ratio] if n else [""]*3)])
                if n and i<len(rows):
                    rates[rule].append(ratio)
            if rates[rule]:
                print(panel,rule,"equal-date coverage correct absent",np.mean(rates[rule],axis=0),file=sys.stderr)
        if len(rates["expanded"])>1:
            gain = (np.array(rates["expanded"])-np.array(rates["bounds"]))[:,1]
            omit = (gain.sum()-gain)/(len(gain)-1)
            print(panel,"omit gain",omit.min(),omit.max(),file=sys.stderr)


if __name__ == "__main__":
    main()
