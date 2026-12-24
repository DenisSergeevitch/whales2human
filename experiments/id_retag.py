"""T-1424. Run python3 -IB experiments/id_retag.py ../inputs/retag.csv."""
from collections import Counter, defaultdict
from itertools import combinations
from math import sqrt
from pathlib import Path
import runpy
from statistics import mean

helper = runpy.run_path(str(Path(__file__).with_name("pulse_portability.py")))
pairs, details, path = helper["load"]()
directed, _ = helper["catalogue"](pairs)
grid, raw = helper["pulse_data"](path)


def complete(row):
    return len(raw[row.line]) == len(row.gaps)+1 and all(raw[row.line])


def edges(group):
    for (a, b), (c, d) in combinations(group, 2):
        separation = max(abs(a.start-c.start), abs(b.start-d.start))
        if separation <= 60*helper["SEC"] and len(a.gaps) == len(c.gaps):
            yield separation, min(a.line, c.line), max(a.line, c.line)


swaps = defaultdict(list)
support = Counter()
used = set()
for group in directed.values():
    links = {a.line: (a, b) for a, b in group if complete(a) and complete(b)}
    options = sorted(edges(list(links.values())))
    support.update(single=len(group), complete=len(links),
                   available=len({i for _, j, k in options for i in (j, k)}))
    for _, i, j in options:
        a, b = links[i]
        c, d = links[j]
        lines = (a.line, b.line, c.line, d.line)
        if used.intersection(lines):
            continue
        swaps[a.day].append(lines)
        used.update(lines)

print("support", support, "rows used", len(used))
assert support == dict(single=140, complete=139, available=131)
assert {day: len(s) for day, s in swaps.items()} == {
    '2014-119': 9, '2015-078': 2, '2015-090': 33, '2015-091': 15}


def contour(seq, ranked):
    if ranked:
        # Twice each midrank minus one, an affine transform.
        seq = [sum((v < x)+(v <= x) for v in seq) for x in seq]
    center = mean(seq)
    residual = [float(x-center) for x in seq]
    length = sqrt(sum(x*x for x in residual))
    return [x/(length or 1) for x in residual]


def dot(x, y):
    assert len(x) == len(y)
    return sum(a*b for a, b in zip(x, y))


for name, data in (("raw", raw), ("ranks", raw), ("grid", grid)):
    vectors = {i: contour(data[i], name == "ranks") for i in used}
    print(name, "constant views", sum(not any(v) for v in vectors.values()))
    daily, pooled = [], []
    for day, block in sorted(swaps.items()):
        matched, displaced, gains = [], [], []
        identical = constant = 0
        for lines in block:
            a, b, c, d = [vectors[i] for i in lines]
            i, j, k, l = lines
            identical += (raw[i] == raw[j]) + (raw[k] == raw[l])
            constant += sum(not any(v) for v in (a, b, c, d))
            matched.append((dot(a, b)+dot(c, d))/2)
            displaced.append((dot(a, d)+dot(c, b))/2)
            gains.append(matched[-1]-displaced[-1])
            if details:
                print(name, day, lines, matched[-1], displaced[-1], gains[-1])
        wins = sum(x > 1e-12 for x in gains)
        losses = sum(x < -1e-12 for x in gains)
        daily.append((mean(matched), mean(displaced), mean(gains)))
        pooled.extend(zip(matched, displaced, gains))
        print(day, len(block), *daily[-1], "WTL", wins, len(block)-wins-losses,
              losses, "identical raw links", identical, "constant views", constant)
    for label, rows in (("date", daily), ("pooled", pooled)):
        print(label, *map(mean, zip(*rows)))
    print("omit", *[mean(x[2] for j, x in enumerate(daily) if j != i)
                    for i in range(len(daily))])
