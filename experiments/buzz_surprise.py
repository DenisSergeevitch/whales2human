import csv
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

from .buzz_ends import ORIGIN, SPAN, read


def histories(marks, motion):
    counts = defaultdict(Counter)
    histories = {}
    pool = {}
    for tag, series in marks.items():
        day = tag[:3]
        lo, hi = SPAN[day]
        lo = max(lo, max(t for k, t in ORIGIN.items() if k.startswith(day)))
        rows = sorted(series)
        for i, (s, e, key) in enumerate(rows):
            count = counts[day]
            count["starts"] += 1
            if e > hi*1000:
                count["late"] += 1
                continue
            if i < 3 or rows[i-3][0] < lo*1000:
                count["history"] += 1
                continue
            gaps = [rows[j][0]-rows[j-1][1] for j in range(i-2, i+1)]
            if min(gaps) <= 0 or max(gaps) > 900000 or gaps[-1] < 10000:
                count["spacing"] += 1
                continue
            prior = [(b-a)/1000 for a, b, _ in rows[i-3:i]]
            center = median(prior)
            histories[key] = center
            depth, speed = motion[rows[i-1][2]]
            if not math.isfinite(depth+speed):
                count["motion"] += 1
                continue
            features = (depth/100, speed, math.log(gaps[-1]/1000),
                        math.log(center), math.log(prior[-1]))
            pool[key] = (features, (e-s)/1000-center, tag, s, rows[i-1][1])
    return counts, histories, pool


def predict(pool, key):
    features, _, tag, *_ = pool[key]
    neighbors = sorted((sum(abs(x-y) for x, y in zip(features, other)), name, change)
                       for name, (other, change, k, *_) in pool.items()
                       if k[:3] != tag[:3])
    assert len(neighbors) >= 15
    return median(r[2] for r in neighbors[:15])


def evaluate(marks, motion, lead=30, shifted=None, offset=0, details=False):
    counts, centers, pool = histories(marks, motion)
    groups = defaultdict(list)
    for key, (_, change, tag, start, last) in pool.items():
        day = tag[:3]
        count = counts[day]
        others = []
        for k, series in marks.items():
            if k == tag or k[:3] != day:
                continue
            delta = offset*1000 if k == shifted else 0
            others.extend((s+delta, e+delta, a, k) for s, e, a in series
                          if s+delta <= start)
        others.sort()
        if not others or others[-1][0] <= last:
            count["no_intervening"] += 1
            continue
        s, e, a, k = others[-1]
        if any(t == s or u > start for t, u, *_ in others[:-1]):
            count["conflict"] += 1
            continue
        if not lead*1000 <= start-e <= 300000:
            count["lead"] += 1
            continue
        if a not in centers:
            count["A_history"] += 1
            continue
        long = (e-s)/1000 >= 1.5*centers[a]
        base = max(1, centers[key]+predict(pool, key))
        actual = centers[key]+change
        groups[tag, k].append((start, key, a, long, actual, base, abs(change)))
    for day in sorted(counts):
        losses = []
        for (tag, k), rows in sorted(groups.items()):
            if tag[:3] != day:
                continue
            rows.sort()
            flags = [r[3] for r in rows]
            for i, (_, b, a, flag, y, base, simple) in enumerate(rows):
                shifted_flags = flags[i+1:]+flags[:i] or [flag]
                rotation = mean(abs(y-base-f) for f in shifted_flags)
                loss = (abs(y-base-flag), abs(y-base), simple, rotation)
                losses.append(loss)
                counts[day]["long" if flag else "ordinary"] += 1
                if details:
                    print(b, a, int(flag), round(y, 4), round(base, 4), *map(lambda x: round(x, 5), loss))
        if details or shifted is None or shifted.startswith(day):
            print(day, lead, shifted, offset, dict(counts[day]),
                  *(round(mean(x), 6) for x in zip(*losses)))


def main(path):
    marks, _ = read(path)
    with zipfile.ZipFile(path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as f:
        motion = {r[""]: tuple(float(r[x]) if r[x] != "NA" else math.nan
                               for x in ("depth_mean", "vspeed_mean"))
                  for r in csv.DictReader(io.TextIOWrapper(f))}
    evaluate(marks, motion, details=True)
    evaluate(marks, motion, lead=60)
    for tag in ORIGIN:
        for shift in (-5, 5):
            evaluate(marks, motion, shifted=tag, offset=shift)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
