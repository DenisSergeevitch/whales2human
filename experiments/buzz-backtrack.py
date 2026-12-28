"""T-1265 / #3614. Matched two-minute returns on the six T-3404 groups."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


def retraced(z):
    return (abs(np.diff(z)).sum() - abs(z[2]-z[0])) / 2


def collect(lib, data, shift, straight):
    bins = defaultdict(list)
    lost = Counter()
    index = {row: (tag, i) for tag, x in data.items() for i, row in enumerate(x.row)}
    for names in lib["GROUPS"]:
        tags = names.split()
        source = dict(zip(tags, tags[-1:]+tags[:-1]))
        for day, row, h, (_, recent, stale) in lib["cases"](data, shift, [names]):
            tag, i = index[row]
            b, a = data[tag], data[source[tag]]
            z = b.depth
            end = i+2
            if (end >= len(z) or not np.isfinite(z[i:end+1]).all()
                    or not b.valid[i+1] or b.time[end] > min(b.stop, a.stop+shift)):
                lost[day, "follow", recent] += 1
                continue
            if straight and (z[i]-z[i-1])*(z[i-1]-z[i-2]) < 0:
                lost[day, "turn", recent] += 1
                continue
            run = np.count_nonzero(~(z[:i] >= 100))
            key = day, tag, run, h[9] > 0, h[15] > 0
            f = np.array(h[:4]+h[8:12]) / ([100, 30, 100, .5]*2)
            bins[key].append((i, row, f, recent, stale, retraced(z[i:end+1]),
                              retraced(z[i-5:i-2])))
    print("excluded", shift, straight, dict(lost))
    return bins


def match(bins, column):
    totals = Counter()
    values = defaultdict(list)
    for (day, tag, *_), rows in bins.items():
        controls = {x[0]: x for x in rows if not x[column]}
        totals[day, 0] += len(controls)
        for x in rows:
            if not x[column]:
                continue
            totals[day, 1] += 1
            options = [(abs(y[2]-x[2]).sum()+abs(j-x[0])/15, j)
                       for j, y in controls.items() if 3 <= abs(j-x[0]) <= 15]
            if options:
                cost, j = min(options)
                y = controls.pop(j)
                print("pair", day, tag, x[1], y[1], *x[5:], *y[5:], cost)
                values[day].append([x[5], y[5], x[6]-y[6], x[5] <= y[5]])
    result = {}
    for day in sorted({key[0] for key in totals}):
        pairs = values[day]
        print("day", day, totals[day, 1], totals[day, 0], len(pairs),
              np.mean(pairs, axis=0) if pairs else "-", sum(p[3] for p in pairs))
        if len(pairs) >= 5:
            result[day] = np.mean(pairs, axis=0)
    return result


def main(path, reader):
    if sha256(reader.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
            "18acb633a670b18a8745b88fb90b8d2daaa80a2697abd79480486137f9edb106"):
        raise ValueError("Expected T-3404 reader at a361d58cd")
    lib = runpy.run_path(str(reader))
    data = lib["read"](path)
    for shift, straight in [(0, False), (-15000, False), (15000, False), (0, True)]:
        print("trial", shift, straight)
        bins = collect(lib, data, shift, straight)
        recent, stale = match(bins, 3), match(bins, 4)
        days = sorted(recent.keys() & stale.keys())
        for result in (recent, stale):
            if days:
                a, b, pre, _ = np.mean([result[d] for d in days], axis=0)
                delta = [result[d][0]-result[d][1] for d in days]
                print("mean", days, a, b, a-b, pre, "omit",
                      [np.delete(delta, k).mean() for k in range(len(days))] if len(days)>1 else [])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
