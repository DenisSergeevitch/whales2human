"""Independent direct CSV scan of the finite W01 displacement menu."""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean


def prefix(gaps):
    if any(t < .015-1e-8 for t in gaps[:8]) or max(gaps[:2]) > .23+1e-7:
        return None
    start = 0
    if max(gaps[:2]) >= .1-1e-10:
        start = 2 if gaps[0] < gaps[1] else 1
    mid = sorted(gaps[start:start+6])
    pace = (mid[2]+mid[3])/2
    if not .03 <= pace <= .06:
        return None
    crossing = next((k for k in range(8, len(gaps)+1) if gaps[k-1] >= .1), None)
    return pace, crossing, gaps


def replay(calls):
    by_prefix = defaultdict(list)
    decisions = {}
    for line, entry in calls.items():
        if entry is None:
            continue
        rate, crossing, gaps = entry
        for k in range(8, len(gaps)+1):
            point = (sum(gaps[:k]), rate, line, int(len(gaps) < k+3))
            if crossing == k:
                decisions[line] = k, point
                break
            by_prefix[k].append(point)
    result = {}
    for line, (k, (elapsed, rate, _, hit)) in decisions.items():
        candidates = [(abs(elapsed-t)+4*abs(rate-p), i, y)
                      for t, p, i, y in by_prefix[k]
                      if abs(rate-p) <= .01 and abs(elapsed-t) <= .1]
        if candidates:
            peers = sorted(candidates)[:3]
            result[line] = hit-fmean(y for _, _, y in peers)
    return result


def main(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"):
        raise ValueError("Expected S02")
    days = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            g = [float(t) for k, t in r.items() if k.startswith("ICI") and t and float(t)]
            if len(g) >= 8:
                days[r["date"]][line] = g
    original, worst = [], []
    count = affected = maximum = 0
    for date, calls in sorted(days.items()):
        entries = {line: prefix(g) for line, g in calls.items()}
        baseline = replay(entries)
        if not baseline:
            continue
        old = minimum = fmean(baseline.values())
        lost = False
        for line, g in calls.items():
            keep = entries[line]
            for index, (a, b) in enumerate(zip(g, g[1:])):
                for shift in (.001, -.001):
                    if a+shift <= 0 or b-shift <= 0:
                        continue
                    count += 1
                    entries[line] = prefix(g[:index]+[a+shift, b-shift]+g[index+2:])
                    new = replay(entries)
                    changed = sum(new.get(i) != baseline.get(i)
                                  for i in new.keys() | baseline.keys() if i != line)
                    maximum = max(maximum, changed)
                    affected += changed > 0
                    lost |= not new
                    minimum = min(minimum, fmean(new.values()) if new else 0)
            entries[line] = keep
        original.append(old)
        worst.append(minimum)
        if old > minimum or lost:
            print(date, old, minimum, "lost", lost)
    print("moves, dates, spill moves, max spill", count, len(worst), affected, maximum)
    print("mean and minima", fmean(original),
          fmean(original)-max(x-y for x, y in zip(original, worst))/len(worst), fmean(worst))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
