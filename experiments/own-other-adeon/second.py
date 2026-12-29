"""The four fits again, from the words of plan.md, in plain loops and without numpy. Same author, so no independent reading.
Also printed, after the score: how much the two means of a fit go together."""
import csv
import gzip
import math
from datetime import datetime
from pathlib import Path

W = Path(__file__).resolve().parent.parent / "whale-minutes"


def read(p):
    with (gzip.open(p, "rt") if p.suffix == ".gz" else open(p)) as f:
        return list(csv.DictReader(f))


other_days = {(r["recorder"], r["day"]) for r in read(W / "days.csv") if r["kind"] == "other"}
targets = []
for path in sorted((W / "whales").glob("*.csv.gz")):
    name = path.name[:-7]
    if name[:3] not in ("BLE", "CHB", "HAT", "JAX", "SAV", "VAC", "WIL") or name.startswith("WIL2020"):
        continue
    fit_of = {r["recording"]: r["fit"] for r in read(W / "recordings" / path.name)}
    whales = []
    for r in read(path):
        s = r["recording"]
        ok = (name, s[:8]) not in other_days and fit_of[s] != "" and float(fit_of[s]) >= 70
        ok = ok and r["uneven"] != "" and 0.5 <= float(r["uneven"]) < 10 and r["steady"] != "" and float(r["steady"]) >= 60 and r["interval"] != ""
        if ok:
            t = datetime.strptime(s, "%Y%m%dT%H%M%SZ") - datetime(2017, 1, 1)
            whales.append(dict(sec=int(t.total_seconds()), y=math.log(float(r["interval"])), p=float(r["pulses"]) if r["pulses"] else None, b=float(r["bearing"])))
    for a in whales:
        near = [c["y"] for c in whales if abs(c["sec"] - a["sec"]) < 180 * 3600]
        a["z"] = a["y"] - sum(near) / len(near)
    for a in whales:
        if a["p"] is None:
            continue
        own, oth, nb = [], [], []
        for c in whales:
            if c["p"] is None or not 12 * 60 < a["sec"] - c["sec"] < 90 * 60:
                continue
            gap = round(abs(a["p"] - c["p"]), 6)
            turn = abs((c["b"] - a["b"] + 180) % 360 - 180)
            if gap < 0.1 and turn <= 10:
                own.append(c["z"])
            if gap > 0.3:
                oth.append(c["z"])
                if turn <= 10:
                    nb.append(c["z"])
        mean = lambda v: sum(v) / len(v) if v else None
        targets.append((a["z"], mean(own), mean(oth), mean(nb)))


def one(j):
    m = [(t[0], t[j]) for t in targets if t[j] is not None]
    return sum(y * x for y, x in m) / sum(x * x for _, x in m), len(m)


def two(j, k):
    m = [(t[0], t[j], t[k]) for t in targets if t[j] is not None and t[k] is not None]
    aa, bb, ab = (sum(f(v) for v in m) for f in (lambda v: v[1] ** 2, lambda v: v[2] ** 2, lambda v: v[1] * v[2]))
    ay, by = sum(v[0] * v[1] for v in m), sum(v[0] * v[2] for v in m)
    det = aa * bb - ab * ab
    return (ay * bb - by * ab) / det, (by * aa - ay * ab) / det, len(m), ab / math.sqrt(aa * bb)


print(f"another whale alone {one(2)[0]:+.2f}, {one(2)[1]} targets")
for label, k in (("own and other", 2), ("own and neighbour in direction", 3)):
    a, b, n, r = two(1, k)
    print(f"{label}: own {a:+.2f}, the second {b:+.2f}, difference {a - b:+.2f}, {n} targets; the two means go together {r:+.2f}")
