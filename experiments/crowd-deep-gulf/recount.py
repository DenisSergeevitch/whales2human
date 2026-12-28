"""The two planned numbers and C once more, from the table and the text of plan.md, taking nothing from crowd.py.   python3 recount.py"""
import gzip
import math
import random
from collections import defaultdict

rows = [l.rstrip("\n").split(",") for l in gzip.open(__file__.replace("crowd-deep-gulf/recount.py", "deep-gulf/trains.csv.gz"), "rt")]
known = {tuple(l.strip().split(",")[:2]) for l in open(__file__.replace("crowd-deep-gulf/recount.py", "deep-gulf/known-days.csv"))}
head, trains = rows[0], [dict(zip(rows[0], r)) for r in rows[1:]]
trains = [t for t in trains if t["recorder"][:5] in ("dep02", "dep03", "dep04") and not (t["recorder"] == "dep04_s9" and t["file"][:8] >= "20200402") and float(t["jitter"]) < 0.045]
hours = defaultdict(lambda: defaultdict(int))
for t in trains:
    hours[t["recorder"]][float(t["hour"])] += 1
used = []
for t in trains:
    h = float(t["hour"])
    if float(t["pace"]) >= 1.2 or (t["recorder"].split("_")[1], str(int(h // 24))) in known:
        continue
    n = sum(v for k, v in hours[t["recorder"]].items() if 0.5 <= abs(k - h) <= 3.1)
    used.append((t["recorder"], t["file"], int(h // 168), math.log(1 + n, 2), math.log(float(t["pace"])), float(t["clicks"]) / max(float(t["clicks"]), float(t["meanwhile"]))))


def fit(U):
    size, total = defaultdict(int), defaultdict(lambda: [0, 0, 0])
    for r, f, *_ in U:
        size[r, f] += 1
    for r, f, _, x, y, _ in U:
        w = 1 / size[r, f]
        for i, v in enumerate((w, w * x, w * y)):
            total[r][i] += v
    week = defaultdict(lambda: [0, 0])
    for r, f, k, x, y, _ in U:
        a, b, d = total[r]
        week[k][0] += (x - b / a) * (y - d / a) / size[r, f]
        week[k][1] += (x - b / a) ** 2 / size[r, f]
    v = list(week.values())
    g = lambda q: 100 * (math.exp(sum(a for a, _ in q) / sum(b for _, b in q)) - 1)
    random.seed(5)
    d = sorted(g(random.choices(v, k=len(v))) for _ in range(4000))
    return f"{g(v):+.3f}% ({d[100]:+.1f} to {d[3899]:+.1f}), {len(U)} trains, {len(size)} recordings, {len(v)} weeks"


print("A", fit(used))
print("B", fit([u for u in used if u[5] >= 0.6]))
