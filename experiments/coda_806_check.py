"""T-806 cross-check. Refilter for each target and weight each loss explicitly."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, islice
from pathlib import Path
from statistics import median
import re
import sys

import openpyxl


def rows(path):
    if sha256(path.read_bytes()).hexdigest() != "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29":
        raise ValueError("Expected pinned workbook")
    f = openpyxl.load_workbook(path, read_only=True, data_only=True)
    it = f["allcodas"].values
    keys = next(it)
    complete = []
    for z in islice(it, 4930):
        r = dict(zip(keys, z))
        n = r["nClicks"]
        gaps = tuple(round(r["ICI"+str(j)]*10000000) for j in range(1, n))
        assert all(i > 0 for i in gaps)
        label = r["ELKI2name"].strip().split()[-1] if n == 5 else None
        complete.append((r["Date"], r["Unit"], r["IDN"], r["REC"], gaps, label))
    f.close()
    copies = Counter((a[0], a[4]) for a in complete)
    return [x for x in complete if copies[x[0], x[4]] == 1 and re.fullmatch("[0-9]{4}", str(x[2]))]


def explicit(items):
    # date / unit / code or file / target
    nd = len({d for d, u, i, s in items})
    nu = Counter(d for d, u in {(x[0], x[1]) for x in items})
    ni = Counter((d, u) for d, u, i in {x[:3] for x in items})
    nt = Counter(x[:3] for x in items)
    print(len(items), nd, [round(sum(s[j]/(nd*nu[d]*ni[d,u]*nt[d,u,i])
                                      for d, u, i, s in items), 8) for j in range(len(items[0][-1]))])


def verify(data):
    for h in (1, 2, 3):
        values = [x for x in data if h == 1 or (h == 2 and x[-1] not in (None, "NOISE"))
                  or (h == 3 and x[-1] == "1+1+3")]
        comparisons = []
        for d, u, w, rec, gaps, label in values:
            ref = [v for v in values if v[0] < d and v[1] == u]
            same = [v for v in ref if v[2] == w]
            rest = [v for v in ref if v[2] != w]
            if min(len(same), len(rest)) < 3:
                continue
            losses = []
            for pool in (same, rest, ref):
                if h == 1:
                    loss = (sum(len(v[4]) == 4 for v in pool)/len(pool) - (len(gaps) == 4))**2
                elif h == 2:
                    counts = Counter(v[-1] for v in pool)
                    loss = 1 - 2*counts[label]/len(pool) + sum(v*v for v in counts.values())/len(pool)**2
                else:
                    loss = abs(sum(gaps)-median(sum(v[4]) for v in pool))/10000000
                losses.append(loss)
            comparisons.append((d, u, w, losses))
        explicit(comparisons)

    comparisons = []
    for d, u, rec in sorted({(x[0], x[1], x[3]) for x in data}):
        codes = {v[2] for v in data if v[3] == rec}
        errors = {}
        for w in codes:
            seq = [v for v in data if v[1:3] == (u, w)]

            def residual(day, name=None):
                a = [v for v in seq if v[0] < day]
                b = [v for v in seq if v[0] == day and (name is None or v[3] == name)]
                if len(a) >= 3 and len(b) >= 2:
                    return sum(len(v[4]) == 4 for v in b)/len(b) - sum(len(v[4]) == 4 for v in a)/len(a)

            now = residual(d, rec)
            old = [residual(day) for day in sorted({v[0] for v in seq if v[0] < d}) if residual(day) is not None]
            if old and now is not None:
                errors[w] = now, old[-1]
        for (a, b), (c, e) in combinations(errors.values(), 2):
            comparisons.append((d, u, rec, (a*c, (a*e+b*c)/2)))
    explicit(comparisons)


if __name__ == "__main__":
    verify(rows(Path(sys.argv[1])))
