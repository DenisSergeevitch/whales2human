"""Check the span thresholds independently by advancing and editing lines."""
from bisect import bisect_right
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import rebuild, remove_close, independent


def edited(rows, k, delta, gap):
    times = [s for s, _, _ in rows]
    states = {((0, 0),)*k: 0}
    for i, (s, end, n) in enumerate(rows):
        options = [end, max(end-delta, s+(n-1)*gap)]
        updated = {}
        for tails, val in states.items():
            next_tails = [(j if j > i+1 else 0, c if c == n else -abs(c))
                          for j, c in tails]
            for h, (j, c) in enumerate(tails):
                if j or c == -n:
                    continue
                for cost, last in enumerate(options):
                    slot = bisect_right(times, last)
                    line = (slot if slot > i+1 else 0, n)
                    key = tuple(sorted(next_tails[:h]+[line]+next_tails[h+1:]))
                    updated[key] = min(updated.get(key, len(rows)+1), val+cost)
        states = updated
    return min(states.values(), default=None)


def check(rows, k, gap):
    points = sorted({end-t for i, (_, end, _) in enumerate(rows)
                     for t, _, _ in rows[i+1:] if end >= t})
    if edited(rows, k, points[-1]+1, gap) is None:
        return "impossible"
    lo, hi = 0, len(points)
    while lo+1 < hi:
        mid = (lo+hi)//2
        if edited(rows, k, points[mid], gap) is None:
            lo = mid
        else:
            hi = mid
    above = points[hi] if hi < len(points) else points[lo]+1
    assert edited(rows, k, points[lo], gap) is None
    return str((points[lo]*1000).normalize()), edited(rows, k, above, gap)


if __name__ == "__main__":
    for day, block in remove_close(rebuild(sys.argv[1], "S19A")):
        if block[0][0] in {326, 959, 1260, 3120}:
            rows = [(t[0], t[-1], len(t)) for _, t in block]
            k = independent(rows, False)[0]+1
            print(day, block[0][0], k, check(rows, k, D(".015")), check(rows, k, D(0)))
