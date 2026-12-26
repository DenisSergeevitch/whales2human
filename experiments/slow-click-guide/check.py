"""Second count of the primary score of plan.md, written from the text of the plan, standard library only.

    python3 -I experiments/slow-click-guide/check.py
"""
import csv
import math
import random
from datetime import datetime, timezone
from pathlib import Path

T = Path(__file__).resolve().parent.parent / "slow-listeners"


def digits(s):
    return [int(ch, 36) for ch in s]


def year(y, rnd):
    seconds = {}
    with open(T / f"{y}-recordings.csv") as f:
        for r in csv.DictReader(f):
            seconds[r["recording"]] = int(r["seconds"])
    rows = {}
    with open(T / f"{y}-bouts.csv") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["recording"], []).append((float(r["begin"]), float(r["gap"])))
    heard = {}
    with open(T / f"{y}-listeners.csv") as f:
        for r in csv.DictReader(f):
            if r["who"] == "listener":
                heard.setdefault(r["recording"], []).append(digits(r["clicks_in_5s"]))
    A = B = cA = cB = 0.0
    n = 0
    weeks = set()
    for rec in rows:
        prev = None
        for begin, gap in sorted(rows[rec]):
            fresh = prev is None or begin - prev > 90
            prev = begin
            if not (fresh and 60 <= begin <= seconds[rec] - 60):
                continue
            stamp = rec.split(".")[1][:15]
            when = datetime.strptime(stamp, "%Y%m%dT%H%M%S").replace(second=0, tzinfo=timezone.utc)
            for c in heard.get(rec, []):
                def pair(t):
                    lo = math.floor(t / 5) - 1
                    hi = math.ceil((t + gap + 2.7) / 5)
                    return sum(c[hi:hi + 4]), sum(c[lo - 3:lo + 1])
                a, b = pair(begin)
                ra = rb = 0.0
                for _ in range(200):
                    x, z = pair(rnd.uniform(60, seconds[rec] - 60))
                    ra += x
                    rb += z
                A += a
                B += b
                cA += ra / 200
                cB += rb / 200
                n += 1
                weeks.add(int(when.timestamp() // 60) // 10080)
    return n, weeks, A, B, cA, cB


rnd = random.Random(7)
res = {y: year(y, rnd) for y in (2022, 2023, 2024)}
for label, ys in (("test years 2022 + 2024-25", (2022, 2024)), ("2023", (2023,))):
    n = sum(res[y][0] for y in ys)
    w = len(set().union(*[res[y][1] for y in ys]))
    A, B, cA, cB = (sum(res[y][k] for y in ys) for k in (2, 3, 4, 5))
    print(f"{label}: {n} cases, {w} weeks, R_obs {A / B:.4f}, R_chance {cA / cB:.4f}, E {(A / B) / (cA / cB) - 1:+.4f}")
