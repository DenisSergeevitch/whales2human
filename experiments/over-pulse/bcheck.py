"""Recount blind overlap issues from #3479 using binary masks."""
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
R = runpy.run_path(str(HERE.parent / "hear-overlap-crossview/run.py"))


def pulse(s):
    try:
        x = Decimal(s)
    except InvalidOperation:
        return None
    if x.is_finite() and x > Decimal("2.72") and x != 65535:
        return int((x * 120).to_integral_value(rounding=ROUND_HALF_UP))


def spread(v):
    x = sorted(v)
    h = len(x) // 2
    return sum(x[-h:]) - sum(x[:h])


def tempo(v):
    return sum(abs(a - 2*b + c) for a,b,c in zip(v,v[1:],v[2:]))


def optimum(v, cost):
    n = len(v)
    best = None
    for mask in range(1, 1 << n, 2):
        if not 3 <= mask.bit_count() <= n-3 or mask & (mask+1) == 0:
            continue  # initial run of ones means disjoint spans
        left = [i for i in range(n) if mask >> i & 1]
        right = [i for i in range(n) if not mask >> i & 1]
        value = cost([v[i] for i in left]) + cost([v[i] for i in right])
        if best is None or value < best:
            best = value
            split = frozenset((frozenset(left), frozenset(right)))
        elif value == best:
            split = None
    whole = cost(v)
    return (Fraction(whole-best,whole) if whole else 0),split


def evaluate(cl, rows, raw):
    out = {}
    if not 6 <= len(cl["t"]) <= 16:
        return out
    clicks = sorted((round(float(t)*10**6), k, j)
                    for k in cl["rows"] for j,t in enumerate(rows[k]["clicks"],1))
    t = [x for x,k,j in clicks]
    if len(set(t)) < len(t):
        return out
    p = [pulse(raw[k][f"IPI{j}"]) for x,k,j in clicks]
    score, split = optimum(t,tempo)
    if split:
        hit = split == cl["truth"]
        out.update(timing=(score,hit), count=(len(t),hit),
                   gap=(max(a-b for a,b in zip(t,t[1:])),hit))
    if None not in p:
        score, split = optimum(p,spread)
        if split:
            out["pulse"] = score,split == cl["truth"]
    return out


def cases(path):
    _, rows, _ = R["load"](path)
    with path.open(newline="") as f:
        raw = list(csv.DictReader(f))
    for role in ("DEV","HELD"):
        ok = defaultdict(set)
        for a,b in R[role]:
            lag = R["offset"](rows,a,b)[0]
            for x,y,z in [(a,b,lag),(b,a,-lag)]:
                ok[x].update(k for k,v in R["outcomes"](rows,x,y,z).items() if v=="same")
        for tag,good in ok.items():
            for cl in R["clusters"](rows,tag):
                if all(k in good and rows[k]["maxici"] <= 1 for k in cl["rows"]):
                    yield role,tag[:5],R["ctype"](rows,cl),evaluate(cl,rows,raw)


if __name__ == "__main__":
    data = list(cases(Path(sys.argv[1])))
    groups = sorted({row[:3] for row in data})
    for method in ("timing","count","gap","pulse"):
        scores = sorted([s[method][0] for r,d,c,s in data
                         if r=="DEV" and c=="single" and method in s],reverse=True)
        cut = scores[2] if len(scores)>=3 else float("-inf")
        print(method,cut)
        for role,date,kind in groups + [("HELD","all","all")]:
            subset = [s for r,d,c,s in data if r==role and (date=="all" or (d,c)==(date,kind))]
            supported = [s[method] for s in subset if method in s]
            issued = [hit for score,hit in supported if score>cut]
            print(role,date,kind,len(subset),len(supported),len(issued),sum(issued))
