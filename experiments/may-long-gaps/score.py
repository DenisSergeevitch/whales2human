"""T-2992. Decompose an observed endpoint deficit with the T-865 readers."""
from bisect import bisect_right
from collections import defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

EXP = Path(__file__).resolve().parents[1]
for script, pin in [
    ('lead_placebo.py', 'a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c'),
    ('lead_placebo_may.py', 'cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8')
]:
    if sha256((EXP/script).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != pin:
        raise ValueError('Use the T-865 revision of '+script)
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


def circle(marks, length, width):
    """Integral by gaps and independently by union of arcs, in ticks."""
    if not marks:
        return 0.
    assert 0 < width <= length and 0 < marks[0] <= marks[-1] <= length
    covered = sum(min(b-a, width)
                  for a, b in zip(marks, marks[1:]+[marks[0]+length]))
    arcs = []
    for t in marks:
        arcs.append((t, min(t+width, length)))
        if t+width > length:
            arcs.append((0, t+width-length))
    total = end = 0
    for a, b in sorted(arcs):
        total += max(0, b-max(a, end))
        end = max(b, end)
    assert total == covered
    return covered/length


def tests():
    assert circle([], 40, 10) == 0
    assert circle([10, 20, 30, 40], 40, 10) == 1
    assert circle([36, 37, 37], 40, 10) == 11/40
    assert circle([1, 39], 40, 10) == 12/40
    assert 1-circle([40], 40, 10) == .75
    for width in [8, 10]:
        for m in [[1, 39], [40], [6, 6, 17]]:
            hits = [any((end-t) % 40 < width for t in m) for end in range(40)]
            assert sum(hits)/40 == circle(m, 40, width)
    print('circle: empty, uniform, clustered, wrap, end, exhaustive shifts OK')


def group(rows, key):
    d = defaultdict(list)
    for x in rows:
        d[key(x)].append(x)
    return d


def linked(a, b):
    return (a[6] == b[6] and a[3] and a[4] is not None
            and a[1]+a[2]+a[4] == b[1])


def recording(rows, root):
    with (root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv').open(
            encoding='utf-8-sig', newline='') as f:
        labels = {i: (r['REC'], r['Bout']) for i, r in enumerate(csv.DictReader(f), 2)}
    loc = defaultdict(list)
    for r in rows:
        if r.focal == 1:
            loc[r.unit, r.start, 's'].append(labels[r.line])
            if r.complete:
                loc[r.unit, r.end, 'e'].append(labels[r.line])

    def same(a, b):
        found = [loc[w[0], t, k] for w in (a, b)
                 for t, k in [(w[1], 'e'), (w[1]+w[2], 's')]]
        if all(len(x) == 1 and x == found[0] and all(x[0]) for x in found):
            return found[0][0]
    return same, labels


@dataclass
class Edge:
    day: str
    unit: str
    idx: int
    order: str
    parity: int
    cell: tuple
    focus: bool
    inside: bool
    same: bool
    s: int
    h: int
    c: float | None
    any_a: int
    active: int | None
    first: int
    prev: int | None
    older: int | None
    later: int | None
    n: int
    interior: bool

    @property
    def r(self):
        return self.h-self.c


def build(root, panel, mode='raw'):
    early = panel == 'early'
    if early:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
        same, labels = recording(rows, root)
    else:
        rows, dates = M.load(root, views=mode == 'views'), M.DATES
        if mode == 'clean':
            rows = [r for r in rows if r.unit not in ('sw140b_Coda_27', 'sw143a_Coda_8')]
    L.flag_duplicates(rows, dates)
    rows = [r for r in rows if not r.unit.startswith('screen:')]
    iv, _ = L.build_intervals(rows, dates)
    by = group(rows, lambda r: r.unit)
    screen = L.screened(rows, by)
    sec = L.SEC
    cut = sec//5 if mode == 'buffer' else 0
    bins = [i*sec for i in [1, 2, 4, 8, 16]]
    ranges, on = {}, {}
    for u, rr in by.items():
        spans = []
        for r in sorted(rr, key=lambda x: (x.start, x.line)):
            if not spans or r.start > spans[-1][1]+30*sec:
                spans.append([r.start, r.reach])
            spans[-1][1] = max(spans[-1][1], r.reach)
        for k, span in enumerate(spans):
            ranges[u, k] = span
        on[u] = sorted(w.start for w in rr if w.focal == 0
                       and (mode != 'unflag' or not w.flag))
        if mode == 'screen':
            on[u] = screen[u].on
    edges, pos = [], 0
    for i, (a, b) in enumerate(zip(iv, iv[1:])):
        if not linked(a, b):
            pos = 0
            continue
        parity = pos % 2
        pos += 1
        if not b[3] or a[2] == b[2]:
            continue
        u = a[0]
        rec = same(a, b) if early else True
        starts = on[u]
        if mode == 'recA' and rec:
            starts = sorted(w.start for w in by[u] if w.focal == 0 and labels[w.line] == rec)
        short, long = sorted((a, b), key=lambda x: x[2])
        order = 'SL' if short is a else 'LS'
        s, l = short[2], long[2]
        t0, e, t = a[1], long[1], long[1]+l
        lo, hi = ranges[a[6]]

        def hit(end, width=sec, shift=0):
            return int(L.count(starts, end-width, end-shift) > 0)

        m = [x-e for x in starts[bisect_right(starts, e):bisect_right(starts, t)]]
        cell = (bisect_right(bins, s), bisect_right(bins, l), order)
        edges.append(Edge(dates[a[5]], u, i+int(long is b), order, parity, cell,
                          l > 2*s-sec, s >= sec, bool(rec),
                          hit(short[1]+s, shift=cut), hit(t, shift=cut),
                          circle(m, l, sec-cut) if l >= sec else None, int(bool(m)),
                          hit(t0, 6*sec) if lo <= t0-6*sec else None,
                          hit(e+sec), hit(t-sec) if l >= 2*sec else None,
                          hit(t-2*sec) if l >= 3*sec else None,
                          hit(t+sec) if hi >= t+sec and l >= 2*sec else None,
                          len(m), lo <= t0-6*sec and hi >= b[1]+b[2]+6*sec))
    print(panel, mode, 'input dates', ' '.join(sorted(set(dates.values()))))
    return edges


def match(a, b, key=lambda x: x.cell):
    one, two = group(a, key), group(b, key)
    keys = sorted(one.keys() & two.keys())
    # Give each row the fraction of that cell belonging to the other panel.
    def side(x, y):
        return [(r, len(y[k])/(len(x[k])+len(y[k]))) for k in keys for r in x[k]]
    return side(one, two), side(two, one), len(keys)


def mean(weighted, attr):
    return sum(getattr(x, attr)*w for x, w in weighted)/sum(w for _, w in weighted)


def fmt(*values):
    return ' '.join(f'{v:+.6f}' for v in values)


def raw(panel):
    return [(x, 1) for x in panel]


def summarize(label, a, b, fields='s any_a h c r', key=lambda x: x.cell,
              detail=False):
    x, y, cells = match(a, b, key)
    print(label, len(a), len(b), cells, len(x), len(y), end=' ')
    if not cells:
        print('unsupported')
        return
    cols = fields.split()
    m = [mean(x, f) for f in cols]
    n = [mean(y, f) for f in cols]
    print(fmt(*m), '|', fmt(*n), '|', fmt(*(p-q for p, q in zip(m, n))))
    if detail:
        for name, one, two in [('raw', raw(a), raw(b)),
                               ('shared', raw([r for r, _ in x]), raw([r for r, _ in y])),
                               ('weighted', x, y)]:
            p, q = mean(one, 'any_a'), mean(two, 'any_a')
            v, w = mean(one, 'h')/p, mean(two, 'h')/q
            print(name, 'H C R any S', *[fmt(*(mean(side, f) for f in 'h c r any_a s'.split()))
                                         for side in [one, two]])
            print(name, 'H|any and H gap via any,conditional', fmt(v, w, (p-q)*(v+w)/2,
                                                                   (v-w)*(p+q)/2))


def counts(rows):
    return (len(rows), sum(e.s for e in rows), sum(e.h for e in rows),
            sum(e.s > e.h for e in rows), sum(e.h > e.s for e in rows))


def focus(rows):
    return [e for e in rows if e.focus and e.c is not None]


def unique(rows):
    return [v[0] for v in group(rows, lambda e: e.idx).values()]


def margins(a, b):
    print('strict, mirror, focus: N short long short-only long-only')
    def output(label, rows):
        print(label, *counts(rows), '|', *counts([e for e in rows if not e.focus]),
              '|', *counts([e for e in rows if e.focus]))

    mix = within = 0
    for target in [False, True]:
        def part(rows):
            z = [e for e in rows if e.focus == target]
            return len(z)/len(rows), sum(e.s-e.h for e in z)/len(z)
        p, v = part(a)
        q, w = part(b)
        mix += (q-p)*(w+v)/2
        within += (w-v)*(q+p)/2
    print('May minus early S-H: mix within total', fmt(mix, within, mix+within))
    for label, rows in [('early', a), ('May', b)]:
        output(label, rows)
        for day, z in sorted(group(rows, lambda r: r.day).items()):
            output(day, z)
        if label == 'May':
            for unit, z in sorted(group(rows, lambda r: r.unit).items()):
                output(unit, z)
    assert counts(a) == (871, 215, 278, 101, 164)
    assert counts(b) == (223, 56, 43, 32, 19)
    assert counts([e for e in a if e.focus]) == (245, 75, 82, 40, 47)
    assert counts([e for e in b if e.focus]) == (89, 28, 8, 22, 2)


def run(root):
    tests()
    a, b = build(root, 'early'), build(root, 'May')
    margins(a, b)
    days = sorted({e.day for e in a})
    units = sorted({e.unit for e in b})
    a, b = focus(a), focus(b)
    print('focus with l >= 1: N short long short-only long-only, distinct long, any, H C R')
    for rows in [a, b]:
        for d, z in [('pool', rows)]+sorted(group(rows, lambda r: r.day).items()):
            print(d, *counts(z), len(unique(z)), sum(e.any_a for e in z),
                  fmt(*(mean(raw(z), f) for f in 'hcr')))
    print('label input1 input2 cells shared1 shared2 S any H C R | second | difference')
    summarize('main', a, b, detail=True)
    by_day = group(b, lambda r: r.day)
    for k, z in sorted(by_day.items()):
        summarize(k, a, z)
    for k in ['SL', 'LS']:
        summarize(k, [r for r in a if r.order == k], [r for r in b if r.order == k])
    for d in days:
        summarize('drop-'+d, [r for r in a if r.day != d], b)
    for u in units:
        summarize('drop-'+u, a, [r for r in b if r.unit != u])
    for k in [True, False]:
        summarize('early-May-'+str(k), [r for r in a if ('-05-' in r.day) == k], b)
    for k in [0, 1]:
        summarize('parity-'+str(k), [r for r in a if r.parity == k],
                  [r for r in b if r.parity == k])
    summarize('unique', unique(a), unique(b))
    summarize('inside', [r for r in a if r.inside], [r for r in b if r.inside])
    summarize('same', [r for r in a if r.same], b)
    summarize('recA', [r for r in focus(build(root, 'early', 'recA')) if r.same], b)
    for k in ['screen', 'unflag', 'buffer', 'clean', 'views']:
        left = a if k in ['clean', 'views'] else focus(build(root, 'early', k))
        right = focus(build(root, 'May', k))
        summarize(k, left, right)

    print('long windows: H then indicated flag | second | difference')
    for attr in ['first', 'prev', 'older', 'later']:
        summarize(attr, [e for e in a if getattr(e, attr) is not None],
                  [e for e in b if getattr(e, attr) is not None], 'h '+attr)
    print('first and last second overlap (l < 2)', sum(r.prev is None for r in a),
          sum(r.prev is None for r in b))
    print('state: recent vs none H C R | second | difference')
    for label, rows in [('early', a), ('May', b)]+sorted(group(a+b, lambda r: r.day).items()):
        yes, no = [[r for r in rows if r.active == k] for k in (1, 0)]
        summarize(label+'-unit', yes, no, 'h c r', lambda e: e.unit)
        summarize(label+'-joint', yes, no, 'h c r', lambda e: (e.unit, e.cell))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
