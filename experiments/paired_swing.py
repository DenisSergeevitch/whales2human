"""Which of two nearby windows has the greater increase in B's swing?"""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from math import acos, cos, degrees, log, log1p, sin
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from scipy.io import loadmat

# Published day and Y-minus-X seconds in T-244.
PAIRS = [('14_119a', '14_119b', -1870.161), ('15_078a', '15_078c', -2466.838),
         ('15_090a', '15_090b', -1449.715), ('15_091a', '15_091b', -2000.202),
         ('16_133a', '16_133b', -109.238)]
STOP = {'119a': 33470, '119b': 31620, '078a': 35600, '090b': 32485}
TABLE = 'dswp-2014-2016-retagged-maor-2025.csv'


def checked(root, name):
    pins = {}
    for file in ('inputs.sha256', 'recipient-pace.sha256'):
        for line in Path(__file__).with_name(file).read_text().splitlines():
            if line.strip() and not line.startswith('#'):
                h, key = line.split()
                pins[key] = h
    file = root/Path(name).name
    if sha256(file.read_bytes()).hexdigest() != pins[name]:
        raise ValueError(f'Check version of {name}')
    return file


@dataclass(frozen=True)
class Mark:
    line: int
    start: float
    duration: float
    gaps: tuple
    role: str
    rec: str

    @property
    def end(self):
        return self.start+sum(self.gaps)


def markers(root):
    tags = defaultdict(list)
    with checked(root, 'S14/'+TABLE).open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            gaps = tuple(float(r[f'ICI{k}']) for k in range(1, min(int(r['nClicks']), 41)))
            if int(r['nClicks']) > 41:
                gaps = ()
            role = 'A' if (r['Focal'], r['Whale']) == ('1.0', '1') else (
                'B' if r['Focal'] == '0.0' and r['Whale'] not in ('1', '') else '?')
            tags[r['Tag'][2:]].append(Mark(i, float(r['TsTo']), float(r['Duration']),
                                          gaps, role, r['REC']))
    return tags


def same(x, y):
    return len(x.gaps) == len(y.gaps) >= 2 and all(
        abs(u-v) <= .002+1e-12 for u, v in zip(x.gaps, y.gaps))


def match(xs, ys, offset, day):
    all_pairs = [(x, y) for x in xs for y in ys if same(x, y)]
    lag = sorted(y.start-x.start for x, y in all_pairs)
    best = max(([s for s in lag if t <= s <= t+3] for t in lag), key=len)
    # Keep raw clock diagnostics separate from the valid acoustic pairs.
    valid = [(x, y) for x, y in all_pairs if min(x.gaps+y.gaps) > 0]
    links = [(x, y) for x, y in valid
             if max(abs(y.start-x.start-offset), abs(y.end-x.end-offset)) <= .5]
    degree = Counter(m for pair in links for m in pair)
    double = {m for x, y in valid if x.role == y.role == 'A' for m in (x, y)}
    out = []
    audit = Counter()
    for x, y in links:
        if max(degree[x], degree[y]) > 1:
            audit['ambiguous'] += 1
        elif {x.role, y.role} != {'A', 'B'}:
            audit['roles'] += 1
        elif x in double or y in double:
            audit['double'] += 1
        elif not all(any(m.role == 'A' for m in seq) for seq in [xs, ys]):
            audit['no wearer'] += 1
        else:
            out.append((x, y))
    print('clock', day, len(all_pairs), len(best), round(median(best), 6), len(links),
          dict(audit), len(out))
    return out


class Tag:
    def __init__(self, root, tag, marks):
        name = f'S06/sw{tag}prh10.mat'
        d = loadmat(checked(root, name), squeeze_me=True, variable_names=['p', 'pitch', 'head', 'fs'])
        assert d['fs'] == 10
        end = 10*(STOP.get(tag[3:], 100000)-30)
        self.x = np.column_stack([d[k] for k in ('p', 'pitch', 'head')])[:end]
        self.marks = marks
        self.starts = np.array([m.start for m in marks])
        self.ends = np.array([m.start+m.duration for m in marks])

    def window(self, t, recipient, control):
        if control and np.any((self.starts <= t) & (self.ends >= t-3)):
            return
        i = int(10*t)
        h = i+80*recipient
        if i < 160 or h >= len(self.x) or not np.isfinite(self.x[i-160:h+1]).all():
            return

        def angle(k):
            _, p, u = self.x[k-80]
            _, q, v = self.x[k]
            return degrees(acos(max(-1., min(1., sin(p)*sin(q)+cos(p)*cos(q)*cos(u-v)))))

        depth = float(self.x[i, 0])
        delta = depth-float(self.x[i-80, 0])
        direction = 1 if delta/8 > .3 else -1 if delta/8 < -.3 else 0
        return (depth, delta, direction, angle(i), angle(i-80), angle(h) if recipient else None)


def distance(u, v):
    if u[2] != v[2] or abs(u[0]-v[0]) > max(5, abs(u[0])/4):
        return np.inf
    return abs(log1p(u[3])-log1p(v[3])) + abs(u[1]-v[1])/5


def compare(x, y):
    return .5 if abs(x-y) <= 1e-8 else float(x > y)


def panel(tags, primary, mode):
    results = []
    for day, left, right, offset, matches in primary:
        for reverse in [False, True]:
            a, b = (right, left) if reverse else (left, right)
            pairs = [(y, x) if reverse else (x, y) for x, y in matches]
            directed = [(u, v) for u, v in pairs if u.role == 'A']
            audit = Counter()
            last = -np.inf
            occupied = []
            for u, v in sorted(directed, key=lambda group: group[1].end):
                diff = -offset if reverse else offset
                if mode == 'tight' and max(abs(v.end-u.end-diff), abs(v.start-u.start-diff)) > .1:
                    continue
                if mode == 'four' and len(u.gaps) < 3:
                    continue
                s, t = u.end, v.end+1
                A = tags[a].window(s, False, False)
                B = tags[b].window(t, True, False)
                if A is None or B is None:
                    audit['coverage'] += 1
                    continue
                if t-last < 8:
                    audit['overlap'] += 1
                    continue
                last = t
                options = []
                for lag in range(-60, 61):
                    if abs(lag) < 10 or (mode == 'near' and abs(lag) > 30) or (
                            mode == 'past' and lag > 0):
                        continue
                    C = tags[a].window(s+lag, False, True)
                    D = tags[b].window(t+lag, True, True)
                    if C is None or D is None:
                        continue
                    d = distance(B, D)+(0 if mode == 'one' else distance(A, C))
                    if np.isfinite(d):
                        options.append((d, abs(lag), lag, D))
                if not options:
                    audit['no match'] += 1
                    continue
                score, _, lag, D = min(options)
                clash = abs(lag) <= 16 or any(abs(z-w) <= 16 for z in [t, t+lag] for w in occupied)
                if mode == 'disjoint' and clash:
                    continue
                repeat = any(abs(t+lag-w) < 1e-8 for w in occupied[1::2])
                occupied.extend([t, t+lag])
                audit['retained'] += 1
                rec = [m for m in tags[b].marks if m.rec == v.rec]
                inside = min(m.start for m in rec) <= t+lag <= max(m.start+m.duration for m in rec)
                before = compare(B[3]-B[4], D[3]-D[4])
                raw = compare(B[5], D[5])
                win = compare(B[5]-B[3], D[5]-D[3])
                if mode == 'both':
                    print('case', a, b, u.line, v.line, round(t, 6), lag, round(score, 6),
                          *np.round([B[4], B[3], B[5], D[4], D[3], D[5]], 6),
                          int(inside), int(clash), int(repeat), before, raw, win)
                results.append((day, int(reverse), win, before, raw))
            if mode == 'both':
                print('filter', a, b, len(directed), dict(audit))
    return results


def summarize(label, rows):
    if not rows:
        print('empty', label)
        return
    by_date = defaultdict(list)
    for date, _, w, before, raw in rows:
        by_date[date].append([w, before, raw])
    means = np.array([np.mean(block, axis=0) for block in by_date.values()])
    p, before, raw = means.mean(0)
    loss = -p*log(2/3)-(1-p)*log(1/3)
    centered = means[:, 0]-.5
    null = [np.dot(signs, centered) for signs in product([-1, 1], repeat=len(means))]
    tail = sum(x >= sum(centered)-1e-10 for x in null)/len(null)
    print('result', label, len(rows), len(means), sum(r[2] for r in rows),
          *np.round([p, before, raw, loss, log(2)-loss, tail], 7))


def run(root, later):
    calls = markers(root)
    series, tags = [], {}
    for i, (x, y, d) in enumerate(PAIRS):
        if i == 3 and not later:
            continue
        a, b = x[3:], y[3:]
        found = match(calls[a], calls[b], d, a[:3])
        if i == 4:
            assert not found
            continue
        for tag in [x, y]:
            tags[tag[3:]] = Tag(root, tag, calls[tag[3:]])
        series.append((a[:3], a, b, d, found))
    for mode in ('both', 'one', 'past', 'tight', 'four', 'near', 'disjoint'):
        cases = panel(tags, series, mode)
        early = [c for c in cases if c[0] != '091']
        summarize(mode+'-early', early)
        if later:
            summarize(mode+'-later', [c for c in cases if c[0] == '091'])
        if mode == 'both':
            for date, *_ in series:
                summarize(date, [c for c in cases if c[0] == date])
                if date != '091':
                    summarize('omit-'+date, [c for c in early if c[0] != date])
            for side in [0, 1]:
                summarize('side-'+str(side), [c for c in cases if c[1] == side])


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--later' in sys.argv)
