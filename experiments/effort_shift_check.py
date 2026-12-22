"""Recount T-515 directly in the original minute table and check score arithmetic."""
import csv
import hashlib
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rdata

path = Path(sys.argv[1]) / "Supplementary_data.Rdata"
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
data = rdata.read_rda(path)
m = data["mtab"]
m["base"] = data["fitBool_baseline"]
scores = defaultdict(list)
counts = Counter()
seen = set()
with open(sys.argv[2]) as stream:
    header = next(line for line in stream if line.startswith("group,B,"))
    for r in csv.DictReader(stream, fieldnames=header.strip().split(",")):
        i, j = int(r["row"]), int(r["cue"])
        assert i not in seen
        seen.add(i)
        b = m.loc[list(range(i-5, i+3))]
        a = m.loc[list(range(j-4, j+2))]
        for h, tag in [(a, r["A"]), (b, r["B"])]:
            assert (h.ind == "sw19_" + tag).all() and h.base.all()
            assert (np.diff(h.datetime) == 60).all()
        assert 120 <= b.at[i, "datetime"] - a.at[j, "datetime"] < 180
        assert a.at[j-1, "BUZZ_pres"] == 1
        cue = int(a.at[j, "BUZZ_pres"])
        assert cue == int(r["repeat"])
        z = b.depth_first.to_numpy(float)
        assert z[5] >= 100 and abs(z[5]-z[4]) >= 10
        strokes = b.fluken.to_numpy(float)
        assert np.isfinite(strokes[:7]).all() and np.isfinite(z).all()
        for k, key in [(3, "prior"), (5, "y")]:
            more = strokes[k] + strokes[k+1] > strokes[k-2] + strokes[k-1]
            less = (abs(z[k+2]-z[k+1]) + abs(z[k+1]-z[k])
                    < abs(z[k]-z[k-1]) + abs(z[k-1]-z[k-2]))
            assert int(more and less) == int(r[key])
        y = int(r["y"])
        counts[cue, y] += 1
        p = float(r["p"])
        q = max(0, min(1, p + (2*cue-1)/20))
        gain = (p-q)*(p+q-2*y)
        assert abs(gain - float(r["gain"])) < 1e-10
        scores[r["group"]].append(gain)
print(counts, len(seen), statistics.mean(map(statistics.mean, scores.values())))
