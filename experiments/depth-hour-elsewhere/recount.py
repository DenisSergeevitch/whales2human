"""The planned score again, written from the words of plan.md. It shares no code with hour.py or elsewhere.py.   python3 -I recount.py"""
import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

W = list(csv.DictReader(open(Path(__file__).resolve().parent.parent / "depth-elsewhere" / "elsewhere.csv")))
for w in W:
    r, a = float(w["range"]), math.radians(float(w["bearing"]))
    w.update(r=r, a=a, deg=float(w["bearing"]), x=r * math.cos(a), y=r * math.sin(a), z=float(w["depth"]), site=w["deployment"][:3],
             t=datetime.strptime(w["file"], "%Y%m%dT%H%M%S"))

for site in ("sav", "wil"):
    S = [w for w in W if w["site"] == site]
    deps = sorted({w["deployment"] for w in S})
    X = np.array([[w["deployment"] == d for d in deps] + [w["r"] / 1000, (w["r"] / 1000) ** 2, math.cos(w["a"]), math.sin(w["a"])] for w in S], float)
    z = np.array([w["z"] for w in S])
    e = z - X @ np.linalg.lstsq(X, z, rcond=None)[0]
    for w, v in zip(S, e / e.std()):
        w["plain"] = v

for w in W:                                                        # against the place
    near = [q["plain"] for q in W if q["site"] == w["site"] and abs((q["t"].date() - w["t"].date()).days) >= 3
            and math.hypot(q["x"] - w["x"], q["y"] - w["y"]) < 700]
    w["place"] = w["plain"] - sum(near) / len(near) if len(near) >= 3 else None

for key in ("plain", "place"):
    day, pairs = defaultdict(list), 0
    for w in W:
        P = []
        for q in W:
            gap = abs((q["t"] - w["t"]).total_seconds()) / 3600
            turn = abs((q["deg"] - w["deg"] + 180) % 360 - 180)
            if (q["site"] == w["site"] and (q["deployment"], q["file"]) != (w["deployment"], w["file"]) and 0.2 <= gap <= 1.5 and turn >= 15
                    and math.hypot(q["x"] - w["x"], q["y"] - w["y"]) >= 7200 * max(gap, 1 / 3) and w[key] is not None and q[key] is not None):
                P.append(w[key] * q[key])
        if P:
            day[w["site"], w["t"].date()].append(sum(P) / len(P))
            pairs += len(P)
    top = sum(sum(v) / math.sqrt(len(v)) for v in day.values())
    weight = sum(len(v) / math.sqrt(len(v)) for v in day.values())
    print(f"{key:6s} {top / weight:+.3f}, {sum(map(len, day.values()))} whales, {pairs} pairs, {len(day)} station-days")
