import csv
import hashlib
import io
import math
import sys
import zipfile
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

import rdata

buzz, minute = map(Path, sys.argv[1:])
assert hashlib.sha256(buzz.read_bytes()).hexdigest() == "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
assert hashlib.sha256(minute.read_bytes()).hexdigest() == "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
classes = dict(rdata.conversion.DEFAULT_CLASS_MAP, POSIXct=lambda x, attrs: x)
table = rdata.read_rda(minute, constructor_dict=classes)["mtab"]
with zipfile.ZipFile(buzz) as z:
    rows = list(csv.DictReader(io.TextIOWrapper(z.open("IsojunnoMiller_2018_btab.csv"))))

times = {}
good = defaultdict(dict)
ends = {}
for tag, clock in zip("199a 199b 199c 182a 182b 186a 186b".split(),
                      "11:05:47 12:43:15 14:57:12 16:55:53 17:17:16 17:03:51 23:08:58".split()):
    key = ("sw05_" if tag.startswith("199") else "sw17_") + tag
    data = table[table.Tag_ID == key].sort_values("Start_UTC")
    origin, = set(data.Start_UTC - data.sfromtot)
    assert datetime.fromtimestamp(origin, timezone.utc).strftime("%H:%M:%S") == clock
    first = int(data.Start_UTC.iloc[0])
    assert data.Start_UTC.diff().dropna().eq(60).all()
    marks = sorted((round(origin + float(r["sfromtot"]), 3), float(r["duration"]))
                   for r in rows if r["ind"] == key)
    times[tag] = seq = [t for t, d in marks]
    assert len(set(seq)) == len(seq)
    for t, d in marks:
        ends[tag, t] = t + d
    for m in data.itertuples():
        u = int(m.Start_UTC)
        if math.isfinite(m.nBUZZ) and bisect_left(seq, u+60)-bisect_left(seq, u) == m.nBUZZ:
            good[tag][u] = m
    print(tag, clock, first % 60, len(seq), len(good[tag]), len(data))
    times[tag, "grid"] = first


def floor(tag, t):
    return int(t - (t-times[tag, "grid"]) % 60)


def covered(tag, lo, hi):
    return all(u in good[tag] for u in range(floor(tag, lo), floor(tag, hi)+1, 60))


def cue(a, t, shift):
    return bisect_left(times[a], t-30-shift) - bisect_left(times[a], t-150-shift)


shifts = [0, 60, 120, 180, -10, 10]
for group, letters in [("199", "abc"), ("182", "ab"), ("186", "ab")]:
    counts = Counter()
    sample = []
    last = -math.inf
    for t, b, a, i in sorted((t, group+b, group+a, i)
                             for b, a in zip(letters, letters[1:]+letters[0])
                             for i, t in enumerate(times[group+b])):
        seq = times[b]
        j = bisect_left(seq, t-180)
        if i and seq[i-1] >= t-30:
            counts["recent"] += 1
            continue
        if not covered(b, t-180, t+30):
            counts["Bcoverage"] += 1
            continue
        if not covered(a, t-340, t-.001):
            counts["Acoverage"] += 1
            continue
        motion = []
        for tag in (b, a):
            m = good[tag][floor(tag, t)-60]
            motion.extend([m.depth_mean/200, m.fl_rate/10])
        if not all(map(math.isfinite, motion)):
            counts["motion"] += 1
            continue
        if t-last <= 30:
            counts["overlap"] += 1
            continue
        last = t
        n = cue(a, t, 0)
        x = [i-j, (t-seq[i-1])/60 if i > j else 3, *motion, int(n > 0)]
        y = int(bisect_right(seq, t+30) > i+1)
        assert y == any(t < s <= t+30 for s in seq)
        assert n == sum(t-150 <= s < t-30 for s in times[a])
        counts["kept"] += 1
        counts["hits"] += y
        counts["cluster"] += n >= 2
        counts["clusterHits"] += y and n >= 2
        counts["sameMinute"] += y and floor(b, t) == floor(b, seq[i+1])
        counts["short"] += y and seq[i+1]-t <= 5
        counts["overlappingMarks"] += y and seq[i+1] <= ends[b, t]
        near = any(abs(t-s) <= 2 or (y and abs(seq[i+1]-s) <= 2) for s in times[a])
        counts["near"] += near
        suspect = False
        if n >= 2:
            cluster = [s for s in times[a] if t-150 <= s < t-30]
            suspect = any(
                r <= ends[a, l] or r-l <= 5 for l, r in zip(cluster, cluster[1:])
            ) or any(abs(s-r) <= 2 for s in cluster for r in seq)
        counts["suspectCluster"] += suspect
        sample.append((x, y, b, i+1, a, t, near or suspect))
    print(group, counts)
    if group == "199":
        train = sample
        assert len(train) >= 30
        continue
    losses = []
    clean = []
    own = []
    for x, y, b, index, a, t, flag in sample:
        nearest = sorted(train, key=lambda row: sum(abs(l-r) for l, r in zip(x, row[0])))[:30]
        neighbors = sorted(train, key=lambda row: sum(abs(l-r) for l, r in zip(x[:4], row[0])))[:30]
        own.append(((1+sum(row[1] for row in neighbors))/32-y)**2)
        p = (1+sum(row[1] for row in nearest))/32
        predictions = [p]+[min(1, p+.1*(cue(a, t, s) >= 2)) for s in shifts]
        losses.append([(v-y)**2 for v in predictions])
        if not flag:
            clean.append(losses[-1][0]-losses[-1][1])
        print(b, index, y, *predictions, int(flag))
    if clean:
        print("screened", group, len(clean), mean(clean))
    scores = list(map(mean, zip(*losses)))
    if scores:
        print("B-only", group, mean(own))
        print(group, *scores, "savings", *(scores[0]-s for s in scores[1:]))
