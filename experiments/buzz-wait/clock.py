"""One physical clock for 259a, then a gap between controls and exposures."""

import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Track, match, read

m, e = read(sys.argv[1])


def comparison(a, b, minimum=30000):
    result = []
    for lag in (0, 120000):
        rows = match(a, b, lag, minimum)[1] + match(b, a, lag, minimum)[1]
        result.append((len(rows), mean(y - x for _, _, x, y in rows) / 1000))
    return result


fixed = []
for k in ("182", "186", "259"):
    a, b = (Track(m[k + j], e[k + j]) for j in "ab")
    print("60 s gap", k, comparison(a, b, 60000))
    if k != "259":
        fixed.append(comparison(a, b)[0][1])

b = Track(m["259b"], e["259b"])
scores = []
for sec in range(151):
    a = Track(m["259a"], e["259a"], sec * 1000)
    (n, x), (k, y) = comparison(a, b)
    scores.append((x, y, n, k, sec))
    if sec in (0, 150):
        print(sec, "s", n, x, k, y)
for i in (0, 1):
    values = [(r[i], r[4]) for r in scores]
    print(("recent", "stale")[i], min(values), max(values))
print("beats stale", sum(x > y for x, y, *_ in scores))
print("three-group gain >= 1 s", sum(mean([*fixed, x]) >= 1 for x, *_ in scores))
print("three-group maximum", mean([*fixed, max(scores)[0]]))
