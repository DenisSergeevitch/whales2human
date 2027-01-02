"""Count timing support for the published links under shared-mark allocations."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, product
from math import prod
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
DIGEST = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'tools/coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'tools/shared-clicks.csv': '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'
}


def read(key):
    p = Path(sys.argv[1]) if key == 'S19A' else ROOT / key
    assert sha256(p.read_bytes()).hexdigest() == DIGEST[key]
    with p.open(encoding='utf-8-sig', newline='') as f:
        return [r for r in csv.DictReader(f) if r.get('table', 'S19A') == 'S19A']


def components(groups):
    adj = defaultdict(set)
    for g in groups:
        for v in g:
            adj[v].update(g)
    while adj:
        stack = [next(iter(adj))]
        seen = set()
        while stack:
            x = stack.pop()
            if x not in seen:
                seen.add(x)
                stack.extend(adj.pop(x))
        yield tuple(sorted(seen))


def clocks(row):
    n = int(D(row['nClicks']))
    gaps = [D(row['ICI'+str(i)] or 0) for i in range(1, 41)]
    if (not 2 <= n <= 41 or any(x <= 0 for x in gaps[:n-1])
            or any(x > 0 for x in gaps[n-1:])):
        return 'fields'
    if min(gaps[:n-1]) < D('.015'):
        return 'short'
    return tuple(accumulate(gaps[:n-1], initial=D(row['TsTo'])))


class Link(NamedTuple):
    lines: tuple
    left: tuple
    right: tuple
    shift: D

    def matches(self, banned=frozenset()):
        a, b = self.lines
        return sorted((y-x, (a, i), (b, j))
                      for i, x in enumerate(self.left, 1) if (a, i) not in banned
                      for j, y in enumerate(self.right, 1) if (b, j) not in banned
                      if abs(y - x - self.shift) <= D('.0055'))


def required(a, b):
    return max(3, (3*min(a, b) + 4)//5)


def windows(q):
    pairs = q.matches()
    blocks = []
    for k, (d, _, _) in enumerate(pairs):
        marks = frozenset(m[1:] for m in pairs[k:] if m[0]-d <= D('.005'))
        assert all(len({p[i] for p in marks}) == len(marks) for i in (0, 1))
        blocks.append(marks)
    return blocks


def support(q, blocks, banned):
    lengths = [len(times) - sum(r == row for r, _ in banned)
               for row, times in zip(q.lines, q[1:3])]
    found = max((sum(a not in banned and b not in banned for a, b in block)
                 for block in blocks), default=0)
    return found, required(len(q.left), len(q.right)), required(*lengths)


def check(q, banned):
    # Rebuild times and check spans of k consecutive sorted surviving differences.
    xs, ys = ([t for i, t in enumerate(times, 1) if (line, i) not in banned]
              for line, times in zip(q.lines, q[1:3]))
    lag = sorted(1000*(y-x-q.shift) for x in xs for y in ys)
    lag = [d for d in lag if abs(d) <= D('5.5')]
    k = 0
    while any(b-a <= 5 for a, b in zip(lag, lag[k:])):
        k += 1
    fixed, moved = (max(3, -(-min(len(a), len(b))*6//10))
                    for a, b in ((q.left, q.right), (xs, ys)))
    return k, fixed, moved


def links():
    raw = {line: r for line, r in enumerate(read('S19A'), 2)}
    faulty = {int(r['line']) for r in read('experiments/s19a-rows/rows.csv')}
    shared = read('tools/shared-clicks.csv')
    groups = list(components([((int(r['line']), int(r['click'])),
                               (int(r['other_line']), int(r['other_click']))) for r in shared]))
    print('shared entries, components, distinct rows', len(shared), len(groups),
          len({a for g in groups for a, i in g}))
    loss = Counter()
    keep = defaultdict(list)
    source = read('tools/coda-pairs.csv')
    assert len(source) == 461
    for r in source:
        a, b = int(r['line']), int(r['other_line'])
        assert (raw[a]['Tag'], raw[b]['Tag']) == (r['tag'], r['other_tag'])
        assert r['tag'][:5] == r['other_tag'][:5]
        if int(r['part']):
            loss['part'] += 1
            continue
        if {a, b} & faulty:
            loss['flag'] += 1
            continue
        u, v = clocks(raw[a]), clocks(raw[b])
        if any(x in (u, v) for x in ('fields', 'short')):
            loss['fields' if 'fields' in (u, v) else 'short'] += 1
            continue
        q = Link((a, b), u, v, D(r['other_tag_later_s']))
        result = support(q, windows(q), set())
        assert check(q, set()) == result
        if result[0] < result[1]:
            print('unsupported before assignment', q.lines, result)
            loss['unsupported'] += 1
            continue
        keep[r['tag'][2:5]].append(q)
    print('source', len(source), 'removed', sorted(loss.items()))
    return keep, groups


def bounds(links, groups, verbose=True):
    byrow = defaultdict(set)
    for g in groups:
        for row, _ in g:
            byrow[row].add(g)
    touch = [byrow[a] | byrow[b] for a, b in (q.lines for q in links)]
    untouched = touch.count(set())
    out = Counter(n=len(links), untouched=untouched, low=untouched, high=untouched,
                  moving_low=untouched, moving_high=untouched, guaranteed=untouched,
                  none_shared=untouched, possible=untouched)
    for component in components(touch):
        active = [q for q, g in zip(links, touch) if g.intersection(component)]
        banned = set().union(*component)
        blocks = [windows(q) for q in active]
        size = prod(map(len, component))
        out['largest'] = max(out['largest'], size)
        out['groups'] += len(component)
        out['blocks'] += 1
        out['multi_link_blocks'] += int(len(active) > 1)
        for q, w in zip(active, blocks):
            n, k, _ = support(q, w, banned)
            out['none_shared'] += n >= k
        fixed, moving = [], []
        seen = set()
        for owners in product(*component):
            suppressed = banned.difference(owners)
            res = [support(q, w, suppressed) for q, w in zip(active, blocks)]
            assert res == [check(q, suppressed) for q in active]
            fixed.append([n >= k for n, k, _ in res])
            moving.append(sum(n >= k for n, _, k in res))
            if verbose:
                for q, (n, k, alt) in zip(active, res):
                    if n < k and q.lines not in seen:
                        seen.add(q.lines)
                        print(' miss', q.lines, 'surviving, targets', n, k, alt,
                              'keep', owners, 'suppress', sorted(suppressed))
        counts = list(map(sum, fixed))
        out['low'] += min(counts)
        out['high'] += max(counts)
        out['moving_low'] += min(moving)
        out['moving_high'] += max(moving)
        out['guaranteed'] += sum(all(x) for x in zip(*fixed))
        out['possible'] += sum(any(x) for x in zip(*fixed))
        if verbose and max(counts) < len(active):
            print(' conflict', [q.lines for q in active], 'max', max(counts), 'of', len(active))
    return out


def tests():
    for n, k in [(3, 1), (4, 2)]:
        t = tuple(D(i)/10 for i in range(n))
        pair = [Link(ids, t, t, D('0')) for ids in ((1, 2), (3, 4))]
        c = bounds(pair, [((1, 1), (3, 1))], False)
        assert (c['low'], c['high']) == (k, k)


if __name__ == '__main__':
    tests()
    byday, groups = links()
    total = Counter()
    days = {}
    for day, pairs in sorted(byday.items()):
        print('day', day)
        c = bounds(pairs, groups)
        print(sorted(c.items()))
        del c['largest']
        total.update(c)
        days[day] = c
    print('all', sorted(total.items()))
    for day, c in days.items():
        rest = total-c
        print('omit', day, 'links, minimum loss, maximum loss',
              rest['n'], rest['n']-rest['high'], rest['n']-rest['low'])
