"""T-801 post hoc sensitivity. Freeze cues and controls in A-local time."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gap_activity as ga
import vowel_move as vm


def coda_shifts(root):
    codas, _ = vm.load(root)
    shifts = {}
    for d, off in ga.OFF.items():
        a, b = sorted(k for k in ga.S06 if k.startswith(d))
        offset, n = vm.clock(codas[a], codas[b])
        shifts[d] = round(-100*offset)-off
        print("coda", d, n, offset, shifts[d])
    return shifts


def win(r, c):
    return .5+.5*np.sign(r.growth-c.growth)


def fixed(pairs, norms, shifts, details, sensor_index=None):
    rows = defaultdict(list)
    for (tag, t), (r, c) in pairs.items():
        d = tag[:3]
        second = tag != d+"a"
        # Keep A's original cutoff. Convert it to B using the new offset.
        change = -shifts[d] if second else shifts[d]
        values = []
        for case in (r, c):
            cs = (case.t+30)*100 - (ga.OFF[d] if second else 0) + change
            k = cs//10 if sensor_index is None else sensor_index(tag, cs)
            if k is None:
                break
            v = norms[tag][k-199:k+101]
            if len(v) != 300 or not np.isfinite(v).all():
                break
            power = np.mean(np.diff(v.reshape(3, 100), axis=1)**2, axis=1)
            if min(power) <= 0:
                break
            # Same operation order as the original score, including ties.
            values.append(np.diff(np.log(np.sqrt(power))))
        if len(values) < 2:
            print("missing", tag, t)
            continue
        old = win(r, c)
        new = .5+.5*np.sign(values[0]-values[1])
        if change == 0:
            np.testing.assert_array_equal(old, new)
        rows[d].append([*new, new[1] > old[1], new[1] < old[1]])
        if details:
            print("fixed", tag, t, c.t, change, *values[0], *values[1])
    means = []
    for d, entries in sorted(rows.items()):
        print("day", d, len(entries), *np.sum(entries, axis=0))
        means.append(np.mean(entries, axis=0)[:2])
    print("average", *np.mean(means, axis=0))
    if len(means) > 1:
        v = np.array(means)[:, 1]
        print("leave out", (v.sum()-v)/(len(v)-1))


def membership(before, after):
    parts = defaultdict(list)
    counts = [Counter(tag[:3] for tag, _ in sample) for sample in (before, after)]
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        kind = ("added" if old is None else "removed" if new is None else
                "same" if old[1].t == new[1].t else "rematched")
        x = win(*old)[1] if old else 0
        y = win(*new)[1] if new else 0
        d = key[0][:3]
        change = (y/counts[1][d]-x/counts[0][d])/len(counts[0])
        parts[kind].append([x, y, change,
                            bool(old and new and old[0].row == new[0].row),
                            bool(old and new and old[0].row == new[0].row
                                 and old[1].row == new[1].row)])
    for kind, items in sorted(parts.items()):
        print("grid", kind, len(items), *np.sum(items, axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    data = ga.read(args.table)
    original = ga.match(ga.sample(data, args.root))
    shifted = ga.match(ga.sample(data, args.root, 2), details=args.rows)
    membership(original, shifted)
    norms = {tag: ga.sensors(args.root, tag)[1] for tag in ga.S06}
    for cs in (0, 200, -200):
        print("fixed shift cs", cs)
        fixed(original, norms, dict.fromkeys(ga.OFF, cs), args.rows)
    print("fixed coda")
    fixed(original, norms, coda_shifts(args.root), args.rows)
