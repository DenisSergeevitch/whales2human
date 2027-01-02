"""Second count of the main number, written from plan.md with plain sets and no shared code.

python3 -I check.py score DATA
"""
import csv, datetime as dt, sys
from pathlib import Path

folder = Path(sys.argv[2])
assert sys.argv[1] == "score"
H = dt.timedelta(hours=1)
tot_o, tot_e = 0, 0.0
for site in ("SCB_H", "SCB_N", "SCB_M", "SCB_P", "SCB_T"):
    recorded, heard = set(), {"A": set(), "B": set()}
    for kind in "AB":
        with open(folder / f"{site}_Lo{kind}.csv") as f:
            for row in csv.DictReader(f):
                t = dt.datetime.fromisoformat(row["deploymentHour"][:19])
                recorded.add(t)
                if float(row["Click_pos_min_per_hour"]) > 0:
                    heard[kind].add(t)
    b = sorted(heard["B"])
    groups = [[b[0]]]
    for t in b[1:]:
        if t - groups[-1][-1] > 24 * H:
            groups.append([])
        groups[-1].append(t)
    o, e, used, out = 0, 0.0, 0, 0
    for g in groups:
        near = set()
        for t in g:
            near |= {t + k * H for k in range(-24, 25)}
        near = {t for t in near if t in recorded and not any(t + k * H in heard["B"] for k in (-1, 0, 1))}
        sides = []
        for sign in (-1, 1):
            hits = []
            for d in range(7, 29):
                other = [t + sign * d * 24 * H for t in near]
                if all(t in recorded for t in other):
                    hits.append(any(t in heard["A"] for t in other))
            sides.append(hits)
        if len(near) < 24 or min(len(x) for x in sides) < 5:
            out += 1
            continue
        used += 1
        o += any(t in heard["A"] for t in near)
        e += (sum(sides[0]) / len(sides[0]) + sum(sides[1]) / len(sides[1])) / 2
    print(f"{site}  visits {len(groups)}  used {used}  left out {out}  heard {o}  expected {e:.2f}")
    tot_o += o
    tot_e += e
print(f"all  heard {tot_o}  expected {tot_e:.2f}  ratio {tot_o / tot_e:.3f}")
