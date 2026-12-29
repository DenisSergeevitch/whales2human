"""Independent forward reconstruction. Compare to run.py stdout, then bound all weights."""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median, mean

source, report = map(Path, sys.argv[1:])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
masks = Path(__file__).parents[1] / 'behaviour-labels' / 'deployments.csv'
bounds = {r[0][-4:]: (float(r[1]), float(r[2])) for r in
          list(csv.reader(masks.read_text().splitlines()))[1:]}
bounds['091a'] = (0, 6431)
panels = ['106a', '114b', '119a', '061b', '078a', '085a', '090a 091a',
          '097a 100b', '103a', '115b', '133a 134a']
group = {tag: i for i, tags in enumerate(panels) for tag in tags.split()}
train = set('106a 114b 119a 061b 078a 085a 090a'.split())
rows, events, by_tag = {}, defaultdict(list), defaultdict(list)
for n, r in enumerate(csv.reader(source.read_text().splitlines()), 1):
    tag = r[0][-4:]
    if tag not in group:
        continue
    role = int(r[65])
    assert (r[4], role == 1) in [('1.0', True), ('0.0', False)]
    scene = tag, r[14], r[64]
    gaps = []
    for field in r[16:16+min(int(r[15])-1, 40)]:
        if not field or float(field) <= 0:
            break
        gaps.append(float(field))
    times = [round(float(r[1])+math.fsum(gaps[:k]), 10) for k in range(len(gaps)+1)]
    rows[n] = scene, role, times, gaps
    for i, stamp in enumerate(times):
        events[scene].append((stamp, n, i))
        by_tag[tag].append((stamp, n))
for seq in by_tag.values():
    seq.sort()


def estimate(n, index):
    scene, role, t, g = rows[n]
    candidates, history = [], []
    for m, (s, r, u, h) in rows.items():
        if (role == 1) != (r == 1) or len(h) <= index:
            continue
        lo, hi = bounds[s[0]]
        if u[0] < lo or u[index]+.55 > hi:
            continue
        if s == scene and r == role and t[0]-60 <= u[0] and u[index+1] < t[0]:
            history.append((u[0], -m, h[index]))
        if s[0] in train and group[s[0]] != group[scene[0]]:
            d = sum((math.log(h[k])-math.log(g[k]))**2 for k in range(index))
            candidates.append((round(d, 12), m, h[index]))
    if index:
        candidates = sorted(candidates)[:21]
    guess = median(x[2] for x in candidates)
    if history:
        guess = mean([guess, median(x[2] for x in sorted(history)[-3:])])
    return guess


def good(n, r):
    scene, _, t, g = rows[n]
    seq = by_tag[scene[0]]
    for i, v in enumerate(t):
        if v > r:
            break
        if i and g[i-1] < .015:
            return False
        first = bisect_left(seq, (v-.002-1e-10, 0))
        end = bisect_right(seq, (min(r, v+.002+1e-10), math.inf))
        if any(m != n for _, m in seq[first:end]):
            return False
    return True


# Start from each actual A interval and locate the B gap containing its return.
found = {}
for (tag, rec, bout), ev in events.items():
    for x, a, i in ev:
        _, role, u, _ = rows[a]
        if role == 1 or i not in (2, 3, 4):
            continue
        for L, b, j in ev:
            _, who, t, g = rows[b]
            if who != 1 or j not in (1, 2, 3) or j+1 >= len(t):
                continue
            R = t[j+1]
            if not u[i-1] < L < x < R:
                continue
            if any(m != b and (v == R or u[i-1] < v <= L or
                               (v == u[i-1] and m != a)) for v, m, _ in ev):
                continue
            low, high = bounds[tag]
            if min(t[0], u[0]) < low or R+.55 > high or not good(b, R) or not good(a, R):
                continue
            due = u[i-1]+estimate(a, i-1)
            if L < due < x:
                key = (tag, b, j+2, a, i+1, len(u) > i+1)
                assert key not in found
                found[key] = None
                if len(g) > j+1 and g[j+1] <= .55:
                    found[key] = (1000*(x-due), 1000*(g[j+1]-estimate(b, j+1)),
                                  1000*(g[j-1]-estimate(b, j-1)))

expected = {}
for line in report.read_text().splitlines():
    p = line.split()
    if p[0] == 'sample':
        break
    if p[0] in ('case', 'unscored'):
        key = (p[1], *map(int, p[2:6]), p[6] == 'True')
        expected[key] = None if p[0] == 'unscored' else tuple(map(float, p[8:11]))
assert expected.keys() == found.keys(), expected.keys() ^ found.keys()
groups = defaultdict(lambda: defaultdict(list))
for key, result in found.items():
    if result is None:
        assert expected[key] is None
        continue
    assert max(abs(x-y) for x, y in zip(expected[key], result)) < .00001, key
    groups[group[key[0]]][key[1]].append(result)
print('issues, scores, groups', len(found), sum(v is not None for v in found.values()), len(groups))


def gains(w, side):
    return [mean(mean(abs(v[side])-abs(v[side]-w*v[0]) for v in cases)
                 for cases in block.values()) for block in groups.values()]


print('forward, reflected', mean(gains(.5, 1)), mean(gains(.5, 2)))
# Any single deletion bounds the maximin from above. Forward savings are
# concave, so it suffices to check 0, 1 and every observed positive kink.
knots = {0, 1} | {r/x for x, r, _ in filter(None, found.values()) if 0 < r < x}
curves = [gains(w, 1) for w in knots]
print('upper bound', min(max((sum(g)-g[i])/(len(g)-1) for g in curves)
                         for i in range(len(groups))))
# After scoring, check whether omitting 106a alone binds the advantage.
# Both flanks' kinks suffice for this single difference of two linear splines.
knots.update(p/x for x, _, p in filter(None, found.values()) if 0 < p < x)
print('best advantage without 106a', max(
    (mean(f-b for k, f, b in zip(groups, gains(w, 1), gains(w, 2)) if k != 0), w)
    for w in knots))
