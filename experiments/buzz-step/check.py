"""Recount T-522 from adjacent marks and verify cue probabilities."""

import csv
import hashlib
import itertools
import math
import sys
from pathlib import Path

import rdata

source = Path(sys.argv[1]) / "Supplementary_data.Rdata"
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
)
data = rdata.read_rda(source)
table = data["mtab"].assign(ok=data["fitBool_baseline"])
lines = Path(sys.argv[2]).read_text().splitlines()
rows = list(
    csv.DictReader(
        lines[next(i for i, l in enumerate(lines) if l.startswith("group,")) :]
    )
)
seen = {(r["B"], int(r["t"])): r for r in rows}
assert len(rows) == len(seen)


def tag(name):
    m = table[table.ind == "sw19_" + name]
    minutes = {}
    for i, r in enumerate(m.itertuples()):
        if r.ok and r.depth_first >= 30:
            minutes[i] = (r.datetime, r.depth_first, r.BUZZ_pres)
    return minutes


def complete(m, start, stop):
    return stop in m and all(i in m and m[i][2] in (0, 1) for i in range(start, stop))


for pair in [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]:
    for name, other in [pair, pair[::-1]]:
        b, a = tag(name), tag(other)
        ends = [i + 1 for i in b if b[i][2] == 1]
        for t, u in itertools.pairwise(ends):
            if u - t > 10 or not complete(b, t - 5, u):
                continue
            z = b[t][1]
            if b[u][1] == z:
                continue
            js = [i for i in a if 60 <= b[t][0] - a[i][0] < 120]
            if not js or not complete(a, js[0] - 5, js[0]):
                continue
            marks = [i for i in range(js[0] - 5, js[0]) if a[i][2]]
            if not marks:
                continue
            row = seen.pop((name, t))
            assert int(row["end"]) == u and int(row["A_start"]) == marks[-1]
            assert int(row["y"]) == (b[u][1] > z)
            prior = max((e for e in ends if t - 4 <= e < t), default=t)
            odds = 1
            for depth, weight in [
                (b[t - 1][1], 1),
                (b[t - 5][1], 0.5),
                (b[prior][1], 0.5),
                (a[marks[-1]][1], -0.5),
            ]:
                odds *= math.exp(weight * math.tanh((z - depth) / 50))
            assert abs(odds / (1 + odds) - float(row["cue"])) < 1e-12
assert not seen
print(len(rows), "transitions and cue probabilities verified")
