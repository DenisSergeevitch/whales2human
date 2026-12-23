"""Independent assignment check by the sign of the log contrast."""

from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import fmean
import sys


def read(root, code):
    pacific = code == "S02"
    name = "pacific_coda_data.csv" if pacific else "codasp.galapagos.20260423.csv"
    digest = ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf" if pacific else
              "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d")
    path = root / code / name
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig") as f:
        data = csv.reader(f)
        next(data)
        for i, row in enumerate(data, 2):
            try:
                d = datetime.strptime(row[6] if pacific else row[12],
                                      "%Y-%m-%d" if pacific else "%Y%m%d").date()
            except ValueError:
                continue
            g = row[12:11+int(row[10])] if pacific else row[13:]
            yield i, str(d), [Decimal(v or "0") for v in g]


def credit(a, b, u, v):
    # Difference of squared costs factors into the two log contrasts.
    diff = log(a/b)*log((u[4]*u[5])/(v[4]*v[5]))
    return .5 if abs(diff) <= 1e-12 else float(diff > 0)


with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
details = {(r["source"], r["rounded"], r["first_line"]): r for r in rows}
assert len(details) == len(rows)
for code in ("S02", "S03"):
    for rounded in ("0", "1"):
        groups, daily = defaultdict(list), defaultdict(list)
        for i, d, g in read(Path(sys.argv[1]), code):
            if rounded == "1":
                g = [v.quantize(Decimal(".001")) for v in g]
            size = next((j for j, v in enumerate(g) if v <= 0), len(g))
            if size >= 6:
                groups[d, size].append((sorted(g[:3])[1], i, g))
        for (d, size), group in groups.items():
            order = iter(sorted(group))
            for (a, i, u), (b, j, v) in zip(order, order):
                r = details.pop((code, rounded, str(i)))
                assert (str(j), d, str(size)) == (r["second_line"], r["date"], r["gaps"])
                assert int(r["similar"]) == int(b/a <= Decimal("1.25"))
                scores = [credit(x, y, u, v) for x, y in [(a,b), (u[2],v[2]), (u[0],v[0])]]
                assert scores == [float(r[k]) for k in ("median", "third", "first")]
                daily[d].append(scores)
        print(code, rounded, sum(map(len, daily.values())), len(daily),
              *map(fmean, zip(*[list(map(fmean, zip(*v))) for v in daily.values()])))
assert not details
print(len(rows), "assignments checked")
