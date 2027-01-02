"""Replay from the repository root. Python 3.10+ standard library."""

from pathlib import Path
import hashlib
import csv

source = Path("experiments/gap-order-motion/events.csv")
assert hashlib.sha256(source.read_bytes()).hexdigest() == "7b1a7b0ba90e41542314d261d669cdcf6642d9a9ca9aadfe320952296ecc9456"
with source.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

from statistics import mean

days = ["119", "090", "091"]
sample = {d: [r for r in rows if r["day"] == d] for d in days}
assert [len(sample[d]) for d in days] == [6, 39, 24]
print("rows", len(rows), "omitted", len(rows) - sum(map(len, sample.values())))


def loss(r, key):
    h, x, y = (float(r[k]) for k in ("H", "joint", key))
    a, b = sorted((x, y))
    z = min(max(h, a), b)
    # Independent calculation: distance via triangle excess.
    err = (abs(h - x) + abs(h - y) - abs(x - y)) / 2
    assert abs(abs(h - z) - err) < 1e-12
    return (x - h)**2, (z - h)**2, min((x - h)**2, (y - h)**2)


for key in ["unrestricted", "order"]:
    print(key, "day n reachable worst A/B line and absolute residual")
    scores = {}
    for d, rs in sample.items():
        vals = [loss(r, key) for r in rs]
        i = max(range(len(rs)), key=lambda j: vals[j][1])
        print(d, len(rs), sum(v[1] == 0 for v in vals),
              rs[i]["line_A"], rs[i]["line_B"], round(vals[i][1]**.5, 6))
        scores[d] = list(map(mean, zip(*vals)))
    print("retained days, joint / segment / endpoints MSE, savings (%)")
    for chosen in [days] + [[d] for d in days] + [[d for d in days if d != e] for e in days]:
        b, s, t = map(mean, zip(*(scores[d] for d in chosen)))
        print("/".join(chosen), f"{b:.8f} {s:.8f} {t:.8f} {100*(1-s/b):.4f} {100*(1-t/b):.4f}")
