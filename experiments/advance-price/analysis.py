"""Which wait wins before the end, allowing a price for a premature alarm?"""
import csv
import sys
from collections import defaultdict, Counter
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "own-clicks"
WAIT = (100, 125, 150, 175, 200, 250, 300)
OPTIONS = WAIT + ("none",)
SEAS = ("gulf", "pacific")


def get(path, expected):
    buf = Path(path).read_bytes()
    assert sha256(buf).hexdigest() == expected
    data = defaultdict(list)
    for r in csv.DictReader(buf.decode("utf-8-sig").splitlines()):
        if r["deployment"] == "dep04_s9" and r["file"][:8] >= "20200402":
            continue
        r["us"] = int(Decimal(r["start"])*1000000)
        data[r["sea"], r["deployment"], r["file"]].append(r)
    return data


def roster():
    words = get(sys.argv[1], "779ad9f31743b83cd535c0918aebd5ec5155d030d81fa17103b6612b632455b9")
    calls = defaultdict(list)
    for i, sha in enumerate((
        "654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f",
        "ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5"
    ), 1):
        for key, rows in get(ROOT / f"calls-{i}.csv", sha).items():
            calls[key].extend(rows)
    for sea, expected in zip(SEAS, (3034, 1773)):
        n, linked, connected = 0, [], []
        for key, rows in words.items():
            if key[0] != sea:
                continue
            for w in rows:
                n += 1
                if w["kind"] != "table":
                    continue
                name = "e"+w["encounter"]
                block = {key[2][:8], name}
                for old in connected[:]:
                    if block & old:
                        connected.remove(old)
                        block.update(old)
                connected.append(block)
                matches = [c for c in calls[key] if abs(w["us"]-c["us"]) <= 2100]
                if len(matches) != 1 or sum(abs(r["us"]-w["us"]) <= 2100 for r in rows) != 1:
                    continue
                c = matches[0]
                gaps = [int(Decimal(x)*1000) for x in c["gaps_ms"].split()]
                if (any(w[k] != c[k] for k in ("start", "encounter", "clicks"))
                        or len(gaps)+1 != int(c["clicks"]) or min(gaps) <= 0):
                    continue
                t = list(accumulate(gaps, initial=0))
                curves = {}
                for wait in WAIT:
                    alert = int(Decimal(w[f"said_{wait}"])*1000000)
                    lo, point, hi = [sum(x > alert+s*(600+50*j) for j, x in enumerate(t))
                                     for s in (1, 0, -1)]
                    outcomes = [pay(k) for k in range(lo, hi+1)]
                    curves[wait] = pay(point), max(outcomes), min(outcomes)
                linked.append((name, curves))
        assert len(linked) == expected
        print(sea, "linked", len(linked), "omitted", n-len(linked))
        yield linked, n-len(linked), connected


def pay(k):
    # line intercept and slope with respect to p, ordered at p > 0
    return (1, 0) if k in (1, 2) else (0, -1) if k > 2 else (0, 0)


def scores(rows, how=0, by_enc=False, extra=0):
    sizes = Counter(e for e, _ in rows)
    out = {"none": (0, 0)}
    for w in WAIT:
        a, b = 0, 0
        for e, curve in rows:
            hits, early = curve[w][how]
            if by_enc:
                a += F(hits, sizes[e])
                b += F(early, sizes[e])
            else:
                a += hits
                b += early
        out[w] = a+extra, b
    return out


def winner(w, upper, lower):
    # Candidate vs each other option, separately on the two panels.
    lo, hi = F(0), None
    for good, bad in zip(upper, lower):
        a, b = good[w]
        for other in OPTIONS:
            if other == w:
                continue
            c, d = bad[other]
            if b == d:
                if a < c:
                    return None
                continue
            break_at = F(c-a, b-d)
            if b > d:
                lo = max(lo, break_at)
            else:
                hi = min(hi, break_at) if hi is not None else break_at
    return (lo, hi) if hi is None or lo <= hi else None


def winners(upper, lower=None):
    lower = upper if lower is None else lower
    return {w: result for w in OPTIONS if (result := winner(w, upper, lower))}


def verify(panels):
    hits = winners(panels)
    cut = {F(0), F(1, 4), F(1, 2), F(1), F(2)}
    for table in panels:
        for (a, b), (c, d) in combinations(table.values(), 2):
            if b != d and (q := F(c-a, b-d)) >= 0:
                cut.add(q)
    grid = sorted(cut)
    cut.update((x+y)/2 for x, y in zip(grid, grid[1:]))
    cut.add(grid[-1]+1)
    for price in sorted(cut):
        chosen = set(OPTIONS)
        for panel in panels:
            val = {k: a+price*b for k, (a,b) in panel.items()}
            chosen &= {k for k in val if val[k] == max(val.values())}
        assert chosen == {w for w, (lo, hi) in hits.items()
                          if lo <= price and (hi is None or price <= hi)}
    print("direct checks", len(cut))


def show(name, intervals):
    print(name)
    for w, (lo, hi) in intervals.items():
        print(w, f"{float(lo):.6f}", "inf" if hi is None else f"{float(hi):.6f}")


if __name__ == "__main__":
    samples = list(roster())
    base = [scores(data) for data, missing, blocks in samples]
    for sea, table in zip(SEAS, base):
        print(sea, "wait: (useful, premature, finished)")
        n = len(samples[SEAS.index(sea)][0])
        for w in WAIT:
            a, b = table[w]
            print(w, a, -b, n-a+b)
        show(sea, winners([table]))
        verify([table])
    show("joint", winners(base))
    print("exact joint", winners(base))
    verify(base)
    for price in (F(0), F(1, 4), F(1, 2), F(1), F(2)):
        for sea, panel in zip(SEAS, base):
            print("pay", price, sea, *(str(panel[k][0]+price*panel[k][1]) for k in OPTIONS))
    equal = [scores(data, by_enc=True) for data, _, _ in samples]
    show("equal encounters", winners(equal))
    verify(equal)
    upper, lower = [[scores(data, how) for data, _, _ in samples] for how in (1, 2)]
    show("possible outer", winners(upper, lower))
    show("guaranteed inner", winners(lower, upper))
    optimistic = [scores(data, 1, extra=n) for data, n, _ in samples]
    adverse = [{k: (a, b-n) if k != "none" else (0, 0)
                for k, (a,b) in scores(data, 2).items()} for data, n, _ in samples]
    show("all unlinked optimistic outer", winners(optimistic, adverse))
    for i, (data, _, blocks) in enumerate(samples):
        alternatives = []
        for block in blocks:
            rows = [r for r in data if r[0] in block]
            if not rows:
                continue
            sub = scores(rows)
            left = [{k: (a-sub[k][0], b-sub[k][1]) for k, (a,b) in base[i].items()}, base[1-i]]
            alternatives.append(winners(left))
        print(SEAS[i], "drop one block", len(alternatives), "joint options retained",
              {w: sum(w in result for result in alternatives) for w in OPTIONS})
