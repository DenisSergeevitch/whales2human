"""Audit the cost of reciprocal uniqueness by original roster size."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import csv
import runpy
import sys

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def outcomes(matrix):
    n = len(matrix)
    values = Counter()
    for i, mask in enumerate(matrix):
        values["queries"] += 1
        hits = set(np.flatnonzero(mask))
        if len(hits) == 1:
            j, = hits
            kind = "correct" if j == i else "wrong"
            values["row_"+kind] += 1
            if matrix[:,j].sum() == 1:
                values["dual_"+kind] += 1
        hits.discard(i)
        if len(hits) == 1:
            j, = hits
            values["row_absent"] += 1
            blockers = int(matrix[:,j].sum()) - 1
            values["dual_absent"] += int(blockers == 0)
            # Zero blockers always passes. One must be the deleted row.
            pass_count = n-1 if blockers == 0 else int(blockers == 1)
            assert pass_count == sum(matrix[:,j].sum()-matrix[k,j] == 1
                                     for k in range(n) if k != i)
            values["dual_uniform"] += Fraction(pass_count, n-1)
    if n == 2:
        assert values["row_absent"] == values["dual_uniform"]
    values["lost_correct"] = values["row_correct"] - values["dual_correct"]
    values["removed_wrong"] = values["row_wrong"] - values["dual_wrong"]
    for rule in ("row","dual"):
        values[rule+"_issued"] = values[rule+"_correct"] + values[rule+"_wrong"]
    return values


def main():
    totals = defaultdict(Counter)
    for day, b, ms, delays in score["panels"]():
        group = "two" if len(delays)==2 else "three_plus"
        counts = totals[group,day]
        counts["snapshots"] += 1
        for h in range(1,4):
            matrix = []
            for d in delays:
                _, pred = score["parent"]["surface"](b,d,h,ms,True)
                matrix.append(np.any(abs(delays[:,h,None]-pred)<=2.5,axis=1))
            counts.update(outcomes(np.array(matrix)))
    fields = "row_issued dual_issued row_correct dual_correct row_wrong dual_wrong lost_correct removed_wrong row_absent dual_absent dual_uniform".split()
    dates = sorted({d for _,d in totals})
    overall = sum(totals.values(),Counter())
    assert [overall[k] for k in ("queries","row_correct","row_wrong","row_absent")] == [825,642,4,152]
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["roster","date_ordinal","snapshots","queries",*fields])
    for group in ("two","three_plus","all"):
        daily = [sum((v for (g,d),v in totals.items() if day==d and group in ("all",g)),Counter())
                 for day in dates]
        for i,c in enumerate(daily+[sum(daily,Counter())]):
            out.writerow([group, i+1 if i<len(dates) else "pooled", c["snapshots"], c["queries"],
                          *(c[k] for k in fields[:-1]), f'{float(c["dual_uniform"]):.6f}'])
        rates = [[float(v[k]/v["queries"]) for k in fields] for v in daily if v["queries"]]
        out.writerow([group,"equal_date_rates","","",*(f"{x:.6f}" for x in np.mean(rates,axis=0))])


if __name__ == "__main__":
    main()
