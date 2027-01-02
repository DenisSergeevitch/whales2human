"""Post-score diagnostics only. Both checks use observations after the decision."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import angles as g
import roll


def positions():
    table = g.prev.ROOT/'bouts.csv'
    g.prev.verify(table, 'faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7')
    bouts = defaultdict(list)
    with table.open() as f:
        for row in csv.DictReader(f):
            bouts[row['tag']].append((int(row['start_s']), int(row['end_s']), row['tag_position']))
    return bouts


def position(bouts, tag, t):
    intervals = [(a, b, label) for a, b, label in bouts[tag] if a <= t+30 and b > t-180]
    if not intervals or intervals[0][0] > t-180 or intervals[-1][1] <= t+30:
        return 'unknown'
    assert all(a[1] == b[0] for a, b in zip(intervals, intervals[1:]))
    labels = {v[2] for v in intervals}
    return 'moved' if 'moved' in labels else 'unknown' if 'unknown' in labels else 'ok'


def run(tags, vec):
    stays, bouts = roll.axes(), positions()
    rows, _ = g.collect(tags, vec)
    clean, groups = [], defaultdict(list)
    counts = Counter()
    print('B issue A-position B-position ascent >=20 m in 60s')
    for r in rows:
        a, b = position(bouts, r.a_name, r.u), position(bouts, r.b_name, r.v)
        if a == b == 'ok':
            clean.append(r)
        counts[r.gap, a, b] += 1
        tag = tags[r.b_name]
        if r.target is None or not tag.covered(r.v, r.v+60):
            continue
        up = tag.depth(r.v)-tag.depth(r.v+60) >= 20
        if r.gap:
            print(*r.key, a, b, int(up))
        times = [r.v+k for k in range(0, 31, 5)]
        lower = roll.readings(vec, stays, r.b_name, times)
        if lower is not None:
            groups[r.gap, up].append(lower[0])
    print("position counts (gap, A, B)", sorted(counts.items()))
    print("gap rise n reach20 e0 e5")
    for key, values in sorted(groups.items()):
        print(*key, len(values), *(np.sum(np.array(values) >= level) for level in (20, 30)))
    g.summary("both positions ok", clean)


if __name__ == '__main__':
    run(*g.read(Path(sys.argv[1])))
