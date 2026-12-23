"""Independent check of the fixed receiver sensitivity using #453's checker."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import turn_path_check as c

TAGS = ['sw'+t for t in '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()]
PAIRS = [('sw119a', 'sw119b', -1870161), ('sw078a', 'sw078c', -2466838),
         ('sw090a', 'sw090b', -1449715), ('sw091a', 'sw091b', -2000202)]
STOP = dict(c.STOP, sw119b=31620, sw090b=32485)
OLD = ['e14e086c68de120e3a395eed462867d5f4fa2ae2048d4032874e90b74eb543d6',
       '16f59aa230b968834b2efa9b4aa9d1841d78f6ede9515c011f9e1b09144f2e77']


def spaced(m, tag):
    return (sum(v.t == m.t for v in tag) == 1 and
            not any(v.who == '0.0' and m.t-4 <= v.t < m.t for v in tag))


def links(file, tags):
    with file.open(encoding='utf-8-sig', newline='') as f:
        whale = {i: row['Whale'] for i, row in enumerate(csv.DictReader(f), 2)}

    def role(m):
        if m.who == '1.0' and whale[m.line] == '1':
            return 'A'
        if m.who == '0.0' and whale[m.line] not in ('', '1'):
            return 'B'

    scored, total = [], 0
    for left, right, ms in PAIRS:
        # Build an undirected graph before looking at caller/recipient direction.
        neighbors, disputed = defaultdict(set), set()
        for x, y in product(tags[left], tags[right]):
            if len(x.gaps) < 2 or len(y.gaps) != len(x.gaps) or min(x.gaps+y.gaps) <= 0:
                continue
            if max(abs(a-b) for a, b in zip(x.gaps, y.gaps)) > D('.002'):
                continue
            if role(x) == role(y) == 'A':
                disputed.update([x, y])
            error = (y.t-x.t)-D(ms)/1000
            if abs(error) <= D('.5') and abs(error+sum(y.gaps)-sum(x.gaps)) <= D('.5'):
                neighbors[x].add(y)
                neighbors[y].add(x)
        linked = []
        for a, vs in neighbors.items():
            if len(vs) != 1 or role(a) != 'A':
                continue
            b, = vs
            if len(neighbors[b]) == 1 and role(b) == 'B' and not ({a, b} & disputed):
                linked.append((a, b))
        keep = [(a, b) for a, b in linked if spaced(b, tags[b.tag])]
        print(left, right, 'linked', len(linked), 'left A, right A', *(sum(a.tag == t for a, b in keep) for t in (left, right)))
        total += len(linked)
        scored.extend(keep)
    print("Unique links, before and after spacing", total, len(scored))
    assert total == 158 and len(scored) == 101
    return scored


def compute(root):
    file = root/'S19A/retag.csv'
    days = c.annotations(file)
    tags = defaultdict(list)
    for day in days.values():
        for m in day:
            tags[m.tag].append(m)
    paired = links(file, tags)
    b_ids = {b.line for a, b in paired}
    needed = {m for pair in paired for m in pair}
    counts, results, old = Counter(), [], [[], []]
    for h, name in map(str.split, c.PINS.read_text().splitlines()):
        tag = 'sw'+name[5:9]
        if tag not in TAGS and not any(m.tag == tag for m in needed):
            continue
        path = root/'S06'/name
        c.verify(path, h)
        keys = ['p', 'head', 'pitch', 'roll']
        mat = loadmat(path, variable_names=keys+['fs'], squeeze_me=True)
        assert mat['fs'] == 10
        x = np.column_stack([mat[k] for k in keys])
        if tag in STOP:
            x = x[:10*(STOP[tag]-30)]
        reversed_frame = x * [1, 1, -1, 1]
        starts = [sorted(z.t for z in tags[tag] if z.who == w) for w in ('0.0', '1.0')]
        for m in tags[tag]:
            k = int(m.t*10)
            if m in needed:
                for u in (k-60, k, k+60):
                    if any(c.forecast(v, starts, u) is None for v in (x, reversed_frame)):
                        raise ValueError(('Missing matched history', m.line, u))
                counts['covered'] += 1
            if tag not in TAGS or m.who != '0.0' or not spaced(m, tags[tag]):
                continue
            if not m.gaps or min(m.gaps) <= 0 or c.duplicate(m, tags[tag]):
                continue
            match = c.duplicate(m, days[tag[:5]])
            if m.line in b_ids:
                assert match
            label = 'original' if not match else 'paired' if m.line in b_ids else 'other'
            counts[label] += 1
            values = []
            for sign in range(2):
                data = x if not sign else reversed_frame
                pair = [c.forecast(data, starts, u) for u in (k, k-60)]
                if None in pair:
                    break
                measurements = np.stack([p[1] for p in pair])
                if label == 'original':
                    text = [m.line, tag, k, pair[0][0], pair[1][0], *(f'{v:.6f}' for v in measurements.ravel())]
                    old[sign].append((m.line, '\t'.join(map(str, text))+'\n'))
                prior = [c.measures(c.posture(data[u-20:u+1:5, 1:])[None])[0, 0] for u in (k, k-60)]
                values.append(np.column_stack([measurements[:, 0, :], prior]))
            if len(values) == 2:
                results.append((m.line, tag, label, np.stack(values)))
    print('counts before #453 coverage', dict(counts))
    assert len(b_ids) == len(paired) == 101 and counts['covered'] == 202
    for lines, ref in zip(old, OLD):
        result = sha256(''.join(s for _, s in sorted(lines)).encode()).hexdigest()
        print('original table', len(lines), result)
        if result != ref:
            raise ValueError("Check the original table and six-place rounding")
    return sorted(results)


def report(rows):
    print("tag original paired other")
    for t in TAGS:
        print(t, *(sum(tag == t and label == typ for _, tag, label, _ in rows)
                   for typ in ('original', 'paired', 'other')))
    for panel in ('original', 'paired', 'other'):
        tags = [t for t in TAGS if any(tag == t and label == 'original' for _, tag, label, _ in rows)]
        include = ('original', 'paired', 'other')
        subset = [r for r in rows if include.index(r[2]) <= include.index(panel)]
        print('through', panel, len(subset), 'decisions')
        assert len(tags) >= 6 and len(subset) >= 100
        if {r[1] for r in subset} != set(tags):
            raise ValueError('Changed date support')
        for sign in range(2):
            print('pitch', 1-2*sign, 'gain, earlier, difference, persistence gain, prior loss, median loss')
            dates = []
            for t in tags:
                obs, base, prev = np.moveaxis(np.stack([v[sign] for _, tag, _, v in subset if tag == t]), 2, 0)
                def loss(q):
                    return ((np.log1p(obs)-np.log1p(q))**2).mean(axis=0)
                g, e = loss(base)-loss(.9*base)
                stats = [g, e, g-e, (loss(prev)-loss(.9*prev))[0], loss(prev)[0], loss(base)[0]]
                dates.append(stats)
                print(t, len(obs), *(f'{v:+.9f}' for v in stats))
            dates = np.array(dates)
            earlier = np.array([t in TAGS[:7] for t in tags])
            for name, part in [('all', dates), ('development', dates[earlier]), ('later', dates[~earlier])]:
                print(name, *(f'{v:+.9f}' for v in part.mean(0)))
            contrast = dates[:, 2]
            t = sum(np.sum(contrast*s) >= contrast.sum()-1e-12 for s in product([-1, 1], repeat=len(tags)))
            leave = (dates.sum(0)-dates)/(len(tags)-1)
            passed = (leave[:, [0, 2]] > 0).all() and t <= .05*2**len(tags)
            print('tail', t, '/', 2**len(tags), 'worst omissions',
                  *(f'{tags[leave[:, j].argmin()]} {leave[:, j].min():+.9f}' for j in [0, 2]),
                  'gates', passed)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--cases', type=Path)
    args = p.parse_args()
    records = compute(args.root)
    if args.cases:
        with args.cases.open('w', newline='') as f:
            for line, tag, label, v in records:
                print(line, tag, label, *(f'{a:.6f}' for a in v[:, :, :2].ravel()), sep='\t', file=f)
    report(records)
