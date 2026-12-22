"""Separate recount from the text of plan-other-sea.md, sharing no code with other_sea.py. other_sea_recount.py dives.csv"""
import collections
import datetime as dt
import random
import sys

T0 = dt.datetime(2007, 3, 27, 18, 50)
hunts = collections.defaultdict(list)
for line in open(sys.argv[1]).read().split()[1:]:
    whale, a, b = line.split(",")
    a, b = ((dt.datetime.strptime(x, "%Y-%m-%dT%H:%M:%S.%fZ") - T0).total_seconds() / 60 for x in (a, b))
    if 360 <= a < (840 if whale == "4405843" else 1e9) and b - 5 - (a + 2.9) >= 5:
        hunts[whale].append((a + 2.9, b - 5 - (a + 2.9)))
cases = []
for listener, own in hunts.items():
    for other, theirs in hunts.items():
        if other != listener:
            for start, _ in theirs:
                before = [k for k, (s, _) in enumerate(own) if s <= start]
                if before:
                    cases.append((listener, before[-1], start - own[before[-1]][0]))


def count(length):
    out = []
    for low, high in ((-10, 0), (0, 10)):
        seen = expected = 0
        for w, k, age in cases:
            a, b, x = max(age + low, 5), age + high, length[w][k]
            if a < b and x > a:
                seen += x <= b
                expected += sum(1 / sum(z >= y for z in length[w]) for y in length[w] if a < y <= min(b, x))
        out += [seen, expected]
    return out


true = {w: [x for _, x in v] for w, v in hunts.items()}
r = count(true)
print(f"before {r[0]} against {r[1]:.1f}, after {r[2]} against {r[3]:.1f}")
random.seed(31)
after = step = 0
for _ in range(399):
    q = count({w: random.sample(v, len(v)) for w, v in true.items()})
    after += q[2] - q[3] <= r[2] - r[3] + 1e-9
    step += q[2] - q[3] - q[0] + q[1] <= r[2] - r[3] - r[0] + r[1] + 1e-9
print(f"p fewer after {(1 + after) / 400:.3f}, after less before {(1 + step) / 400:.3f}")
