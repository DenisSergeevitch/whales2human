"""Recount from pinned files using published offsets, then try earlier pressure matches."""

import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import label

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tools"))
import s06

# B minus A in output.txt, one origin per date
origin = {
    "119a": 1870.16075,
    "119b": 0,
    "078a": 2466.8383,
    "078b": 1242.6144,
    "078c": 0,
    "090a": 1449.715,
    "090b": 0,
    "091a": 2000.202,
    "091b": 0,
    "133a": 109.238,
    "133b": 0,
}


def read_data(folder):
    pins = {
        f: h
        for h, f in (
            r.split()
            for r in (root / "experiments/listing-share/inputs.sha256")
            .read_text()
            .splitlines()
        )
    }

    def verify(path, expected):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(path.name)

    table = folder / "S19A.csv"
    verify(table, pins["dswp-2014-2016-retagged-maor-2025.csv"])
    calls = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as file:
        for r in csv.DictReader(file):
            if r["Tag"][2:] in origin:
                calls[r["Tag"][2:]].append(
                    (float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"])))
                )
    records = {}
    with (root / "experiments/behaviour-labels/deployments.csv").open() as file:
        for r in csv.DictReader(file):
            b = r["tag"][5:]
            if b not in origin:
                continue
            (name,) = [key for key in pins if key.startswith(r["tag"] + "prh")]
            path = folder / "S06" / name
            verify(path, pins[name])
            mat = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
            rate = mat["fs"]
            raw = np.nan_to_num(mat["p"].astype(float))
            groups, _ = label(raw > 20)
            sizes = np.bincount(groups)
            idx = np.where((groups != 0) & (sizes[groups] >= rate))[0]
            lo = max(int(r["on_whale_s"]), 6433 if b == "091a" else 0)
            hi = min(int(r["off_whale_s"]), 16346 if b == "078c" else len(raw))
            clean = s06.mend(mat["p"], rate, s06.FAULTS.get(r["tag"], []))
            p = clean[(np.arange(hi) * rate).astype(int)]
            assert np.isfinite(p[lo:]).all()
            records[b] = (lo, hi, p, raw, rate, idx[0] / rate, idx[-1] / rate)
    return records, calls


def projected(b, records, calls):
    lo, hi, _, raw, f, start, end = records[b]
    items = []
    for a, offset in origin.items():
        if a == b or a[:3] != b[:3]:
            continue
        for x, d, k in calls[a]:
            s = x + (origin[b] - offset)
            if start <= s <= end and (s + d) * f < len(raw) - 1:
                items.append((s, a, d, k, x))
    prev, source, exchange = -math.inf, None, 0
    for s, a, d, k, x in sorted(items):
        if a != source and s - prev < 0.5:
            continue
        first = s - prev > 120
        exchange += first
        prev, source = s, a
        u, t = math.ceil(s) - 1, math.ceil(s + d)
        if not (
            records[a][0] <= x <= x + d < records[a][1] and u - 30 >= lo and t < hi
        ):
            continue
        shallow = raw[int(s * f) : math.ceil((s + d) * f) + 1].min() < 2
        hit = any(n == k and abs(v - s) <= 1 for v, _, n in calls[b])
        yield s, t, u, hit, shallow, exchange, first


def pressure(b, records, calls):
    lo, hi, p, *_ = records[b]
    ascent = -1
    grid = {}
    for t in range(lo + 1, hi):
        if p[t - 1] >= 30 > p[t]:
            ascent = t
        if (
            ascent >= 0
            and t - ascent >= 30
            and p[t] < 30
            and t - lo >= 300
            and p[t] - p[t - 30] < 3
        ):
            grid[t] = ascent

    def outcome(t):
        assert t + 150 < hi
        return any(
            p[j - 1] < 30 <= p[j]
            and p[j + 30] >= p[j] + 10
            and min(p[j : j + 31]) >= 30
            for j in range(t + 1, t + 121)
        )

    stats = Counter()
    states = defaultdict(lambda: defaultdict(list))
    ascents, exchanges, selected = set(), set(), []
    pool = [w for w in grid if w >= lo + 301 and w + 330 < hi]

    by_age = defaultdict(list)
    for w in pool:
        by_age[w - grid[w]].append(w)

    def match(t):
        if any(abs(t - v) < 330 for v in selected):
            return None
        options = []
        age = t - grid[t]
        for w in (v for a in range(age - 60, age + 61) for v in by_age.get(a, ())):
            if w > t - 330:
                continue
            if grid[w] == grid[t] or any(abs(w - v) < 330 for v in selected):
                continue
            gap = abs(age - (w - grid[w]))
            depth = abs(p[t] - p[w])
            change = abs((p[t] - p[t - 30]) - (p[w] - p[w - 30]))
            if gap <= 60 and depth <= 5 and change <= 3:
                options.append((gap / 60 + depth / 5 + change / 3, w))
        return min(options)[1] if options else None

    for s, t, u, hit, shallow, e, first in projected(b, records, calls):
        if shallow:
            m = p[u] > p[u - 30]
            states[e][m].append(int(not hit))
            stats["moving" if m else "other"] += 1
            stats["moving loss" if m else "other loss"] += int(not hit)
        if t not in grid or math.floor(s) - 300 < lo:
            continue
        stats["hit" if hit else "miss"] += 1
        stats["Y"] += outcome(t)
        ascents.add(grid[t])
        exchanges.add(e)
        if first and t + 330 < hi:
            stats["first"] += 1
            w = match(t)
            if w is not None:
                selected.extend([w, t])
                stats["pairs"] += 1
                stats["hit pairs" if hit else "miss pairs"] += 1
                stats["control Y hit" if hit else "control Y miss"] += outcome(w)
    stats["ascents"] = len(ascents)
    stats["exchanges"] = len(exchanges)
    for t in pool:
        if outcome(t) and match(t) is not None:
            stats["hidden"] += 1
            stats["new ascent"] += int(grid[t] not in ascents)
    return stats, [
        mean(v[True]) - mean(v[False]) for v in states.values() if len(v) == 2
    ]


def main(folder):
    records, calls = read_data(folder)
    dates = defaultdict(Counter)
    diffs = defaultdict(list)
    for b in origin:
        stats, contrasts = pressure(b, records, calls)
        dates[b[:3]].update(stats)
        diffs["090+091" if b[:3] in ("090", "091") else b[:3]].extend(contrasts)
    keys = [
        "moving",
        "moving loss",
        "other",
        "other loss",
        "hit",
        "miss",
        "Y",
        "ascents",
        "exchanges",
        "first",
        "pairs",
        "hit pairs",
        "miss pairs",
        "control Y hit",
        "control Y miss",
        "hidden",
        "new ascent",
    ]
    print(
        "date | "
        + " | ".join(keys)
        + " | upper risk with one extra, also on new ascent"
    )
    for date, c in dates.items():
        print(
            date,
            *[c[key] for key in keys],
            *[
                round(int(c[k] > 0) / (c["pairs"] + 1), 5) if c["pairs"] else "-"
                for k in ("hidden", "new ascent")
            ],
            sep=" | ",
        )
    print("exchange contrast", mean(mean(v) for v in diffs.values() if v))
    print("total", dict(sum(dates.values(), Counter())))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
