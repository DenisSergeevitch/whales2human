"""How often do two timely alerts on one insertion actually have different truth labels?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter
import re

FILES = {
    "experiments/own-clicks/made-live-gulf.csv":
        "087690ce86b3657992beabbb63c289bfd05093a7c89d864e6469010c0572561d",
    "experiments/own-clicks/made-live-pacific.csv":
        "71bbdfb98ea810679a10df2262d986d0e2175c6285197a5135b62272ac62b5bb",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def eligible(r, name):
    return (r[name + "_click"] != "" and r[name + "_after"] == "0"
            and r[name + "_sure"] == "1" and r[name + "_left"] != "")


def audit(group):
    records = [x[-1] for x in group]
    a, b, u, v = (sum(z) for z in zip(*records))
    counts = Counter(records)
    truth_gap = v - u
    attribution = (b - v) - (a - u)
    assert b - a == truth_gap + attribution
    assert attribution == sum(n * (y - x - t + s) for (x, y, s, t), n in counts.items())
    locked = sum(s and t for _, _, s, t in records)
    possible = sum(s or t for _, _, s, t in records)
    print(len(group), "binary conflicts", possible - locked,
          "advance conflicts", sum(x[2] for x in group))
    print("post-read right cut/second", a, b, "truth right cut/second", u, v,
          "common count", locked, possible)
    print("second minus cut: post-read, truth, scoring contribution", b - a, truth_gap, attribution)


for rows in (table1, table2):
    print(rows[0]["sea"], len(rows))
    overlap = Counter()
    pairs = []
    for row in rows:
        host = row["host"]
        day = re.search(r"([0-9]{8})_[0-9]{6}", host).group(1)
        assert not ("_s9_" in host and day >= "20200402")
        flags = tuple(eligible(row, name) for name in ("cut", "second"))
        overlap[flags] += 1
        if not all(flags) or not row["cut_true"] or not row["second_true"]:
            continue
        cs = tuple(int(row[f"{name}_{suffix}"])
                   for suffix in ("left", "true") for name in ("cut", "second"))
        assert min(cs) >= 0
        advance = (1 <= cs[2] <= 2) != (1 <= cs[3] <= 2)
        pairs.append((day, row["order"], advance, row["number"], cs,
                      tuple(int(v <= 2) for v in cs)))
    print("neither, cut only, second only, both",
          *(overlap[key] for key in [(0, 0), (1, 0), (0, 1), (1, 1)]))
    print("paired exclusions without both truths", overlap[1, 1] - len(pairs))
    if not pairs:
        continue
    audit(pairs)
    for order in sorted(set(p[1] for p in pairs)):
        print(order)
        audit([p for p in pairs if p[1] == order])
    bins = lambda v: 0 if v == 0 else 1 if v <= 2 else 2
    print("bins 0/1-2/3+, cut rows x second columns")
    for j, label in ((0, "post-read"), (2, "truth")):
        tab = Counter((bins(r[4][j]), bins(r[4][j + 1])) for r in pairs)
        print(label, [[tab[a, b] for b in range(3)] for a in range(3)])
    ratios = []
    for date in sorted({p[0] for p in pairs}):
        keep = [r[-1] for r in pairs if r[0] != date]
        if keep:
            ratios.append((sum(u != v for _, _, u, v in keep) / len(keep), date))
    print(len(ratios), "date omissions, binary conflict %.6f (%s) to %.6f (%s)"
          % (*min(ratios), *max(ratios)))
    for pattern in ((1, 0), (0, 1)):
        example = next(((p[1], p[3], p[4][2:]) for p in pairs if p[-1][2:] == pattern), None)
        print("example order, number, remaining", example)
