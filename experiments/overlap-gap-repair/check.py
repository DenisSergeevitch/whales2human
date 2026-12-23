"""Independent score recount from the row numbers emitted by analysis.py --details."""
import csv
import sys
from fractions import Fraction
from collections import defaultdict
from itertools import accumulate, pairwise
from math import isclose
from pathlib import Path
from statistics import mean

import xlrd

source, may, details = sys.argv[1:]
table = {}
with open(source, newline="", encoding="utf-8-sig") as src:
    for line, r in enumerate(csv.DictReader(src), 2):
        if int(r["nClicks"]) > 41:
            continue
        times = tuple(accumulate(float(r[f"ICI{k}"] or 0) for k in range(1, int(r["nClicks"]))))
        table[r["REC"], line] = (r["Focal"], [1000*(float(r["TsTo"])+t) for t in (0, *times)])
for path in Path(may).glob("sw*.xls"):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    for i in range(1, sh.nrows):
        table[path.stem, i+1] = (str(sh.cell_value(i, 1)),
                                 [1000*t for t in sh.row_values(i)[4:] if t != ""])


def dist(v):
    return [b-a for a, b in pairwise(v)]


def saved(err):
    # Positive residual means the baseline was short. Compute the
    # reduction by cases, independently of the direct loss formula.
    return max(-5, min(5, 2*err-5))


rising = defaultdict(lambda: defaultdict(list))
scores = defaultdict(lambda: defaultdict(list))
for record in Path(details).read_text().splitlines():
    if not record.startswith("CASE "):
        continue
    _, sample, day, rec, *fields = record.split()
    rp, rc, ra, rn, k, linked = map(int, fields[:6])
    role, clicks = zip(*(table[rec, row] for row in (rp, rc, ra, rn)))
    assert tuple(map(float, role)) == (1, 1, 0, 1)
    p, c, a, n = clicks
    assert 0 < c[0]-p[-1] <= 10000 and 0 < n[0]-c[-1] <= 10000
    delta = min(abs(u-c[k-1]) for u in a if c[0] <= u <= c[-1])
    assert 4-1e-5 <= delta <= 25+1e-5
    i = k-2
    before, during, after = map(dist, (p, c, n))
    err = [z-(x+y)/2 for x, y, z in zip(before, during, after)]
    residual = err[i]
    last = after[i]-during[i]
    # Reconstruct the slope from the fraction of strictly positive residuals.
    # Convert the independently read times back to integer nanoseconds.
    integer = [dist([round(v*1e6) for v in call])[i] for call in (p, c, n)]
    rising[sample][day].append(2*integer[2] > integer[0]+integer[1])
    checks = [saved(residual), saved(last), saved(err[(i+1)%3]),
              saved(err[(i-1)%3]), saved(during[i]-before[i])]
    assert all(isclose(v, float(w), abs_tol=1e-5) for v, w in zip(checks, fields[6:], strict=True))
    # Post hoc sensitivity to the stronger baseline. Repeat the two
    # neighboring-position shams against the latest gap alone.
    neighbors = [saved(after[j]-during[j]) for j in ((i+1)%3, (i-1)%3)]
    scores[sample][day].append((abs(residual), abs(residual-5),
                                abs(last), abs(last-5), *checks, *neighbors))
    if linked:
        print("reciprocal candidate", rec, rp, rc, ra, rn, k,
              "separation, actual-minus-forecast (ms)", round(delta, 5), round(residual, 5))
for sample, days in scores.items():
    slope = 1-2*mean(Fraction(sum(v), len(v)) for v in rising[sample].values())
    print(sample, 'mean forecast right slope', slope)
    daily = [list(map(mean, zip(*rows))) for rows in days.values()]
    all_rows = [r for rows in days.values() for r in rows]
    print(sample, len(all_rows), "MAE history/history+5/last/last+5, gains incl. last-right/last-other",
          *[round(v, 6) for v in map(mean, zip(*daily))],
          "wins", sum(r[4] > 1e-6 for r in all_rows))
