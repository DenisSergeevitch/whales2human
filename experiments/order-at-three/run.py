"""Exploratory calculation on published summaries. See plan.md for the estimand."""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
from fractions import Fraction

digests = {
    "coda-catalogue/codas-gulf.csv":
        "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "coda-catalogue/codas-pacific.csv":
        "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
}


def read(name):
    path = Path("experiments") / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
        raise ValueError("Input differs from plan: " + name)
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def groups(days):
    result = {}
    last = None
    for day in sorted(set(days)):
        if last is None or (date.fromisoformat(day) - date.fromisoformat(last)).days > 1:
            first = day
        result[day] = first
        last = day
    return result


def clear(sea):
    raw = read("coda-catalogue/codas-" + sea + ".csv")
    rows = []
    for x in raw:
        if x["grade"] != "clear" or not x["utc"]:
            continue
        rec = x["recorder"]
        day = x["utc"][:10]
        if (rec.endswith("_s9") and day >= "2020-04-02") or rec in {"kauai_a_01", "phr_a_05"}:
            continue
        n = int(x["nClicks"])
        gaps = tuple(round(float(x[f"ICI{i}"]) * 10000) for i in range(1, n))
        assert min(gaps) > 0
        rows.append((day, (rec, x["recording"]), float(x["start_s"]), x["coda"], gaps))
    block = groups(r[0] for r in rows)
    print(sea, "raw, retained, dates, blocks, clicks", len(raw), len(rows), len(block),
          len(set(block.values())), sum(len(r[-1]) + 1 for r in rows))
    return [(block[day], key, t, name, gaps) for day, key, t, name, gaps in rows]


def report(scores):
    # Rows hold a paired difference and its opportunity count separately.
    n = sum(s[0] for s in scores.values())
    a = sum(s[1] for s in scores.values())
    b = sum(s[2] for s in scores.values())
    print("block n observed reference")
    for day, (k, x, y) in sorted(scores.items()):
        print(day, k, f"{x:.5f} {y:.5f}")
    print("total", n, f"{a:.6f} {b:.6f}", "difference per opportunity", (a-b)/n)
    if len(scores) > 1:
        omit = {day: ((a-x)-(b-y))/(n-k) for day, (k, x, y) in scores.items()}
        print("omissions, extremal blocks", min(omit.values()), min(omit, key=omit.get),
              max(omit.values()), max(omit, key=omit.get))

def features(g):
    a, b = g[:2]
    c = ((a+b)//500, (10*abs(a-b))//(a+b))
    return c, (b > a) - (a > b)


sets = {sea: clear(sea) for sea in ("gulf", "pacific")}
for train, test in (("gulf", "pacific"), ("pacific", "gulf")):
    n, s = Counter(), Counter()
    for *_, g in sets[train]:
        cell, order = features(g)
        for key in (cell, (cell, order)):
            n[key] += 1
            s[key] += int(len(g) >= 5)
    scores = defaultdict(lambda: [0, 0., 0.])
    wins = Counter()
    print(train, "to", test)
    worst = (-2, None)
    independent = []
    for day, _, _, name, g in sets[test]:
        cell, order = key = features(g)
        p = (s[cell]+1)/(n[cell]+2)
        q = (s[key]+10*p)/(n[key]+10)
        y = int(len(g) >= 5)
        # Compare using exact rational scores to avoid counting numerical ties.
        base = Fraction(s[cell]+1, n[cell]+2)
        full = (s[key]+10*base)/(n[key]+10)
        delta = (full-base)*(full+base-2*y)
        independent.append(float(delta))
        wins["win" if delta < 0 else "loss" if delta > 0 else "tie"] += 1
        wins["six"] += y
        wins["no directional support"] += n[key] == 0
        worst = max(worst, (float(delta), name))
        scores[day][0] += 1
        scores[day][1] += (q-y)**2
        scores[day][2] += (p-y)**2
    assert abs(sum(independent)-sum(x-y for _,x,y in scores.values())) < 1e-9
    print(dict(wins), "largest increase and ID", worst)
    report(scores)
