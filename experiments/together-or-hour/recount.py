"""The planned value again from the tables, written apart from together.py, with nothing taken from the programs of others. python3 recount.py"""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
W = []
for name, table, site in (("2022", "sides-pace.csv", "aeon1"), ("2023", "pace.csv", "aeon1-nec"), ("2024", "last-pace.csv", "aeon1-nec")):
    peaks = {(r["recording"], r["whale"]): [tuple(map(float, x.split("/"))) for x in r["peaks"].split()] for r in csv.DictReader(open(HERE / "who" / f"{name}-peaks.csv"))}
    for r in csv.DictReader(open(HERE / "aeon" / table)):
        if r["station_day"][:-8] != site:
            continue
        w = dict(rec=r["recording"], day=r["station_day"], h=float(r["hour"]), a=float(r["start"]), b=float(r["end"]), az=float(r["bearing"]), y=math.log(float(r["pace"])),
                 season=r["recording"].split(".")[0] + r["station_day"][:3], all=peaks.get((r["recording"], r["whale"]), []))
        best = [x for x in w["all"] if 4.3 < x[0] < 9]
        w["ms"] = best[0] if best and best[0][1] >= 12 and (len(best) == 1 or best[0][1] >= 2 * best[1][1]) else None
        W.append(w)
size = Counter(w["rec"] for w in W)
turn = lambda a, b: abs((a - b + 180) % 360 - 180)
by_day = defaultdict(list)
for w in W:
    by_day[w["day"]].append(w)
one = [(u, v) for D in by_day.values() for k, u in enumerate(D) for v in D[:k] if u["rec"] == v["rec"] and turn(u["az"], v["az"]) >= 12 and min(u["b"], v["b"]) - max(u["a"], v["a"]) >= 120]
company = {id(w) for x in one for w in x}
hour = [(u, v) for D in by_day.values() for k, u in enumerate(D) for v in D[:k] if u["rec"] != v["rec"] and id(u) in company and id(v) in company and turn(u["az"], v["az"]) >= 12 and abs(u["h"] - v["h"]) <= 1.5]
C = [w for w in W if id(w) in company]
n = Counter(w["day"] for w in C)
# straight line in log(number of whales), station-days alike
wt = [1 / n[w["day"]] for w in C]
x = [math.log(size[w["rec"]]) for w in C]
mx, my = sum(a * b for a, b in zip(wt, x)) / sum(wt), sum(a * w["y"] for a, w in zip(wt, C)) / sum(wt)
slope = sum(a * (b - mx) * (w["y"] - my) for a, b, w in zip(wt, x, C)) / sum(a * (b - mx) ** 2 for a, b in zip(wt, x))
days = defaultdict(list)
for w, b in zip(C, x):
    w["r"] = w["y"] - slope * b
    days[w["season"], w["day"]].append(w["r"])
usual = defaultdict(list)
for (s, _), v in days.items():
    usual[s].append(sum(v) / len(v))
for w in C:
    w["z"] = max(-.5, min(.5, w["r"] - sum(usual[w["season"]]) / len(usual[w["season"]])))


def spacing(u, v):
    """1 one spacing, 0 two, None if not both clear"""
    return None if not (u["ms"] and v["ms"]) else int(abs(u["ms"][0] - v["ms"][0]) < .1)


def total(P):
    k = Counter(u["day"] for u, _ in P)
    N = M = A = B = 0
    for u, v in P:
        w = min(k[u["day"]], 5) / k[u["day"]]
        N += w * u["z"] * v["z"]
        M += w * (u["z"] ** 2 + v["z"] ** 2) / 2
        s = spacing(u, v)
        if s is not None:
            A, B = A + w * s, B + w
    return N / M, A / B


(L1, c), (L2, a) = total(one), total(hour)
f = (a - c) / (1 - c)
print(f"{len(one)} and {len(hour)} pairs. One recording {L1:+.4f}, within 1.5 h {L2:+.4f}, heard twice {f:.2%}, value {L1 - (L2 - f * .68) / (1 - f):+.4f}")
