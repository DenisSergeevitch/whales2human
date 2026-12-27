"""Could own dive and company's dive be told apart? Counts only, looked at before the plan. Same arguments as tags.py.
A wearer call of five clicks or more on one tag; both whales' depth now and 6 s earlier. Down: deeper than 10 m and sinking faster than 0.5 m/s."""
import collections
import csv
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import check
from tags import sensor

calls = collections.defaultdict(list)
for r in csv.DictReader(open(check(sys.argv[1]))):
    if int(float(r["nClicks"])) >= 5:
        calls[r["Tag"]].append((float(r["TsTo"]), int(float(r["nClicks"])), [float(r[f"ICI{k}"]) for k in range(1, 5)], r["Focal"] == "1.0"))


def down(tag, t):
    fs, z, *_ = sensor(tag)
    i, k = int(t * fs), int(6 * fs)
    return None if i < k or i >= len(z) else bool(z[i] > 10 and (z[i] - z[i - k]) / 6 > .5)


total = collections.Counter()
for a, b in (("sw119a", "sw119b"), ("sw078a", "sw078c"), ("sw090a", "sw090b"), ("sw091a", "sw091b")):
    d = [v[0] - u[0] for u in calls[a] for v in calls[b] if u[1] == v[1] and max(abs(x - y) for x, y in zip(u[2], v[2])) < .0015]
    best = max(d, key=lambda x: sum(abs(x - y) < 1 for y in d))
    lag, c = statistics.median(y for y in d if abs(y - best) < 1), collections.Counter()
    for x, y, s in ((a, b, lag), (b, a, -lag)):
        for t, _, _, own in calls[x]:
            if own and down(x, t):
                c[{True: "companion down too", False: "companion not", None: "no record of the companion"}[down(y, t + s)]] += 1
    print(a, b, f"clock {lag:+.1f} s from {sum(abs(y - best) < 1 for y in d)} calls heard on both:", dict(c))
    total += c
print("together", dict(total))
