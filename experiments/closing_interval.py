"""Re-read LATTE on the rotated page and bound the cue alone at fixed choices."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import pymupdf


def read(path):
    with pymupdf.open(path) as doc:
        dots = doc[378].get_drawings()
    points = defaultdict(dict)
    counts = Counter()
    for dot in dots:
        if dot["type"] != "f":
            continue
        x1, y1, x2, y2 = dot["rect"]
        x, y = (x1+x2)/2, (y1+y2)/2
        k = round((569.941-y)*13748/(569.941-165.157))
        assert abs(2450+3*k-(10000+(495.850-y)*30000/(495.850-201.411))) < 1.5
        red, green, _ = dot["fill"]
        line = 1 if red else 2 if green else 0
        if x > 280:
            tag = ((0, 1), (1, 2), (0, 2))[line]
            value = (421.353-x)*3000/(421.353-286.645)
        else:
            tag = line
            value = (x-93.548)*800/(262.416-93.548)
        assert tag not in points[k]
        points[k][tag] = value
        counts[tag] += 1
    print("counts", counts)
    for row in points.values():
        for pair in combinations(range(3), 2):
            if not all(i in row for i in pair):
                row.pop(pair, None)
        ranges = [val for key, val in row.items() if isinstance(key, tuple)]
        if len(ranges) == 3 and 2*max(ranges) > sum(ranges)+20:
            for pair in combinations(range(3), 2):
                del row[pair]
    return {i//20: v for i, v in points.items() if i % 20 == 0}


def observations(data):
    for t in range(4, max(data)-1):
        clock = 40182+60*t
        if 925*60 < clock < 945*60:
            continue
        history = [data[k] for k in (t-2, t-1, t)]
        for b in range(3):
            if not all(b in data[k] for k in [t-4, t-3, t-2, t-1, t, t+2]):
                continue
            depth = [v[b] for v in history]
            if min(depth) < 200 or depth[2] < 300 or depth[1]-depth[2] >= 30:
                continue
            options = []
            for a in range(3):
                key = tuple(sorted((a, b)))
                if a == b or not all(key in v and v[a] >= 200 for v in history):
                    continue
                r = np.array([v[key] for v in history])
                z = np.array([abs(v[b]-v[a]) for v in history])
                v = r*r-z*z
                if min(v) < 10000:
                    continue
                h = np.sqrt(v)
                if max(abs(h[0]-h[1]), abs(h[1]-h[2])) <= 300:
                    options.append((h[0], a, r, z, h))
            if not options or (len(options) == 2 and options[0][0] == options[1][0]):
                continue
            _, a, r, z, h = min(options)
            own = (3*depth[2]-depth[0])/2
            shared = own+(data[t][a]-data[t-2][a])/10
            yield t, b, a, r, z, h, own, shared, data[t+2][b]


def main(path, log):
    # The bound uses the original numerical values. Below, independently
    # read the page and check the same assignments and classifications.
    from experiments.closing_range import data
    depths, ranges = data(path)
    expected = {}
    for line in log.read_text().splitlines():
        if line.startswith("decision "):
            _, b, a, t, cue, slant, fixed, change, own, shared, future = line.split()
            assert (int(t), int(b)) not in expected
            expected[int(t), int(b)] = (int(a), int(cue), int(slant), int(fixed),
                                         float(own), float(shared), float(future))
    result = defaultdict(list)

    def closing(x):
        return x[0] > x[1] > x[2] and x[0]-x[2] >= 60

    for t, b, a, r, z, h, own, shared, y in observations(read(path)):
        partner, flag, slant, fixed, *meters = expected.pop((t, b))
        fake = r[0]**2-z**2
        ok = min(fake) >= 0
        assert partner == a and flag == closing(h) and slant == closing(r)
        assert fixed == (ok and closing(np.sqrt(fake)))
        np.testing.assert_allclose(meters, [own, shared, y], rtol=0, atol=.05)
        ii = np.array([t-2, t-1, t])*20
        original_r = ranges[{(0, 1): 0, (1, 2): 1, (0, 2): 2}[tuple(sorted((a, b)))], ii]
        original_z = abs(depths[a, ii]-depths[b, ii])
        assert max(abs(original_r-r)) < .02 and max(abs(original_z-z)) < .02
        r, z = original_r, original_z
        lo = np.sqrt(np.maximum(0, (r-10)**2-(z+2)**2))
        hi = np.sqrt((r+10)**2-np.maximum(0, z-2)**2)
        certain = lo[0] > hi[1] and lo[1] > hi[2] and lo[0]-hi[2] >= 60
        possible = hi[0] > lo[1] and hi[1] > lo[2] and hi[0]-lo[2] >= 60
        assert certain <= flag <= possible
        # Apply the interval classifications to exact original losses.
        _, baseline, target = meters
        saved = abs(max(0, baseline)-target)-abs(max(0, baseline-20)-target)
        low, high = (saved*certain, saved*certain) if possible == certain else (
            min(saved, 0), max(saved, 0))
        result["early" if 40182+60*t <= 925*60 else "later"].append(
            [certain, possible, not ok, fixed, flag*saved, low, high, certain*saved,
             abs(max(0, shared)-y), abs(max(0, shared-20*flag)-y)])
    assert not expected
    for span, part in result.items():
        v = np.array(part)
        print(span, len(v), "certain, possible, invalid control, control flags",
              v[:, :4].sum(0).astype(int))
        print("saved, bounds, certain only, remeasured errors", v[:, 4:].mean(0).round(5))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
