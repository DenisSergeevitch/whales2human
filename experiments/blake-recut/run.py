"""Exploratory calculation on published summaries. See plan.md for the estimand."""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from fractions import Fraction
from math import log, exp
from datetime import date
from statistics import median

digests = {
    "coda-new-places/also-in-the-project.csv":
        "c1304f83691f0ab99170f50ab487ecaaccbe71da62662a042d65e4d8830b9d6b",
    "caller-place/calls.csv":
        "8808946a1dfa7e581f461450684c252a71b22a1aae9f757e67430b892c3c0a62",
}


def read(name):
    path = Path("experiments") / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
        raise ValueError("Input differs from plan: " + name)
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))

def tick(x):
    return round(float(x)*10000)


def slow(g):
    if not 6 <= len(g) <= 9:
        return False
    m = median(g[:-2])
    a,b,c = g[-3:]
    head = g[:-3]
    hit = (log(max(head)/min(head)) < .3 and
           2*c >= 3*m and 10*b >= 11*m and c > b and 100*b > 97*a)
    # Repeat with rational normalized gaps, checking every head pair.
    u,v,w = (Fraction(x)/Fraction(m) for x in (a,b,c))
    assert hit == (all(x < exp(.3)*y for x in head for y in head)
                   and w >= Fraction(3,2) and v >= Fraction(11,10)
                   and w > v > Fraction(97,100)*u)
    return hit


rows, earlier = map(read, digests)
cat = [x for x in rows if x["project_list"] == "T-3312"]
times = [[tick(t) for t in r["times"].split()] for r in earlier]
matches = defaultdict(list)
degree = Counter()
for i,x in enumerate(cat):
    for j,y in enumerate(earlier):
        if (x["recorder"] == y["recorder"] and x["recording"].split(".")[-1] == y["recording"]
                and abs(tick(x["start_s"])-times[j][0]) <= 50):
            matches[i].append(j)
            degree[j] += 1
scores = defaultdict(Counter)
example, delta, unique = None, 0, 0
for i,js in matches.items():
    if len(js) != 1 or degree[js[0]] != 1:
        continue
    unique += 1
    x, t = cat[i], times[js[0]]
    g = [tick(x[f"ICI{k}"]) for k in range(1,int(x["nClicks"]))]
    h = [b-a for a,b in zip(t,t[1:])]
    assert min(g) > 0 and min(h) > 0
    if not (6 <= len(g) <= 9 or 6 <= len(h) <= 9):
        continue
    flags = (slow(g), slow(h))
    day = scores[x["date"]]
    day["both" if all(flags) else "catalogue" if flags[0] else "earlier" if flags[1] else "neither"] += 1
    day["changes"] += len(g) != len(h)
    delta = max(delta, abs(sum(h)-sum(g)))
    if flags[0] != flags[1] and not example:
        example = (x["coda"], js[0]+2, flags)
print("all overlap, T-3312, earlier, any, unique", len(rows), len(cat), len(earlier), len(matches), unique)
print("max span change ms", delta/10, "discordant ID, earlier CSV line, flags", example)
blocks = defaultdict(Counter)
last = None
for d in sorted(scores):
    if last is None or (date.fromisoformat(d)-date.fromisoformat(last)).days > 1:
        first = d
    blocks[first].update(scores[d])
    last = d
print("block, both, catalogue only, earlier only, neither, changed count")
for d,s in sorted(blocks.items()):
    print(d, *(s[k] for k in ("both","catalogue","earlier","neither","changes")))
all_scores = sum(blocks.values(), Counter())
print(dict(all_scores))
for d in [None]+sorted(blocks):
    s = all_scores-blocks.get(d,Counter())
    n = s["both"]+s["catalogue"]+s["earlier"]
    print("omit", d, "intersection/union", s["both"], n, s["both"]/n if n else "NA")
