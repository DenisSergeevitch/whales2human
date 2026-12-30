"""Re-read raw detection rows in reported sectors, independent of score.py."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
from math import asin, atan2, degrees, dist, hypot
from pathlib import Path
import sys

import numpy as np
import pyarrow.parquet as pq


def unit(x):
    return x / hypot(*x)


def angle(u, v):
    return degrees(2 * asin(min(1., dist(u, v) / 2)))


def mapping():
    # AMAR370, third corner, other corners 2,4,1 in arm order.
    arms = np.array([[1., -1., 0.], [0., -1., 1.], [1., 0., 1.]])
    arms *= (.589 / np.sqrt(2) / np.array([.498, .486, .447]))[:, None]
    old = json.loads(Path("experiments/slow-listeners/array.json").read_text())["2024"]
    up = old["up"]
    x = unit(np.cross(up, [1, 0, 0] if abs(up[0]) < .9 else [0, 1, 0]))
    y = np.cross(up, x)
    return arms, np.array(old["T"]), x, y


def controls(times, hits, a, b, stop, veto):
    # Work backwards from every possible D with four more marks.
    last = times[times.index(b)+4]
    for j in range(1, len(times)-4):
        d = times[j]
        if d >= stop or not all(.25 < times[k+1]-times[k] < 1.6 for k in range(j, j+4)):
            continue
        for i in range(j-1, -1, -1):
            c = times[i]
            if c < 30 or d-c >= 15 or not .25 < times[i+1]-c < 1.6:
                break
            if (c <= last and times[j+4] >= a) or d-c <= 2.5:
                continue
            error = abs((d-c) - (b-a))
            _, _, low, loud, offset = hits[c]
            level = abs(loud - hits[a][3])
            if error > 1 or low <= 55 or level > 60 or offset >= 4:
                continue
            if not any(left <= c <= right for left, right in veto):
                yield error + level/60 + abs(low-hits[a][2])/100, c, d


def check(path, output):
    if sha256(path.read_bytes()).hexdigest() != "24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625":
        raise ValueError("wrong release")
    with open("experiments/slow-audience/2024-around.csv") as f:
        sectors = {r["recording"][8:]: r["bearings"].split() for r in csv.DictReader(f)}
    with open("experiments/slow-listeners/2024-recordings.csv") as f:
        lengths = {r["recording"][8:]: int(r["seconds"]) for r in csv.DictReader(f)}
    bouts = defaultdict(list)
    with open("experiments/slow-listeners/2024-bouts.csv") as f:
        for r in csv.DictReader(f):
            bouts[r["recording"][8:]].append((float(r["begin"])-20, float(r["end"])+20, float(r["bearing"])))
    tests = [line.split() for line in output.read_text().splitlines() if line.startswith("202") and "Z " in line]
    assert len(tests) == 247
    keys = sorted({row[0] for row in tests})
    table = pq.read_table(path, filters=[("recording", "in", keys)])
    files = defaultdict(list)
    for row in table.to_pylist():
        files[row["recording"]].append(row)
    arms, target, east, north = mapping()
    count = Counter()
    daily = defaultdict(list)
    quality = []
    print("file gap degrees sham alike-A horizontal-only alternative-within-quarter-second")
    for key, ordinal, _, a, b, _, status, *fields in tests:
        az = float(sectors[key][int(ordinal)-1])
        hits = {}
        raw = []
        for mark in files[key]:
            v = np.array([round(mark[k], 3) for k in ("x", "y", "up")])
            if not hypot(*v):
                continue
            t = mark["second"]
            if not 0 <= t < lengths[key]:
                continue
            raw.append((t, unit(v)))
            if mark["echo"] or round(mark["loud"], 1) <= 11.8 or round(mark["alike"], 2) <= .4:
                continue
            p = target @ np.linalg.solve(arms, v)
            bearing = degrees(atan2(north @ p, east @ p))
            if .88 < hypot(*p) < 1.12 and abs((bearing - az + 180) % 360 - 180) < 6:
                hits.setdefault(t, (unit(v), round(mark["alike"], 2), round(mark["low"]*100),
                                    round(mark["loud"]*10), abs((bearing-az+180)%360-180)))
        times = sorted(hits)
        veto = [(l, r) for l, r, z in bouts[key] if abs((z-az+180)%360-180) < 6]
        assert [t for t in times if float(b)-20 <= t < float(b)] == [float(a)]
        best = min(controls(times, hits, float(a), float(b), lengths[key]-10, veto), default=None)
        if status == "unmatched":
            assert best is None
            count[status] += 1
            continue
        c, d, *reported = fields
        assert best[1:] == (float(c), float(d))

        def rays(first, start):
            j = times.index(float(start))
            later = times[j:j+5]
            assert len(later) == 5 and all(.25 < q-p < 1.6 for p, q in zip(later, later[1:]))
            centre = unit(sum(hits[t][0] for t in later))
            return (angle(centre, hits[float(first)][0]), max(angle(centre, hits[t][0]) for t in later),
                    min(hits[t][1] for t in [float(first), *later]), centre)

        ci, di = times.index(float(c)), times.index(float(d))
        assert all(.25 < q-p < 1.6 for p, q in zip(times[ci:di], times[ci+1:di+1]))
        assert abs((float(b)-float(a)) - (float(d)-float(c))) <= 1
        u, r, high, centre = rays(a, b)
        v, s, strong, _ = rays(c, d)
        assert all(abs(z-float(ref)) < .000001 for z, ref in zip((u, v, r, s), reported))
        assert (max(r, s) <= 3) == (status == "keep")
        assert int(reported[-1]) == int(min(high, strong) >= .6)
        count[status] += 1
        if status == "keep":
            daily[key[:8]].append(int(u > 6) - int(v > 6))
            count["real"] += int(u > 6)
            count["sham"] += int(v > 6)
            # Post-score: compare mark quality and remove the vertical component
            # in the AMAR370 arm frame (zero published lean).
            start = hits[float(a)]
            horizontal = angle(unit(start[0][:2]), unit(centre[:2]))
            quality.append((start[1], hits[float(c)][1], horizontal > 6))
            if u > 6:
                # Post-score: any other released nonzero vector, even a flagged echo.
                other = [(t, angle(centre, vec)) for t, vec in raw if 0 < abs(t-float(a)) <= .25]
                print(key, f"{float(b)-float(a):.4f} {u:.4f} {v:.4f}", start[1], f"{horizontal:.4f}", other)
    print(count)
    print("median alike A C", np.median(np.array(quality)[:, :2], axis=0))
    print("horizontal above 6", sum(row[2] for row in quality))
    weeks = defaultdict(list)
    for k, values in daily.items():
        weeks[(date.fromisoformat(k) - date(1970, 1, 1)).days // 7].append(sum(values)/len(values))
    print("dates weeks", len(daily), len(weeks))
    print("mean", sum(map(sum, weeks.values())) / len(daily))
    loo = [np.mean([x for k, vals in weeks.items() if k != drop for x in vals]) for drop in weeks]
    print("leave-week", min(loo), max(loo))
    assert count == {"unmatched": 116, "keep": 107, "spread": 24, "real": 7, "sham": 0}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check(Path(sys.argv[1]), Path(sys.argv[2]))
