"""Independent replay of the two pooled panels from the compressed CSVs."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from sys import argv
import csv
import gzip


def read(base):
    groups = defaultdict(dict)
    for side in ("odd", "even"):
        with gzip.open(Path(base)/side/"planted.csv.gz", "rt") as stream:
            for r in csv.DictReader(stream):
                k = r["recording"]
                j = Fraction(r["level"] or 0)
                assert j not in groups[k]
                groups[k][j] = (r["donor"], Fraction(r["score"]), Fraction(r["off"]))
    donors = defaultdict(list)
    for levels in groups.values():
        assert len(levels) == 4
        d, = {x[0] for x in levels.values()}
        # highest bit is the no-addition response
        mask = sum(int(5*x >= 18 and y <= 5) << (3-i)
                   for i, (_, x, y) in enumerate(levels[k] for k in sorted(levels)))
        donors[d].append(mask)
    return list(donors.values())


def costs(groups):
    # For each exact error total store a bit vector of reachable host counts.
    # Shift once per donor by its multiplicity when its nominal threshold passes.
    ways = {0: 1}
    for g in groups:
        nxt = defaultdict(int)
        for y in (0, 1, 3, 7):
            extra = sum(((7 if x & 8 else y) ^ (x & 7)).bit_count() for x in g)
            for v, bits in ways.items():
                nxt[v+extra] |= bits << (len(g) if y & 2 else 0)
        ways = nxt
    n = sum(map(len, groups))
    out = []
    for e in (min(ways), min(ways)+1, min(ways)+(n+9)//10):
        support = 0
        for v, bits in ways.items():
            if v <= e:
                support |= bits
        lo = (support & -support).bit_length()-1
        hi = support.bit_length()-1
        assert support.bit_count() == hi-lo+1
        out.append((e, lo, hi))
    return out


def check(path, expected):
    donors = read(path)
    hosts = [[x] for group in donors for x in group]
    totals = Counter(x for x, in hosts)
    print("Recount patterns", " ".join(f"{k:04b}={v}" for k, v in sorted(totals.items())))
    print("Monotonicity violations", sum(v for k,v in totals.items() if k not in {0,1,3,7,15}))
    single, shared = costs(hosts), costs(donors)
    assert (single, shared) == expected
    print("Cost / min / max, per host", single, "per donor", shared)
    # Count omitted hosts with incompatible full response strings.
    whole = sum(len(g)-max(g.count(k) for k in (0,1,3,7))
                for donor in donors if (g := [x for x in donor if x<8]))
    assert all(x == 15 for x, in hosts if x >= 8)
    print("Incompatible complete hosts", whole)
    negative = [[x for x in g if x < 8] for g in donors]
    print("Repeated donors among negatives", sum(len(g)>1 for g in negative))
    print("Minimum disagreements at each nominal level",
          *(sum(min(t:=sum(bool(mask & k) for mask in g), len(g)-t)
                for g in negative) for k in (4, 2, 1)))


if __name__ == "__main__":
    blake = [(1,174,195), (2,173,196), (24,151,218)]
    check(argv[1], (blake, blake))
    check(argv[2], ([(0,115,136), (1,114,137), (15,100,149)],
                    [(5,119,137), (6,116,139), (20,100,150)]))
