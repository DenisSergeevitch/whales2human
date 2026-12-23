"""Recount warnings by recipient run. Use tag-local clocks for left boundaries."""
import sys
from statistics import median, mean

clock = dict(a=0, b=582.55, c=2363.91)
tags = {k: {} for k in clock}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, name, z = line.split()
        if 'sw03_253' in name:
            tags[name[-2]][float(t)] = None if z == 'NA' else float(z)
runs, warnings = {}, []
for k, z in tags.items():
    ts = sorted(z)
    starts = [0]+[j for j in range(1, len(ts)) if ts[j]-ts[j-1] >= 480]
    runs[k] = [ts[x:y] for x, y in zip(starts, starts[1:]+[len(ts)]) if ts[x] >= 480]
    begin = ts[0]
    for i, t in enumerate(ts[:-1]):
        if i and t-ts[i-1] >= 480:
            begin = t
        if ts[i+1]-t > 120 and (z[t] or 0) >= 100 and t-begin >= 600:
            warnings.append((t+120+clock[k], k))


def check(ts, at, z):
    if at-ts[0] < 300 or not any(at-5 <= t <= at for t in ts):
        return False
    v = [[z[t] for t in ts if at-q-20 < t <= at-q and z[t] is not None] for q in (0, 60)]
    return min(map(len, v)) >= 3 and median(v[0]) >= max(200, median(v[1])-30)


answers = []
for k, lists in runs.items():
    for ts in lists:
        for tick, who in sorted(warnings):
            if k == who:
                continue
            at = tick-clock[k]
            if not check(ts, at, tags[k]):
                continue
            if at+1080 <= max(tags[k]):
                delay = at-ts[0]
                peers = []
                for other in lists:
                    u = other[0]+delay
                    if other != ts and u+1080 <= max(tags[k]) and check(other, u, tags[k]):
                        peers.append(u < other[-1] <= u+600)
                if peers:
                    answers.append((at < ts[-1] <= at+600, mean(peers)))
            break
print(len(answers), *map(sum, zip(*answers)))
