"""T-775 clock correction. All recording dates were previously examined."""
import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace_transfer as pt


def measured(day, pair, start):
    if day != "sw15_078" or pair == "ab":
        return True
    if pair == "cd":
        return start >= 16346
    if pair in ("ac", "bc"):
        return 100*(start+40) <= 1634600+pt.PAIRS[day][pair]
    return False


def keep(row):
    return measured(row[0], "".join(sorted(row[1])), row[2])


def past(data, rows):
    """Rebuild both histories without the target bin, including later abstentions."""
    found = {}
    reasons = Counter()
    for day, pairs in pt.PAIRS.items():
        for pair, off in pairs.items():
            tracks = []
            for k, tag in enumerate(pair):
                t, z, ids = data[day+tag]
                tracks.append((t+k*off*(pt.S//100), z, ids))
            first = max(r[0][0] for r in tracks)
            last = min(r[0][-1] for r in tracks)
            for s in range(int(first//pt.BLOCK)*40, int(last//pt.S)+1, 40):
                if not measured(day, pair, s):
                    reasons["clock"] += 2
                    continue
                start = s*pt.S
                h = []
                for t, z, ids in tracks:
                    lo, hi = t.searchsorted([start, start+3*pt.BIN])
                    h.append(pt.measure(t[lo:hi], z[lo:hi], ids[lo:hi], start))
                if any(not np.isfinite(v[1][:3]).all() or
                       not np.isfinite(v[2][1:3]).all() for v in h):
                    reasons["history"] += 2
                    continue
                peak, n = pt.shared(h[0][0], h[1][0])
                if peak >= 4 and 5*peak >= n:
                    reasons["collision"] += 2
                    continue
                for a, b, order in [(*h, pair), (*h[::-1], pair[::-1])]:
                    x, y = a[1], b[1]
                    base = .25*(y[1]-y[2])
                    delta = x[2]-x[1]
                    found[day, order, s] = (a[3], b[3], base, base+.1*delta, delta > 0)
    print("history screen", reasons, "issued", len(found),
          "slower", sum(v[-1] for v in found.values()))
    for day, order, s, ra, rb, _, x, delta, _ in rows:
        a, b, p, q, _ = found.pop((day, order, s))
        assert (a, b) == (ra, rb)
        assert p == .25*(x[1]-x[2]) and q == p+.1*delta
    print("no regular continuation", len(found), "slower", sum(v[-1] for v in found.values()))


def run(path, details):
    data = pt.read(path)
    for tag, (t, _, _) in data.items():
        print("extent", tag, t[0]/pt.S, t[-1]/pt.S)
    original = list(pt.sample(data))
    primary = [r for r in original if keep(r)]
    for pair in pt.PAIRS["sw15_078"]:
        part = [r for r in original if r[0] == "sw15_078" and sorted(r[1]) == list(pair)]
        print("March pair", pair, len(part), sum(map(keep, part)))
    print("original", len(original), "retained", len(primary),
          "distinct B anchors", len({r[4] for r in primary}))
    early = [r for r in pt.sample(data, past_only=True) if keep(r)]
    past(data, early)
    for label, rows in [
            ("measured", primary),
            ("without cd", [r for r in primary if sorted(r[1]) != ["c", "d"]]),
            ("without April", [r for r in primary if r[0] != "sw15_091"]),
            ("strict", [r for r in primary if r[5]]),
            ("past only", early)]:
        print("fit", label)
        pt.score(rows, details and label == "measured")
    # Post hoc clock stress, including a moving boundary on a/c and b/c.
    for shift in (-2, 2):
        shifted = []
        for row in pt.sample(data, shift):
            day, order, start = row[:3]
            pair = "".join(sorted(order))
            if measured(day, pair, start-shift if pair in ("ac", "bc") else start):
                shifted.append(row)
        print("stress", shift)
        pt.score(shifted, False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.file, args.rows)
