"""Conflicting requirements on a timing-only classifier with bounded mark error."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching


HASH = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


class Train(NamedTuple):
    line: int
    date: str
    times: tuple
    labels: tuple


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Use S19A as linked in SOURCES.md')
    groups = defaultdict(list)
    with path.open(newline='', encoding='utf-8') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            text = row['Date'].replace('מרץ', '03').replace('מאי', '05')
            day = datetime.strptime(text, '%d-%m-%Y').date().isoformat()
            groups[day].append((i, row))
    for day, rows in sorted(groups.items()):
        tag = min(r['Tag'] for i,r in rows)
        flow = Counter()
        for i, r in rows:
            labels = r['guy_coda_type'], r['decision_tree_coda_type']
            g = [round(float(r[f'ICI{k}'] or 0)*10**7) for k in range(1,5)]
            if r['Tag'] != tag:
                flow['other tag'] += 1
            elif int(r['nClicks']) != 5:
                flow['other count'] += 1
            elif min(g) <= 0 or not all(labels):
                flow['incomplete'] += 1
            else:
                flow['eligible'] += 1
                yield Train(i, day, tuple(accumulate(g, initial=0)), labels)
        print('date', day, tag, len(rows), dict(flow))


def overlaps(x, y, scale):
    # A free shift can put all paired differences within 2e of zero
    # exactly when their range is at most 4e. Integer comparisons.
    a, b = x.times, y.times
    if scale == 'fixed':
        # Interior movement in original ticks with endpoints fixed.
        d = max(abs(i*b[-1]-j*a[-1]) for i,j in zip(a,b))
        return 4*d, 10000*(a[-1]+b[-1])
    if scale:
        d = [1000*(i*b[-1]-j*a[-1]) for i,j in zip(a,b)]
        return max(d)-min(d), a[-1]*b[-1]
    d = [i-j for i,j in zip(a,b)]
    return max(d)-min(d), 10000


def certificate(edges, left, right):
    ai = {v.line:i for i,v in enumerate(left)}
    bi = {v.line:i for i,v in enumerate(right)}
    adj = defaultdict(set)
    for i,j in edges:
        if i in ai and j in bi:
            adj[ai[i]].add(bi[j])
    pairs = [(i,j) for i in sorted(adj) for j in sorted(adj[i])]
    if not pairs:
        return 0, [], [], []
    a,b = zip(*pairs)
    graph = csr_matrix(([1]*len(a), (a,b)), shape=(len(left),len(right)))
    match = maximum_bipartite_matching(graph, perm_type='column').tolist()
    inv = {j:i for i,j in enumerate(match) if j >= 0}
    taken = [(left[i].line, right[j].line) for i,j in enumerate(match) if j >= 0]
    # Start at unmatched left vertices. Follow unmatched edges to the
    # right and matching edges back. Unvisited left plus visited right cover.
    L = {i for i,j in enumerate(match) if j < 0}
    R = set()
    queue = list(L)
    while queue:
        i = queue.pop()
        for j in adj[i]-R:
            R.add(j)
            if inv[j] not in L:
                L.add(inv[j])
                queue.append(inv[j])
    ca = [x.line for i,x in enumerate(left) if i not in L]
    cb = [right[j].line for j in sorted(R)]
    assert len(taken) == len(inv) == len(ca)+len(cb)
    assert all(i not in L or j in R for i,j in pairs)
    return len(pairs), taken, ca, cb


def main(path, details):
    rows = list(read(path))
    a = [v for v in rows if v.date <= '2015-03-31']
    b = [v for v in rows if v.date > '2015-03-31']
    dates = sorted({v.date for v in rows})
    print('early, later, dates', len(a), len(b), len(dates))
    for scale in (False, True, 'fixed'):
        near = 0
        closest = {}
        graphs = {(k,e):[] for k in range(2) for e in (0,1,5)}
        for x in a:
            for y in b:
                num, den = overlaps(x,y,scale)
                near += num <= 20*den
                for k in range(2):
                    if x.labels[k] == y.labels[k]:
                        continue
                    if k not in closest or num*closest[k][1] < den*closest[k][0]:
                        closest[k] = (num, den, x.line, y.line, x.labels[k], y.labels[k])
                if num <= 20*den:
                    for (k,e), edges in graphs.items():
                        if num <= 4*e*den and x.labels[k] != y.labels[k]:
                            edges.append((x.line,y.line))
        print('near at 5 ms all labels', scale, near)
        for key, (num,den,*info) in closest.items():
            print('closest', scale, 'GD'[key], *info, 'threshold', f'{num/(4*den):.9f}')
        for (k,e), edges in graphs.items():
            print('scale, label, ms', scale, 'GD'[k], e)
            for date in [None]+(dates if e == 5 else []):
                left = [x for x in a if x.date != date]
                right = [y for y in b if y.date != date]
                n, taken, ca, cb = certificate(edges,left,right)
                print('omit', date, 'edges, pairs, early, later, rate', n, len(taken),
                      len(left), len(right), f'{len(taken)/len(right):.6f}')
                if date is None and details:
                    print('matching', taken)
                    print('cover', ca, cb)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv', type=Path)
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    main(args.csv, args.details)
