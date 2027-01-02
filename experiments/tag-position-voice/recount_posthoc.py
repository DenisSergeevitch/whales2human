"""POST HOC, 2026-12-26, after an independent review. Second program (same agent as score.py),
written from the words of plan.md; imports neither score.py nor recount.py. Standard library.
Usage: python3 -I recount_posthoc.py S19A.csv > recount_posthoc.txt

Click times in the table have four decimals, so many delay differences fall exactly on a
limit (0.5 or 1.5 ms). score.py decides those with binary floating point. This program reads
every number as an exact fraction, so "<= 0.5" and ">= 1.5" mean what the plan says. It
recomputes P1 to P5 and the verdict, and the counts that posthoc.py adds after the review.
"""
import csv
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import comb

MONTHS = {"מרץ": 3, "אפריל": 4, "מאי": 5}


def mid(v):
    v = sorted(v)
    k = len(v)
    return v[k // 2] if k % 2 else (v[k // 2 - 1] + v[k // 2]) / 2


class Coda:
    def __init__(self, i, r):
        d, m, y = r["Date"].split("-")
        self.i, self.tag, self.day = i, r["Tag"], (int(y), MONTHS.get(m) or int(m), int(d))
        self.n, self.t = int(float(r["nClicks"])), F(r["TsTo"])
        self.gaps = [F(r[f"ICI{k}"] or "0") for k in range(1, min(self.n - 1, 40) + 1)]
        v = [F(r[f"IPI{k}"] or "0") for k in range(1, 41)]
        v = [x for x in v if x > 0]
        self.ipi = mid(v) if v else None
        self.end = self.t + sum(g for g in self.gaps if g > 0)
        self.wearer = r["Focal"] in ("1", "1.0")


class Link:
    def __init__(self, a, b):
        self.a, self.b, self.t, self.raw = a, b, a.t, a.t - b.t
        self.label = {(True, False): "A", (False, True): "B", (True, True): "both"}.get((a.wearer, b.wearer), "none")


def link(A, B):
    c = [(a, b) for a in A if a.n >= 3 and len(a.gaps) == a.n - 1 for b in B
         if b.n == a.n and all(abs(x - y) <= F("0.002") for x, y in zip(a.gaps, b.gaps))]
    if not c:
        return []
    bins = Counter((a.t - b.t) // F("0.5") for a, b in c)
    centre = min(k for k, v in bins.items() if v == max(bins.values())) * F("0.5") + F("0.25")
    c = [(a, b) for a, b in c if abs(a.t - b.t - centre) <= 1]
    ka, kb = Counter(a.i for a, _ in c), Counter(b.i for _, b in c)
    return sorted((Link(a, b) for a, b in c if ka[a.i] == 1 and kb[b.i] == 1), key=lambda x: x.t)


days = defaultdict(lambda: defaultdict(list))
with open(sys.argv[1], newline="") as f:
    for i, r in enumerate(csv.DictReader(f)):
        c = Coda(i, r)
        days[c.day][c.tag].append(c)
pairs = {}
for day, tags in days.items():
    best = []
    for x, y in combinations(sorted(tags), 2):
        L = link(tags[x], tags[y])
        best = L if len(L) >= 10 and len(L) > len(best) else best
    if best:
        pairs[day] = best
for L in pairs.values():
    for x in L:
        x.med = (x.raw - mid([y.raw for y in L if abs(y.t - x.t) <= 600])) * 1000
        x.plain = x.raw * 1000


def spacing(x, agree):
    p, q = x.a.ipi, x.b.ipi
    return (p + q) / 2 if p is not None and q is not None and abs(p - q) <= agree else None


def score(same, other, own_s=30, other_s=60, agree="0.15", delay="med"):
    same, other, agree, out = F(same), F(other), F(agree), []
    for day, L in pairs.items():
        p = [spacing(x, agree) for x in L]
        for i, c in enumerate(L):
            near = [(j, abs(getattr(L[j], delay) - getattr(c, delay)), c.t - L[j].t) for j in range(i) if 0 < c.t - L[j].t <= 120]
            own = [j for j, d, s in near if p[j] is not None and d <= same and s <= own_s]
            oth = [j for j, d, s in near if p[j] is not None and d >= other and s <= other_s]
            if p[i] is None or not own or not oth or abs(p[own[-1]] - p[oth[-1]]) < F("0.10"):
                continue
            o, x = own[-1], oth[-1]
            anyc = [j for j, d, s in near if s <= other_s and (d <= same or d >= other)]
            last_other = abs(getattr(L[anyc[-1]], delay) - getattr(c, delay)) >= other
            out.append(dict(day=day, ids={(day, i), (day, o), (day, x)}, right=abs(p[i] - p[o]) < abs(p[i] - p[x]),
                            caller=L[o].t > L[x].t, last_other=last_other, labels=(c.label, L[o].label)))
    return out


def groups(res):
    g = []
    for r in res:
        hit = [x for x in g if x[0] & r["ids"]]
        g = [x for x in g if not x[0] & r["ids"]] + [(set.union(r["ids"], *(x[0] for x in hit)), sum((x[1] for x in hit), []) + [r])]
    return [x[1] for x in g]


def limits(g, value, draws=10000):
    rnd, v = random.Random(41), []
    tot = [(sum(value(r) for r in x), len(x)) for x in g]
    for _ in range(draws):
        s = rnd.choices(tot, k=len(tot))
        v.append(sum(a for a, _ in s) / sum(b for _, b in s))
    v.sort()
    return v[draws // 40], v[draws - draws // 40 - 1]


def line(res):
    q = [r for r in res if not r["caller"]]
    return (f"cases {len(res)} on {len({r['day'] for r in res})} dates; spacing {sum(r['right'] for r in res)}, last readable caller"
            f" {sum(r['caller'] for r in res)}; other place last by readable calls {len(q)} (spacing {sum(r['right'] for r in q)}),"
            f" by all linked calls {sum(r['last_other'] for r in res)} (spacing {sum(r['right'] for r in res if r['last_other'])})")


print("links " + ", ".join(f"{'-'.join(map(str, d))} {len(L)} (readable {sum(spacing(x, F('0.15')) is not None for x in L)})" for d, L in sorted(pairs.items())))
n = sum(1 for L in pairs.values() for i, c in enumerate(L) for e in L[:i] if c.t - e.t <= 60 and abs(c.med - e.med) in (F("0.5"), F("1.5")))
m = sum(1 for L in pairs.values() for i, c in enumerate(L) for e in L[:i] if c.t - e.t <= 60)
print(f"pairs of links at most 60 s apart {m}, of these exactly on a limit (0.5 or 1.5 ms) {n}")
print("planned limits 2 / 6 ms: " + line(score("2", "6")))
R = score("0.5", "1.5")
print("R1 limits 0.5 / 1.5 ms: " + line(R))
for d in sorted(pairs):
    print("   " + "-".join(map(str, d)) + ": " + line([r for r in R if r["day"] == d]))
g = groups(R)
k, n = sum(r["right"] for r in R), len(R)
lo, hi = limits(g, lambda r: r["right"])
dlo, dhi = limits(g, lambda r: r["right"] - r["caller"])
q = [r["right"] for r in R if not r["caller"]]
pv = sum(comb(len(q), j) for j in range(sum(q), len(q) + 1)) / 2 ** len(q)
big = Counter(r["day"] for r in R).most_common(1)[0][0]
rest = [r["right"] - r["caller"] for r in R if r["day"] != big]
P = [n >= 30 and len({r["day"] for r in R}) >= 3, k / n >= .75 and lo > .6, dlo > 0,
     len(q) >= 10 and sum(q) / len(q) >= .7 and pv <= .05, sum(rest) > 0]
print(f"   groups {len(g)}; spacing {k / n:.3f} ({lo:.3f} to {hi:.3f}); minus last caller"
      f" {sum(r['right'] - r['caller'] for r in R) / n:+.3f} ({dlo:+.3f} to {dhi:+.3f}); without the largest date {sum(rest)} of {len(rest)}")
print("   " + " ".join(f"P{i + 1} {x}" for i, x in enumerate(P)) + "; verdict: "
      + ("UNDECIDED (too few cases)" if not P[0] else "PASSES" if all(P) else "FAILS"))
opp = [r for r in R if set(r["labels"]) == {"A", "B"}]
eq = [r for r in R if r["labels"] in (("A", "A"), ("B", "B"))]
print(f"   target and own-place call with opposite single wearer labels: {len(opp)} cases, spacing right {sum(r['right'] for r in opp)};"
      f" same single label: {len(eq)} cases, spacing right {sum(r['right'] for r in eq)}")
print("no clock median, 0.5 / 1.5 ms: " + line(score("0.5", "1.5", delay="plain")))

print("overlapping codas (on either tag), delay difference <= 0.5 / between / >= 1.5 ms")
for d, L in sorted(pairs.items()):
    v = [abs(x.med - y.med) for x, y in combinations(L, 2)
         if (x.a.t < y.a.end and y.a.t < x.a.end) or (x.b.t < y.b.end and y.b.t < x.b.end)]
    s = sum(z <= F("0.5") for z in v), sum(z >= F("1.5") for z in v)
    print(f"   {'-'.join(map(str, d))}: {len(v)} pairs, {s[0]} / {len(v) - sum(s)} / {s[1]}")
print("single wearer labels against the delay sign beyond 0.5 ms: agree / decided, A-only then B-only")
for d, L in sorted(pairs.items()):
    s = {z: Counter((x.med > 0) - (x.med < 0) for x in L if x.label == z and abs(x.med) > F("0.5")) for z in "AB"}
    print(f"   {'-'.join(map(str, d))}: {s['A'][-1]} / {sum(s['A'].values())}, {s['B'][1]} / {sum(s['B'].values())}")

print("54 settings (0.3/1, 0.5/1.5, 1/3, 2/6 as in sensitivity.py, and 1/4, 3/10 from the plan)")
grid = {}
for lim in (("0.3", "1"), ("0.5", "1.5"), ("1", "3"), ("1", "4"), ("2", "6"), ("3", "10")):
    for w in ((15, 30), (30, 60), (60, 120)):
        for ag in ("0.10", "0.15", "0.25"):
            grid[lim, w, ag] = score(*lim, *w, ag)
print("   same other ownwin otherwin (agreement 0.15) | cases dates | spacing, last readable caller | other place last: spacing")
for (lim, w, ag), r in grid.items():
    if ag == "0.15":
        q = [x["right"] for x in r if not x["caller"]]
        print(f"   {lim[0]} {lim[1]} {w[0]} {w[1]} | {len(r)} {len({x['day'] for x in r})} | {sum(x['right'] for x in r)}"
              f" {sum(x['caller'] for x in r)} | {sum(q)}/{len(q)}")
full = [r for r in grid.values() if r]
print(f"   settings with cases {len(full)}; spacing ahead in {sum(sum(x['right'] - x['caller'] for x in r) > 0 for r in full)}, equal in"
      f" {sum(sum(x['right'] - x['caller'] for x in r) == 0 for r in full)}, last caller ahead in"
      f" {sum(sum(x['right'] - x['caller'] for x in r) < 0 for r in full)}; other place last by readable calls at most"
      f" {max(sum(not x['caller'] for x in r) for r in full)}")

print("added after the second review: stages from readable targets to scored cases, exact limits")
stage, both = Counter(), []
for day, L in pairs.items():
    p = [spacing(x, F("0.15")) for x in L]
    for i, c in enumerate(L):
        if p[i] is None:
            continue
        o = [j for j in range(i) if p[j] is not None and 0 < c.t - L[j].t <= 30 and abs(L[j].med - c.med) <= F("0.5")]
        x = [j for j in range(i) if p[j] is not None and 0 < c.t - L[j].t <= 60 and abs(L[j].med - c.med) >= F("1.5")]
        if o and x:
            both.append((abs(p[o[-1]] - p[x[-1]]) < F("0.10"), day))
        else:
            stage["no other-place call" if o else "no own-place call" if x else "neither"] += 1
print(f"   readable {sum(stage.values()) + len(both)}: " + ", ".join(f"{k} {stage[k]}" for k in ("no other-place call", "no own-place call", "neither"))
      + f", both {len(both)} on {len({d for _, d in both})} dates, of these too alike {sum(a for a, _ in both)}, scored {sum(not a for a, _ in both)}")
print("   singly labelled links at most 60 s apart, place class same / between / other")
for eq in (True, False):
    out = []
    for d, L in sorted(pairs.items()):
        v = [abs(a.med - b.med) for a, b in combinations(L, 2) if b.t - a.t <= 60 and a.label in "AB" and b.label in "AB" and (a.label == b.label) == eq]
        out.append((sum(z <= F("0.5") for z in v), sum(F("0.5") < z < F("1.5") for z in v), sum(z >= F("1.5") for z in v)))
    out.append(tuple(map(sum, zip(*out))))
    print(f"   {'equal' if eq else 'opposite'} labels: " + "; ".join(f"{n} {a} / {b} / {c}" for n, (a, b, c) in
                                                                   zip(["-".join(map(str, d)) for d in sorted(pairs)] + ["all"], out)))
