"""Exploratory calculation on published summaries. See plan.md for the estimand."""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
from itertools import combinations, groupby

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

for sea in ("gulf", "pacific"):
    cells = defaultdict(list)
    excluded = Counter()
    for block, key, t, name, g in clear(sea):
        if len(g) not in (6, 7):
            excluded["length"] += 1
        elif g.count(min(g)) != 1:
            excluded["ties"] += 1
        else:
            cells[block, key, len(g)].append((t, name, g.index(min(g)) + 1))
    scores = defaultdict(lambda: [0, 0, 0.])
    example = None
    for (day, key, length), cell in cells.items():
        m = len(cell)
        if m < 3:
            excluded["small"] += m
            continue
        cell.sort()
        slots = [r[-1] for r in cell]
        same = sum(a == b for a, b in zip(slots, slots[1:]))
        # Independently count runs and use all unordered pairs for chance.
        assert same == m - len(list(groupby(slots)))
        expected = sum(k*(k-1) for k in Counter(slots).values())/m
        assert abs(expected - 2*sum(a == b for a, b in combinations(slots, 2))/m) < 1e-10
        if example is None:
            example = next(((a[1:], b[1:]) for a,b in zip(cell, cell[1:]) if a[2] != b[2]), None)
        s = scores[day]
        s[0] += m-1
        s[1] += same
        s[2] += expected
    print("excluded", dict(excluded), "different slots", example)
    report(scores)
