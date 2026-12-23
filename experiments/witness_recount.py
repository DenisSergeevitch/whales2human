"""Independent reconstruction of #303 using a bipartite prefix graph."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from itertools import accumulate
from pathlib import Path
from statistics import mean


MS = 10**6
S = 1000*MS
PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# Left, right, onset difference in ns, slope magnitude in 0.1 ms/hour.
TAGS = [("sw119a", "sw119b", 1870160800000, 488),
        ("sw078a", "sw078c", 2466837950000, 3356),
        ("sw090a", "sw090b", 1449713750000, 203)]


def report(*args):
    print(*args, file=sys.stderr)


def run(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected the pinned S01 CSV")
    recorder, excerpts = defaultdict(list), defaultdict(list)
    times, rec, role = {}, {}, {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row, data in enumerate(csv.DictReader(stream), 2):
            tag = data["REC"][:6]
            if not any(tag in pair[:2] for pair in TAGS):
                continue
            rec[row], role[row] = data["REC"], data["Whale"]
            recorder[tag].append(row)
            excerpts[rec[row]].append(row)
            fields = ["TsTo"] + [f"ICI{i}" for i in range(1, int(data["nClicks"]))]
            times[row] = list(accumulate(round(Decimal(data[f])*S) for f in fields))

    def cue(b, k):
        first, l, r = times[b][k-3:k]
        small, big = sorted((l-first, r-l))
        if not (30*MS <= small <= big <= 300*MS and 5*big <= 6*small):
            return None
        marks = [(a, j, t) for a in excerpts[rec[b]] if a != b
                 for j, t in enumerate(times[a], 1) if l <= t <= r]
        if len(marks) != 1:
            return None
        a, j, t = marks[0]
        if min(r-t, t-l) <= 2*MS or role[a] == role[b] or j < 2:
            return None
        previous = times[a][j-2]
        if previous < l and 30*MS <= t-previous <= 300*MS:
            return a, j, int(2*t > l+r) - int(2*t < l+r)

    output, errors = [], []
    for left, right, offset, magnitude in TAGS:
        decisions = {}
        for b in recorder[left]:
            for k in range(3, len(times[b])+1):
                local = cue(b, k)
                if local:
                    decisions[b] = (k, *local)
                    break

        def graph(slope=0, center2=0, shift=0):
            # Scale all residuals to integers even for a half-ns median.
            scale = 2*3600*10000
            edges = []
            for u in recorder[left]:
                t = times[u][0]
                ref = scale*(t-offset-shift*S) - slope*(2*t-center2)
                for v in recorder[right]:
                    if abs(ref-scale*times[v][0]) <= 100*MS*scale:
                        edges.append((u, v))

            @cache
            def pairs(k):
                links = []
                for u, v in edges:
                    x, y = times[u], times[v]
                    if min(len(x), len(y)) < k:
                        continue
                    if all(abs((x[i]-y[i])-(x[i-1]-y[i-1])) <= MS for i in range(1, k)):
                        links.append((u, v))
                degree = Counter(i for edge in links for i in edge)
                return {u: v for u, v in links if degree[u] == degree[v] == 1}
            return pairs

        def match(pairs):
            hits = {b: pairs(k)[b] for b, (k, *_) in decisions.items() if b in pairs(k)}
            count = Counter(hits.values())
            return {(b, v) for b, v in hits.items() if count[v] == 1}

        def score(b, v, pairs):
            k, a, j, sign = decisions[b]
            other = cue(v, k)
            same = bool(other and j == other[1] and pairs(j).get(a) == other[0])
            return other or ("NA", "NA", "NA"), int(same), int(same and sign == other[2])

        pairs = graph()
        matched = match(pairs)
        report(left, "eligible", len(decisions), "pairs", len(matched))
        starts = sorted(times[b][0] for b, v in matched)
        center2 = starts[(len(starts)-1)//2] + starts[len(starts)//2]
        for slope in (-magnitude, 0, magnitude):
            stressed = graph(slope, center2)
            links = match(stressed)
            scores = [score(b, v, stressed) for b, v in links]
            report("drift", slope/10, "pairs", len(links), "changed", sorted(links ^ matched),
                   "A matched", sum(m for _, m, f in scores), "full", sum(f for _, m, f in scores))
        for shift in range(-10, 11):
            if shift:
                decoy = graph(shift=shift)
                false = sum(score(b, v, decoy)[1] for b, v in matched)
                if false:
                    report("shift A matches", shift, false)

        date = []
        for b, v in matched:
            k, a, j, sign = decisions[b]
            other, same, full = score(b, v, pairs)
            y = [times[i][k]-times[i][k-1] if k < len(times[i]) else "NA" for i in (b, v)]
            output.append((b, v, k, a, j, sign, *other, same, full, *y))
            if "NA" not in y:
                first, l, r = times[b][k-3:k]
                avg, step = (r-first)/2, 5*MS*sign
                date.append([abs(t-p)/MS for t in y for p in (avg, r-l, avg+step, avg-step)])
        errors.append(list(map(mean, zip(*date))))
        report(left, "scored", len(date), "MAE", *errors[-1])
    report("equal date MAE, left then right, M G plus minus", *map(mean, zip(*errors)))
    for row in sorted(output):
        print(*row, sep="\t")


if __name__ == "__main__":
    run(Path(sys.argv[1]) / "S01" / "sperm-whale-dialogues.csv")
