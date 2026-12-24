"""T-1196. Conditional exit counts as the hypothetical sound boundary varies."""
import csv
import runpy
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations
from math import isfinite
from pathlib import Path
from typing import NamedTuple


class Exit(NamedTuple):
    tag: str
    train: int
    end_a: int
    end_b: int
    stop: int
    direct: int  # 1, 0, or -1 when joint follow-up runs out


def inventory(path, old):
    # Use a one-second pad on each side of printed GMT stamps.
    tracks = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["ind"].removeprefix("sw17_") not in old:
                t = datetime.fromisoformat(r["GMTtime"])
                tracks[r["ind"]].append((t, t + timedelta(seconds=float(r["duration"]))))
    spans = []
    for tag, rows in sorted(tracks.items()):
        a, b = min(r[0] for r in rows), max(r[1] for r in rows)
        spans.append((a - timedelta(seconds=1), b + timedelta(seconds=1), tag))
        print("span", tag, len(rows), a.isoformat(), b.isoformat())
    gaps = [((y[0]-x[1]).total_seconds(), x[2], y[2])
            for x, y in combinations(sorted(spans), 2)]
    print("remaining", len(tracks), sum(map(len, tracks.values())), len(gaps),
          sum(t <= 0 for t, _, _ in gaps), "closest", *min(gaps))


def collect(api, data, day, offset):
    lo, hi = (v*1000 for v in api["SCHEDULE"][day][:2])
    tags = [day+"a", day+"b"]
    z = {tags[0]: data[tags[0]], tags[1]: [
        r._replace(start=r.start+offset, end=r.end+offset) for r in data[tags[1]]]}
    out = []
    for a, b in (tags, tags[::-1]):
        starts = [r.start for r in z[b]]
        for x in z[a]:
            s = (x.end-1)//15000*15000
            j = bisect_right(starts, s)-1
            if j < 0 or s < lo or s+15000 > hi:
                continue
            y = z[b][j]
            if not all(r.label == "RC" and lo <= r.start <= s-5000 and s < r.end
                       and isfinite(r.depth) and isfinite(r.pitch) for r in (x, y)):
                continue
            if y.end > hi:
                direct = -1
            elif j+1 < len(starts) and starts[j+1] <= hi:
                direct = int(api["switch"](z[b], j))
            else:
                direct = 0 if y.end+1000 <= hi else -1
            out.append(Exit(b, y.row, x.end, y.end, hi, direct))
    return sorted(out, key=lambda r: r.end_a)


def ranges(r, delay):
    # Post window for this event is (d,d+90s] in A-relative time.
    # A censored end beyond joint coverage can be anywhere after coverage.
    if r.end_b > r.stop:
        return (0, int(r.stop < r.end_a+delay),
                0, int(r.stop < r.end_a+delay+90000))
    lag = r.end_b-r.end_a
    pre = delay-90000 < lag <= delay
    post = delay < lag <= delay+90000
    return (int(pre and r.direct == 1), int(pre and r.direct != 0),
            int(post and r.direct == 1), int(post and r.direct != 0))


def cuts(r, limit):
    # First integer ms of every constant segment. Both endpoints matter.
    lag = r.end_b-r.end_a
    edge = r.stop-r.end_a+1
    return {x for x in (0, limit, lag-90000, lag, lag+90000, edge-90000, edge)
            if 0 <= x <= limit}


def free(rows, limit):
    sums = [0]*4
    for r in rows:
        values = [ranges(r, d) for d in cuts(r, limit)]
        for i, col in enumerate(zip(*values)):
            sums[i] += (min if i%2 == 0 else max)(col)
    return sums


def common(groups, shift, mode):
    points = sorted(set().union(*(cuts(r, 38000) for rows in groups for r in rows)))
    a, b = map(len, groups)
    values = []
    previous = None
    for d in points:
        left, right = [[sum(c) for c in zip(*(ranges(r, d) for r in rows))]
                       for rows in groups]
        lower, upper = b*left[2]-a*right[3], b*left[3]-a*right[2]
        values.append((lower, upper, d))
        sign = int(lower > 0)-int(upper < 0)
        if sign != previous:
            print("order", shift, mode, d, sign, *left[2:], *right[2:])
            previous = sign
    low = min(values, key=lambda r:r[0])
    high = max(values, key=lambda r:r[1])
    return low[0], high[1], a*b, low[2], high[2]


def main(path):
    api = runpy.run_path(str(Path(__file__).with_name("coda_1120.py")))
    data = api["read"](path)  # verifies S299R SHA-256 before either analysis
    inventory(path, data)
    for shift in (0, -2000, 2000):
        panels = [collect(api, data, day, shift) for day in ("182","186")]
        for mode in ("first", "all"):
            groups = []
            for rows, day, cap in zip(panels, ("182","186"), (30000,38000)):
                if mode == "first":
                    rows = list({(r.tag, r.train):r for r in reversed(rows)}.values())
                groups.append(rows)
                for delay in sorted({cap, 38000}):
                    print("free", shift, mode, day, delay, len(rows), *free(rows, delay))
            print("common", shift, mode, *common(groups, shift, mode))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
