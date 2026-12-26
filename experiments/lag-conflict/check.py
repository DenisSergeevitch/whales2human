"""Timing perturbations, holding directional summaries fixed."""
import csv
from datetime import datetime
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
import sys

DATES = ("20191111", "20191112")
US = 1_000_000


def bound():
    print("case excess_m residual_m width_needed_ms with20_m with100_m")
    for name, raw in zip(("relaxed", "zero", "signed"), (117.910171, 145.910171, 144.823668)):
        e = raw - .000001
        r = e - 2*30*1.5
        print(name, *(f"{v:.6f}" for v in (raw, r, e/3, max(0,r-30), max(0,r-150))))
    # Same pair of peaks, choose opposite edges on both trains.
    edge = 29999
    assert abs((edge-0)-(0-edge)) == 59998
    assert (edge+3)-(0+3) == edge
    print("edge change us", 2*edge)


def sample(m, folder):
    with m["file"](folder, "windows.csv").open(newline="", encoding="utf8") as f:
        rows = [r for r in csv.DictReader(f) if r["day"] in DATES and r["d_ms"]]
    groups = [tuple(map(int, r["group"].strip("()").split(","))) for r in rows]
    tracks = []
    for i, (device, file) in enumerate(zip("AB", ("BLE2018-384.parquet","BLE2019-705.parquet"))):
        keys = {(r[device], t) for r,g in zip(rows, groups) for t in g[i::2]}
        assert all(f[:8] in DATES for f,t in keys)
        tracks.append(m["clicks"](m["file"](folder, file), keys))

    def pairs(r, i, j):
        a,b = [datetime.strptime(r[d], "%Y%m%dT%H%M%SZ") for d in "AB"]
        offset = int(r["minute"])*60
        start = (offset*US, (offset-51+int((a-b).total_seconds()))*US)
        u,v = [{t-s for t in src[r[d], k] if s <= t < s+60*US}
               for src,d,k,s in zip(tracks, "AB", (i,j), start)]
        hits = m["match"](u,v)
        lag = [x-y for x,y in hits]
        assert max(lag)-min(lag) < 30000
        return [[h for h in hits if h[0]//(10*US)==q] for q in range(6)]

    for date in DATES:
        stats, minutes, total, used = [], 0, 0, 0
        for r,g in zip(rows, groups):
            if r["day"] != date:
                continue
            minutes += 1
            baseline = []
            for s,t in zip(pairs(r,*g[:2]), pairs(r,*g[2:])):
                total += len(s)+len(t)
                if min(len(s),len(t)) < 2:
                    continue
                used += len(s)+len(t)
                b = median(x-y for x,y in s)-median(x-y for x,y in t)
                baseline.append(b)
                candidates = [(abs(x-z), x,y,z,w) for (x,y),(z,w) in product(s,t)]
                dist, x,y,z,w = min(candidates)
                _, u,v,h,k = min(candidates, key=lambda q:(-q[0], q[1:]))
                changes = [abs(x-y-z+w-b), abs(u-v-h+k-b)]
                assert max(changes)<60000
                stats.append((dist, *changes))
            assert abs(median(baseline)/1000-float(r["d_ms"])) < 1e-8
        print("date minutes matched in_eligible_bins bins", date, minutes,total,used,len(stats))
        for cap in (100000, 500000, US, float("inf")):
            kept = [a for a in stats if a[0] <= cap]
            changes = [str(round(f([a[i] for a in kept])/1000,6)) if kept else "-"
                       for i in [1,2] for f in [median,max]]
            print(cap, len(kept),len(stats)-len(kept), *changes)


if __name__ == "__main__":
    bound()
    if len(sys.argv)>1:
        assert __debug__
        raw = Path(sys.argv[2]).read_bytes().replace(b"\r\n",b"\n")
        if sha256(raw).hexdigest() != "08c61f86aee08d4491eda80af54b546092bc1f6febb412d9d8e84b35779220a8":
            raise ValueError("review the pinned parent")
        scope = {"__name__":"parent"}
        exec(compile(raw, "reviewed_parent.py", "exec"), scope)
        print("cap_us retained lost near_median near_max far_median far_max (ms)")
        sample(scope, Path(sys.argv[1]))
