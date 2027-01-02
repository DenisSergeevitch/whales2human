"""Count maximum disjoint clean starts independently for each clip."""
import csv
from collections import defaultdict
from pathlib import Path
import sys


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def disjoint(indices):
    next_start = count = 0
    for start in sorted(indices):
        if start >= next_start:
            count += 1
            next_start = start + 6
    return count


parent = Path(__file__).resolve().parents[1] / 'weaker-arrivals'
pairs = {r['id']: r for r in read(parent/'held-results.csv')}
methods = ('base', 'recent', 'level')
clips = defaultdict(dict)
for r in read(Path(sys.argv[1])):
    key = r['pair'], r['side']
    start = int(r['start'])
    flags = tuple(int(r[m]) for m in methods)
    assert start >= 0 and start not in clips[key] and set(flags) <= {0, 1}
    clips[key][start] = flags
assert len(pairs) == 6 and set(clips) == {(p, s) for p in pairs for s in 'AB'}
assert sum(map(len, clips.values())) == 749
held = read(parent/'held.csv')
for p in pairs:
    members = [r for r in held if r['pair'] == p]
    for s, member in zip('AB', members, strict=True):
        assert len(clips[p, s]) == int(member['histories'])
        assert max(clips[p, s]) + 6 <= int(member['marks'])
minima = {}
print('pair site base_A B min recent_A B min level_A B min')
for p, pub in pairs.items():
    sides = [clips[p, s] for s in 'AB']
    assert sum(map(len, sides)) == int(pub['histories'])
    base = int(pub['clean'])
    expected = [base]
    flags = [v for clip in sides for v in clip.values()]
    for k, method in enumerate(('recent_past', 'loud_past'), 1):
        restored = sum(v[k] and not v[0] for v in flags)
        spoiled = sum(v[0] and not v[k] for v in flags)
        assert restored == int(pub[method+'_restored'])
        assert spoiled == int(pub[method+'_spoiled'])
        expected.append(base + restored - spoiled)
    cells = []
    for k, n in enumerate(expected):
        clean = [[i for i, flags in clip.items() if flags[k]] for clip in sides]
        assert sum(map(len, clean)) == n
        a, b = map(disjoint, clean)
        cells.extend([a, b, min(a, b)])
    print(p, pub['site'], *cells)
    minima[p] = cells[2::3]

print('omit n method mean_min both_positive recent_wins ties losses')
for omit in ['none'] + sorted({r['site'] for r in pairs.values()}):
    sample = [v for p, v in minima.items() if pairs[p]['site'] != omit]
    for k, name in enumerate(methods):
        v = [x[k] for x in sample]
        diff = [x[1]-x[k] for x in sample]
        counts = ('-', '-', '-') if k == 1 else (
            sum(x > 0 for x in diff), diff.count(0), sum(x < 0 for x in diff))
        print(omit, len(v), name, f'{sum(v)/len(v):.3f}', sum(x > 0 for x in v), *counts)
