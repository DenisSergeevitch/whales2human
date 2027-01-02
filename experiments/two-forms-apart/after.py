"""After the score, no plan. Rivals of "kept apart". Usage: python3 -I experiments/two-forms-apart/after.py codas.csv
Standard library only."""
import csv
import importlib.util
import math
import pathlib
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from itertools import combinations

spec = importlib.util.spec_from_file_location("apart", pathlib.Path(__file__).with_name("apart.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
a.calls(sys.argv[1])  # stops at another file
T = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"))]


def gaps(r):
    return [1000 * float(r["ICI%d" % i]) for i in range(1, min(int(r["nclicks"]), 10))]


def sort_k(rows, kind):
    """K of apart.py for any two kinds: kind(r) gives C, S or None. Days and files qualify by the same counts."""
    d = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if kind(r):
            d[r["grpvar"]][r["file"]].append(kind(r))
    out = []
    for files in d.values():
        n, big = Counter(x for f in files.values() for x in f), [f for f in files.values() if len(f) >= 3]
        if min(n["C"], n["S"]) >= 3 and len(big) >= 2 and len({x for f in big for x in f}) == 2:
            out.append(big)
    return out


def form(r):
    g = gaps(r)
    if r["nclicks"] != "4" or min(g) <= 0 or g[2] <= max(g[:2]):
        return None
    return "C" if g[0] + g[1] < 100 else "S" if g[0] + g[1] > 200 else None


def rank(v):
    return [sum(y < x for y in v) + (sum(y == x for y in v) - 1) / 2 for x in v]


def corr(x, y):
    x, y = rank(x), rank(y)
    mx, my = st.mean(x), st.mean(y)
    d = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / d


print("1. Do any two kinds of call keep apart like this? K for pairs of the authors' types with 30 calls or more and 5 days or more")
rng = random.Random(20261225)
for place, name in (("HEL", "east"), ("BAL", "west")):
    rows = [r for r in T if r["loc"] == place and min(gaps(r)) > 0]
    kinds = [k for k, n in Counter(r["codatype"] for r in rows).items() if n >= 30]
    pace = {k: st.median(math.log(st.mean(gaps(r))) for r in rows if r["codatype"] == k) for k in kinds}
    res = []
    for x, y in combinations(sorted(kinds), 2):
        d = sort_k(rows, lambda r: "C" if r["codatype"] == x else "S" if r["codatype"] == y else None)
        if len(d) >= 5:
            res.append((a.apart(d), x, y, len(d), abs(pace[x] - pace[y])))
    res.sort(reverse=True)
    print(f"  {name}: {len(res)} pairs, middle K {st.median(r[0] for r in res):+.2f}")
    print("    " + ", ".join(f"{x} and {y} {k:+.2f} ({n} days, pace {math.exp(s):.1f} times)" for k, x, y, n, s in res))
    real, hits = corr([r[4] for r in res], [r[0] for r in res]), 0
    for _ in range(4000):                      # the names of the types are dealt anew, pairs stay pairs
        v = kinds[:]
        rng.shuffle(v)
        new = dict(zip(kinds, (pace[k] for k in v)))
        hits += corr([abs(new[x] - new[y]) for _, x, y, *_ in res], [r[0] for r in res]) >= real - 1e-12
    print(f"    the more two types differ in pace, the more they keep apart: rank correlation {real:+.2f}, p {(hits + 1) / 4001:.3f}")

print("2. The other calls in the files of the 14 days: do they go with the form?")
days, unit = a.days(a.calls(sys.argv[1]))
files = defaultdict(lambda: defaultdict(list))
for r in T:
    if r["loc"] == "HEL" and r["grpvar"] in days:
        files[r["grpvar"]][r["file"]].append(r)
count, good, used = Counter(), 0, 0
for day in days:
    mid = defaultdict(list)
    for n, (file, rows) in enumerate(sorted(files[day].items()), 1):
        f = [form(r) for r in rows if form(r)]
        if len(f) < 3:
            continue
        s = "close" if f.count("C") > .8 * len(f) else "slow" if f.count("S") > .8 * len(f) else "mixed"
        count[s] += 1
        long = [sum(gaps(r)[:2]) for r in rows if int(r["nclicks"]) >= 5 and min(gaps(r)) > 0]
        if len(long) >= 2:
            mid[s].append(st.median(long))
        print(f"  day {day} file {n}: {s:5} {f.count('C')}/{f.count('S')}, longer calls {len(long)}" + (f", first two gaps {st.median(long):.0f} ms" if len(long) >= 2 else ""))
    if mid["close"] and mid["slow"]:
        used += 1
        good += st.mean(mid["slow"]) > st.mean(mid["close"])
        print(f"    -> first two gaps of longer calls, files of the close form {st.mean(mid['close']):.0f} ms, of the slow form {st.mean(mid['slow']):.0f} ms")
print("  files with over 80% of one form:", dict(count))
print(f"  longer calls open more slowly in the files of the slow form on {good} of {used} days")
