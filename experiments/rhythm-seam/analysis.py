import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    return good


def turn(g):
    k = g.index(min(g))
    return (0 < k < len(g)-1 and 4 * max(g) >= 5 * min(g)
            and all(a > b for a, b in zip(g[:k], g[1:]))
            and all(a < b for a, b in zip(g[k:], g[k+1:])))


from itertools import permutations
from math import factorial
from statistics import mean


def control(g):
    m = len(g)
    rotations = sum(turn(g[j:] + g[:j]) for j in range(m))
    # Removing one cyclic edge leaves the consecutive signs on the path.
    signs = "".join("d" if a>b else "u" if a<b else "t" for a,b in zip(g,g[1:]+g[:1]))
    cuts = [signs[j+1:]+signs[:j] for j in range(m)]
    expected = sum(c.startswith("d") and c.endswith("u") and "ud" not in c
                   and "t" not in c for c in cuts) if 4*max(g) >= 5*min(g) else 0
    assert rotations == expected
    orders = 0
    if 4*max(g) >= 5*min(g):
        orders = 2**(m-1)-2 if len(set(g)) == m else sum(map(turn, permutations(g)))
    return int(turn(g)), rotations/m, orders/factorial(m)


def compare(rows, show=False):
    cells = defaultdict(list)
    for _, n, grade, values in rows:
        cells[n, grade].append(values)
    diffs = []
    for n in (6, 7, 8):
        c, p = cells[n,"clear"], cells[n,"piece of a row"]
        if show:
            for label, group in [("clear", c), ("pieces", p)]:
                print(n, label, len(group), "actual, expected cyclic and shuffled counts",
                      [round(sum(s), 3) for s in zip(*group)])
        if c and p:
            excess = lambda cell: mean(a-b for a,b,_ in cell)
            diffs += [excess(c)-excess(p)] * len(c)
    return mean(diffs), len(diffs)


for ocean in ["gulf", "pacific"]:
    data = catalogue(ocean, True)
    kept = [(r["block"],r["n"],r["grade"],control(r["g"])) for r in data
            if 6 <= r["n"] <= 8 and r["grade"] in ("clear","piece of a row")]
    print("excluded by length or grade",len(data)-len(kept))
    cc = [a-b for _,_,g,(a,b,_) in kept if g=="clear"]
    print("clear, excess",len(cc),round(mean(cc),6))
    effect, nrows = compare(kept,True)
    print("difference",round(effect,6),"on",nrows, "clear rows")
    omit = []
    for block in sorted({r[0] for r in kept}):
        remain = [r for r in kept if r[0] != block]
        delta, _ = compare(remain)
        omit.append((round(delta,6), block))
        print(block, "rows",len(kept)-len(remain),"omitting block",round(delta,6))
    print("omit range",min(omit),max(omit))
