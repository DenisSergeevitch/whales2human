"""Use the nullable side of the same directed rows as prediction target."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def reverse(raw, orig):
    targets, edges = {}, defaultdict(dict)
    pairs = Counter()
    with score.FILE.open() as f:
        for r in csv.DictReader(f):
            d, t = r['encounter'], int(r['bin'])
            a, b = int(r['track_b']), int(r['track_a'])
            key = d, t, b
            pairs[d, t, min(a, b), max(a, b)] += 1
            y = float(r['da_next']) if r['da_next'] else None
            v = float(r['a_pace']), float(r['da_prev']), y
            assert targets.setdefault(key, v) == v and a not in edges[key]
            edges[key][a] = raw[d, t, a][:2]
            assert (a in orig.get(key, {})) == (y is not None)
            if y is not None:
                assert raw[key] == v and orig[key][a] == edges[key][a]
    print('unordered, survivors:count', sorted(Counter(pairs.values()).items()))
    assert {k for k in targets if targets[k][2] is not None} == targets.keys() & raw.keys()
    return targets, edges


def matrix(targets, edges, which):
    # Replace labels by indicators before calling design. No blank becomes a pace.
    cases = {}
    for k, (p, prev, nxt) in targets.items():
        if nxt is None and which == 'measured':
            continue
        event = nxt is None or (which != 'missing' and abs(nxt) >= .10)
        cases[k] = p, prev, int(event)
    return score.design(cases, edges, 0)


if __name__ == '__main__':
    raw, orig = score.load()
    targets, edges = reverse(raw, orig)
    print('date original intersection original_only recovered')
    for day in sorted({d for d, _, _ in raw}):
        old, new = [{k for k in table if k[0] == day} for table in (raw, targets)]
        print(day, len(old), len(old & new), len(old-new), len(new-old))
    for kind in ('break_or_missing', 'missing', 'measured'):
        print(kind)
        keys, x, y = matrix(targets, edges, kind)
        score.summary(keys, x, y)
    print('intersection with original neighbours')
    before, xb, yb = score.design({k: raw[k] for k in keys}, orig, 0)
    assert before == keys and np.array_equal(y, yb)
    print('changed cue', np.count_nonzero(x[:, -1] != xb[:, -1]))
    score.summary(before, xb, yb)
