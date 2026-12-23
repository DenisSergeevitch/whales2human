"""Independent T-869 check of 0.5 ms bounds using subset transitions."""
import csv
import sys
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

E = 500000


@lru_cache(None)
def limits(g):
    # A subset fraction increases by enlarging each selected gap and
    # decreasing unselected gaps. Only selected/unselected transitions
    # matter at interior clicks. The two ends also change total duration.
    low, high = [], []
    for bits in list(product((0, 1), repeat=4))[1:-1]:
        mass = sum(a*b for a,b in zip(bits, g))
        steps = sum(a != b for a,b in zip(bits, bits[1:]))
        ends = bits[0]+bits[-1]
        for e, out in ((-E, low), (E, high)):
            out.append(F(mass+(steps+ends)*e, sum(g)+(2*ends-2)*e))
    return low, high


def distance(x, y):
    lo, hi = limits(x)
    a, b = limits(y)
    return max(i-j for i,j in zip(lo,b)), max(i-j for i,j in zip(hi,a))


def result(g, bank):
    def edge(x):
        return tuple(map(min, zip(*(distance(x,h) for h in bank))))
    p, q = edge(g[:4])
    r, s = edge(g[1:])
    eps = F(1, 2*10**12)
    return "F" if q+eps < r else "L" if s+eps < p else "?"


def check(area, path, cases):
    banks = defaultdict(list)
    calls = {}
    with open(path, encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if area == "DOM":
                if int(r["codaNUM2018"]) > 4930:
                    continue
                d = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                name, n = r["Unit"], int(r["nClicks"])
            else:
                if r["loc"] != area:
                    continue
                d = datetime.strptime(r["date"], "%m/%d/%Y").date()
                name, n = area, int(r["nclicks"])
            if n not in (5, 6):
                continue
            gaps = tuple(round(float(r[f"ICI{k}"])*10**9) for k in range(1, n))
            if min(gaps) <= 0:
                continue
            if n == 5:
                banks[name,d].append(gaps)
            else:
                calls[line] = name,d,gaps
    hits = 0
    for line, (name,d,g) in calls.items():
        earlier = [day for key,day in banks if key == name and day < d]
        if not earlier:
            continue
        bank = banks[name,max(earlier)]
        assert min(map(min, bank+[g])) > 2*E
        orig, rev, f, r, witness = cases[area,line]
        assert f == result(g, bank)
        assert r == result(g, [h[::-1] for h in bank])
        def direct(x):
            def closest(v):
                return min(sum(abs(a/sum(v)-b/sum(h)) for a,b in zip(v,h)) for h in bank)
            return closest(x[1:])-closest(x[:4])
        assert (1 if orig == "F" else -1)*direct(g) > 1e-12
        if witness != ".":
            t = [E if z=="+" else -E for z in witness]
            alt = [v+b-a for v,a,b in zip(g,t,t[1:])]
            assert (1 if orig == "F" else -1)*direct(alt) < -1e-12
        hits += 1
    assert hits == sum(k[0] == area for k in cases)
    print(area, hits, "checked")


if __name__ == "__main__":
    with open(sys.argv[3]) as stream:
        records = {(a[1], int(a[4])): a[5:] for a in map(str.split, stream) if a[0]=="case"}
    for area in ["DOM", "HEL", "BAL"]:
        check(area, sys.argv[1 if area=="DOM" else 2], records)
