"""Direct squared-error search for integer clocks, including boundary hits."""
from fractions import Fraction
from itertools import product

from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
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


def verify(g):
    # All interval values in integer units, each candidate period a fraction.
    scale = 10**max(3, *[-x.as_tuple().exponent for x in g])
    v = [int(x*scale) for x in g]
    low = scale*3//100
    best = None
    for t in product(range(1, 4), repeat=4):
        if t.count(1) < 2:
            continue
        d = sum(j*j for j in t)
        a = max(low*d, sum(x*j for x, j in zip(v, t)))
        error = Fraction(sum((d*x-j*a)**2 for x, j in zip(v, t)), d*d)
        candidate = error, sum(t), t, Fraction(a, d*scale)
        if best is None or candidate < best:
            best = candidate
    x = sorted(v)
    return "".join(map(str, best[2])), [Fraction(sum(v), 4*scale), Fraction(x[1]+x[2], 2*scale),
                                       Fraction(v[3], scale), best[3]]


with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
details = {(r["source"], int(r["line"])): r for r in rows}
assert len(details) == len(rows)
for source in ("S02", "S03"):
    daily = defaultdict(list)
    for line, day, g in read(Path(sys.argv[1]), source):
        if len(g) < 5 or min(g[:4]) < Decimal(".030") or g[4] <= 0:
            continue
        r = details.pop((source, line))
        m, periods = verify(g[:4])
        assert m == r["multiples"] and day == r["date"]
        assert periods == [Fraction(r[k]) for k in ("mean", "median", "last", "fit")]
        y = Fraction(g[4])
        hits = [int(min(abs(y-p), abs(y-2*p), abs(y-3*p))*100 <= 1) for p in periods]
        assert hits == [int(r["hit"+str(i)]) for i in range(1, 5)]
        daily[day].append(hits)
    print(source, sum(map(len, daily.values())), len(daily),
          *map(fmean, zip(*[list(map(fmean, zip(*v))) for v in daily.values()])))
assert not details
print(len(rows), "predictions agree")
