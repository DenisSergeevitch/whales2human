"""Second count. Share the verified sensor corrections, clocks and masked wear spans."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import datetime
from itertools import combinations, product
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).parent))
import order

root = Path(sys.argv[1])
_, records = order.load(root)


def from_excel():
    # Build day and cluster records before filtering the training days per pair.
    ids, classes, photos, males = defaultdict(set), defaultdict(Counter), [], defaultdict(set)
    book = load_workbook(root / "photos.xlsx", data_only=True, read_only=True)
    for row in book.worksheets[0].iter_rows(min_row=2, values_only=True):
        when, cluster, part, age, whale = row[0], row[2], row[7], row[8], row[20]
        if not whale or str(whale) == "0":
            continue
        d = when.date().isoformat()
        if (
            d in order.DAYS
            or d == "2009-03-18"
            or "2010-02-03" <= d < "2010-02-12"
            or "2015-02" <= d < "2015-04"
        ):
            continue
        w = str(whale)
        ids[d].add(w)
        age = str(age).upper()
        classes[d, w][age[0:1]] += 1
        if age == "M":
            males[w].add(d)
        code = str(part).upper()
        if code.startswith("F") or any(x in code for x in ["ESCF", "NNF", "ESF"]):
            photos.append((when, d, w, cluster))
    book.close()
    prev, groups = {}, defaultdict(dict)
    for when, d, w, c in sorted(photos, key=lambda x: x[0]):
        last = prev.get((d, w), datetime.min)
        prev[d, w] = when
        if (
            (when - last).total_seconds() >= 120
            and c is not None
            and classes[d, w]["C"] <= classes[d, w]["A"]
        ):
            groups[d, c].setdefault(w, when)
    for day, tags in order.DAYS.items():
        for pair in combinations(tags, 2):
            names = [tags[k][0] for k in pair]
            train = {d for d in ids if d < day and not set(names).issubset(ids[d])}
            votes = defaultdict(list)
            for (d, _), group in groups.items():
                if d in train:
                    for x, y in combinations(sorted(group, key=group.get), 2):
                        if (
                            not ((males[x] | males[y]) & train)
                            and 3 <= (group[y] - group[x]).total_seconds() <= 300
                        ):
                            votes[x].append(1)
                            votes[y].append(0)
            counts = [(sum(votes[w]), len(votes[w])) for w in names]
            print(pair, counts)
            yield pair, [(w + 1) / (n + 2) for w, n in counts]


def tilt(s, a, b):
    if 0 in s.stay[a:b] or np.ptp(s.stay[a:b]) or not np.isfinite(s.pitch[a:b]).all():
        return None
    return "111" in "".join("1" if p <= -10 else "0" for p in s.pitch[a:b])


def events(s, u):
    first = deep = 9999
    for j in range(u, u + 300):
        if s.p[j - 1] < 10 <= s.p[j]:
            first = min(first, j - u)
            if min(s.p[j : j + 30]) >= 10 and max(s.p[j : j + 60]) >= 30:
                down = tilt(s, j, j + 10)
                assert down is not None
                if down:
                    deep = j - u
                    break
    return first, deep


def recount():
    calls = defaultdict(list)
    with (root / "retag.csv").open(encoding="latin1") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row["Focal"] and float(row["nClicks"]) >= 3 and float(row["Duration"]) > 0:
                a = float(row["TsTo"])
                calls[row["Tag"][2:]].append((a, a + float(row["Duration"]), float(row["Focal"]), i))
    rates = dict(from_excel())
    counts = Counter()
    wins, cue_rows, marks = set(), set(), set()
    for tags in order.DAYS.values():
        for pair in combinations(tags, 2):
            for seg in product(*(records[k] for k in pair)):
                shifts = [s.offset + tags[k][1] for s, k in zip(seg, pair)]
                z = list(map(round, shifts))
                starts = [s.lo + x for s, x in zip(seg, z)]
                end = min(s.hi + x for s, x in zip(seg, z))
                last = starts.copy()
                for t in range(max(starts) + 1, end + 1):
                    for j in (0, 1):
                        s = seg[j]
                        if t == max(starts) + 1:
                            prev = np.where(~(s.p[s.lo : t - z[j]] < 10))[0]
                            if prev.size:
                                last[j] += int(prev[-1]) + 1
                        elif not s.p[t - z[j] - 1] < 10:
                            last[j] = t
                    age = [min(600, t - x) for x in last]
                    if min(age) < 60:
                        continue
                    grid = t % 60 == 0
                    rows = [
                        [
                            (a, f, i)
                            for a, b, f, i in calls[k]
                            if s.lo <= a and b < s.hi and a + off >= t - 50 and b + off < t - 1
                        ]
                        for k, s, off in zip(pair, seg, shifts)
                    ]
                    outside = [i for rr in rows for _, f, i in rr if not f]
                    counts["windows"] += grid
                    counts["scan"] += bool(outside)
                    marks.update(outside)
                    if not grid and not outside:
                        continue
                    diff = rates[pair][0] - rates[pair][1] + (age[0] - age[1]) / 1200
                    j = int(diff < 0)
                    if abs(diff) < 1e-10 or not calls[pair[j]] or t + 360 > end:
                        continue
                    local = [t - x for x in z]
                    if any(
                        sum(s.p[u - 5 : u]) - sum(s.p[u - 60 : u - 55]) >= 5
                        or tilt(s, u - 60, u) is not False
                        for s, u in zip(seg, local)
                    ):
                        continue
                    counts["issued"] += grid
                    counts["scan issued"] += bool(outside)
                    a, b = zip(*(events(s, u) for s, u in zip(seg, local)))
                    if rows[j] and not any(f for _, f, _ in rows[j]):
                        start = int(np.floor(min(rows[j])[0] + shifts[j])) - z[j]
                        p = seg[j].p
                        if sum(p[start - 5 : start]) - sum(p[start - 10 : start - 5]) < 5:
                            assert not grid and min(b) == 9999
                            counts["flip"] += 1
                            cue_rows.update(i for _, _, i in rows[j])
                            print("flip", pair, t, j, a)
                    if grid:
                        for name, dt in [("first", a), ("deep", b)]:
                            if abs(dt[1] - dt[0]) > 5:
                                w = dt.index(min(dt))
                                counts[name] += 1
                                counts[name + " right"] += w == j
                                if name == "deep":
                                    wins.add((pair[w], t + dt[w]))
    print(counts, len(marks), "outside rows", len(cue_rows), "flip rows", len(wins), "departures")
    assert [
        counts[k]
        for k in (
            "windows",
            "issued",
            "first",
            "first right",
            "deep",
            "deep right",
            "scan",
            "scan issued",
            "flip",
        )
    ] == [549, 238, 146, 83, 51, 32, 1544, 104, 18]
    assert len(wins) == 15 and len(marks) == 353
    assert cue_rows == {1507, 2423, 2424, 2425, 2426}
    links = order.EXP.parent / "tools/coda-pairs.csv"
    order.verify(links, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    with links.open() as f, (root / "retag.csv").open(encoding="latin1") as source:
        labels = {i: r["Focal"] for i, r in enumerate(csv.DictReader(source), 2)}
        for r in csv.DictReader(f):
            a, b = int(r["line"]), int(r["other_line"])
            if r["table"] == "S19A" and cue_rows.intersection((a, b)):
                print("linked views", a, labels[a], b, labels[b])


recount()
# Read the order reversals and strict example directly from unbridged samples.
for tag, second in [
    ("sw15_090a", 13515),
    ("sw14_119b", 5824),
    ("sw14_119a", 7836),
    ("sw15_091a", 11081),
    ("sw15_091a", 29808),
]:
    path = root / "S06" / (tag + "prh10.mat")
    p = loadmat(path, variable_names=["p"])["p"].ravel()
    x = np.median(p[(second - 1) * 10 : (second + 60) * 10].reshape(-1, 10), axis=1)
    assert x[0] < 10 <= x[1]
    print(tag, second, "30s minimum, 60s maximum", x[1:31].min(), x[1:].max())
    if tag in {"sw15_090a", "sw14_119b"}:
        excursion = []
        for i in range(second, second + 1200):
            value = np.median(p[i * 10 : i * 10 + 10])
            if value < 10:
                break
            excursion.append(value)
        print(
            "run and peak",
            len(excursion),
            max(excursion),
            "seconds to 30",
            next((i for i, v in enumerate(excursion) if v >= 30), None),
        )
        if tag == "sw15_090a":
            assert len(excursion) == 1094 and round(max(excursion), 2) == 23.77

# Hold metadata fixed. Erase all movement after a real switch and insert a
# wearer coda starting at the cutoff. Neither can enter that warning.
pair = ("090a", "090b")
t = 13225
both = [records[k][0] for k in pair]


def warning(segments):
    return next(
        r for r in order.trials("2015-03-31", pair, segments, [(0, 0), (0, 0)], 0, scan=True) if r["t"] == t
    )


before = warning(both)
changed = []
for s, z in zip(both, [0, 1449.8]):
    p, pitch = s.p.copy(), s.pitch.copy()
    p[t - round(z) :] = 100
    pitch[t - round(z) :] = -60
    calls = [r for r in s.calls if r[1] + z < t] + [(t - z, t - z + 1, 1, -1)]
    changed.append(replace(s, p=p, pitch=pitch, calls=calls))
after = warning(changed)
assert before["flip"] and before["crossings"] != after["crossings"]
assert all(before[k] == after[k] for k in ("b", "pre", "ages", "marks", "flip", "earlier", "own"))
print("suffix check OK")
