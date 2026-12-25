"""Locate a marked return from two separate tag histories."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import isfinite
from pathlib import Path
from statistics import mean
import csv
import sys

from scipy.io import loadmat

S = 10**9
PAIRS = [('14_119a', '14_119b', -1870161), ('15_078a', '15_078c', -2466838),
         ('15_090a', '15_090b', -1449715), ('15_091a', '15_091b', -2000202)]
RUNS = {'main': (0, 0), 'clean': (0, 0), 'low': (-100, 0), 'high': (100, 0),
        **{str(k): (0, k) for k in (-7, -5, -3, 3, 5, 7)}}


def source(root, name):
    path = root/name
    digest = sha256(path.read_bytes()).hexdigest()
    pin = Path(__file__).with_name('inputs.sha256')
    assert any(line.startswith(digest+' ') and line.endswith('/'+name)
               for line in pin.read_text().splitlines())
    return path


@dataclass
class Call:
    line: int
    rec: str
    time: int
    gaps: tuple
    valid: bool

    def clicks(self):
        return list(accumulate(self.gaps, initial=self.time))


def annotations(root):
    tags = defaultdict(list)
    with source(root, 'dswp-2014-2016-retagged-maor-2025.csv').open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            key = r['Tag'][2:]
            if key[:3] not in ('119', '078', '090', '091') or r['Focal'] != '1.0':
                continue
            assert r['Whale'] == '1'
            n = int(r['nClicks'])
            g = tuple(round(S*Decimal(r[f'ICI{j}'])) for j in range(1, min(n, 41)))
            ok = 3 <= n <= 41 and min(g) > 0 and abs(sum(g)-round(S*Decimal(r['Duration']))) <= 100
            tags[key].append(Call(i, r['REC'], round(S*Decimal(r['TsTo'])), g, ok))
    for group in tags.values():
        group.sort(key=lambda c: c.time)
        for a, b in zip(group, group[1:]):
            if a.time == b.time:
                a.valid = b.valid = False
    for a, b in combinations(tags, 2):
        if a[:3] == b[:3]:
            for x, y in product(tags[a], tags[b]):
                if len(x.gaps) == len(y.gaps) and all(
                        abs(p-q) <= S//500 for p, q in zip(x.gaps, y.gaps)):
                    x.valid = y.valid = False
    return tags


def depth(root, code):
    data = loadmat(source(root, 'sw'+code+'prh10.mat'), variable_names=['p', 'fs'], squeeze_me=True)
    assert data['fs'] == 10
    return data['p']


@dataclass
class Trial:
    b: Call
    a: Call
    age: int
    features: tuple
    target: Call
    hit: int


def trials(b, a, bp, ap, elapsed, offset, shift, clean, stats):
    # Offset maps B time onto A. A time shifts move marks only.
    starts = [c.time+shift for c in a]
    for j, anchor in enumerate(b):
        now = anchor.time+elapsed
        nxt = b[j+1] if j+1 < len(b) else None
        if not anchor.valid or sum(anchor.gaps) > elapsed:
            stats['invalid_or_ongoing'] += 1
            continue
        if nxt and nxt.time <= now:
            stats['already'] += 1
            continue
        k = bisect_right(starts, now+offset)-1
        if k < 0 or not a[k].valid or not S//4 <= now+offset-starts[k] <= 9*S//4:
            stats['no_cue'] += 1
            continue
        age = now+offset-starts[k]
        prior = b[j-1] if j else None
        gap = 5*S
        if prior and prior.valid and prior.rec == anchor.rec:
            gap = min(gap, anchor.time-prior.time)
        features = [gap/S, sum(anchor.gaps)/S, anchor.time/(60*S)]
        for t, p in ((now, bp), (now+offset, ap)):
            u = t//(S//10)
            if 40 <= u < len(p):
                features.extend([p[u]/10, (p[u]-p[u-40])/2])
        if len(features) != 7 or not all(map(isfinite, features)):
            stats['missing_depth'] += 1
            continue
        stats['issued'] += 1
        if not nxt or nxt.rec != anchor.rec or nxt.time-anchor.time > 19*S//4:
            stats['unknown'] += 1
        elif not nxt.valid:
            stats['disputed'] += 1
        elif clean and any(abs(x+offset-y) <= S//500
                           for x, y in product(nxt.clicks(), a[k].clicks())):
            stats['shared'] += 1
        else:
            stats['recent' if age < S else 'older'] += 1
            yield Trial(anchor, a[k], age, features, nxt, int(nxt.time <= now+S//2))


def match(rows):
    edges = []
    for r, o in product(rows, rows):
        if r.age < S <= o.age and abs(r.b.time-o.b.time) <= 120*S:
            d = sum(abs(x-y) for x, y in zip(r.features, o.features))
            edges.append((d, r.b.line, o.b.line, r, o))
    used = set()
    for d, i, j, r, o in sorted(edges):
        if i not in used and j not in used:
            used.update([i, j])
            yield r, o, d


def main(root, pairs):
    tags = annotations(root)
    scores = defaultdict(list)
    for x, y, dt in pairs:
        print('wearers', x, y, *(f'{len(tags[z[3:]])}/{sum(c.valid for c in tags[z[3:]])}'
                                  for z in (x, y)))
        xp, yp = depth(root, x), depth(root, y)
        for label, (jitter, shift) in RUNS.items():
            stats, diffs = Counter(), []
            for b, a, bp, ap, sign in ((x, y, xp, yp, 1), (y, x, yp, xp, -1)):
                for tick in range(5, 18, 2):
                    rows = list(trials(tags[b[3:]], tags[a[3:]], bp, ap, tick*S//4,
                                       sign*(dt+jitter)*10**6, shift*S, label == 'clean', stats))
                    for r, o, d in match(rows):
                        def details(c):
                            return c.b.line, c.a.line, c.target.line, c.age, c.hit
                        print('pair', label, b, tick, *details(r), *details(o), f'{d:.8f}')
                        diffs.append(r.hit-o.hit)
            print('date', label, x, len(diffs), *(diffs.count(k) for k in (1, 0, -1)),
                  f'{mean(diffs):.6f}' if diffs else 'NA', dict(stats))
            if diffs:
                scores[label].append(mean(diffs))
    for label, values in scores.items():
        tail = sum(sum(a*b for a, b in zip(signs, values)) >= sum(values)
                   for signs in product([-1, 1], repeat=len(values)))
        print('summary', label, len(values), f'{mean(values):.6f}', f'{tail}/{2**len(values)}',
              *(f'{mean(values[:i]+values[i+1:]):.6f}' for i in range(len(values)) if len(values)>1))


if __name__ == '__main__':
    main(Path(sys.argv[1]), PAIRS if '--all' in sys.argv else PAIRS[:3])
