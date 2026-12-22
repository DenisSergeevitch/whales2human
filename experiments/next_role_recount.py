"""Independent, decimal-arithmetic recount of the two-recorder switch audit.

Run python3 -I experiments/next_role_recount.py S01.csv S19A.csv with Python 3.11+.
There are no downloads, fitted parameters from later dates or third-party packages.
"""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median
import sys


DATES = dict(zip(('106', '114', '119', '061', '078', '085', '090'),
                 ('2014-04-16', '2014-04-24', '2014-04-29', '2015-03-02',
                  '2015-03-19', '2015-03-26', '2015-03-31')))
PINS = ('1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
M = D('0.001')
H = D('0.100')


@dataclass(frozen=True)
class Train:
    line: int
    tag: str
    rec: str
    t: D
    g: tuple
    role: int

    def day(self):
        return DATES[self.tag[2:5]]

    def valid(self):
        return bool(self.g) and min(self.g) > 0


def import_rows(path, reannotated):
    file = Path(path)
    if sha256(file.read_bytes()).hexdigest() != PINS[reannotated]:
        raise ValueError(f'Unexpected checksum for {file.name}')
    with file.open(encoding='utf-8-sig', newline='') as source:
        for n, r in enumerate(DictReader(source), 2):
            tag = r.get('Tag', r['REC'][:6])
            if tag[2:5] not in DATES:
                continue
            size = int(r['nClicks']) - 1
            if reannotated:
                size = min(2, size)
            gaps = tuple(D(r['ICI' + str(k)]) for k in range(1, size + 1))
            yield Train(n, tag, r['REC'], D(r['TsTo']), gaps, int(r['Whale']))


def index_rows(items, field):
    result = defaultdict(list)
    for x in items:
        result[field(x)].append(x)
    return result


def competing(by_tag):
    crowded = set()
    for rows in by_tag.values():
        marks = sorted((t, row.line) for row in rows
                       for t in accumulate(row.g, initial=row.t))
        for i, (t, j) in enumerate(marks):
            k = i + 1
            while k < len(marks) and marks[k][0] - t <= 2 * M:
                other = marks[k][1]
                if other != j:
                    crowded.update((j, other))
                k += 1
    return crowded


def discrepancy(a, b):
    return max(abs(l-r) for l, r in zip(a.g, b.g, strict=True))


def anchors(by_tag, crowded):
    provisional = []
    decoys = Counter()
    for l, r in combinations(sorted(by_tag), 2):
        if l[2:5] != r[2:5]:
            continue
        edges = [(a, b) for a, b in product(by_tag[l], by_tag[r])
                 if len(a.g) == len(b.g) >= 4 and a.valid() and b.valid()
                 and discrepancy(a, b) <= M]
        deg = Counter(x.line for e in edges for x in e)
        unique = [e for e in edges if all(deg[x.line] == 1 for x in e)]
        offsets = sorted(a.t-b.t for a, b in unique)
        block = max(([o for o in offsets if abs(o-p) <= H] for p in offsets),
                    key=len, default=[])
        print('pair', l, r, 'raw', len(edges), 'unique', len(unique), 'cluster', len(block), end=' ')
        if len(block) < 5:
            print('abstain')
            continue
        mu = median(block)
        for s in range(-10, 11):
            if s:
                decoys[s] += sum(abs(o - mu - s) <= H for o in offsets)
        kept = [(a, b) for a, b in unique if abs(a.t - b.t - mu) <= H]
        print('offset', mu, 'kept', len(kept))
        provisional.extend(kept)
    usage = Counter(x.line for e in provisional for x in e)
    once = [e for e in provisional if all(usage[x.line] == 1 for x in e)]
    good = [(a, b) for a, b in once if a.line not in crowded and b.line not in crowded]
    print('decoys', dict(decoys))
    print('provisional', len(provisional), 'unique', len(once), 'uncrowded', len(good))
    return sorted(good, key=lambda e: (e[0].day(), e[0].t, e[0].line))


def successor(a, rec):
    if sum(x.t == a.t for x in rec) > 1:
        return 'anchor_tie'
    later = [x for x in rec if 0 < x.t - a.t <= 8]
    if not later:
        return 'missing'
    x = min(later, key=lambda y: y.t)
    if sum(y.t == x.t for y in later) != 1:
        return 'next_tie'
    if not x.valid():
        return 'invalid_' + str(x.line)
    return x


def flags(a, x, b, y):
    return ('R' if a.role == x.role else 'S') + ('R' if b.role == y.role else 'S')


@dataclass(frozen=True)
class Case:
    a: Train
    x: Train
    b: Train
    y: Train
    state: str

    def lines(self):
        return (self.a.line, self.x.line, self.b.line, self.y.line)

    def margin(self):
        return min(self.x.t-self.a.t-sum(self.a.g), self.y.t-self.b.t-sum(self.b.g))

    def issue(self):
        if abs((self.x.t-self.a.t) - (self.y.t-self.b.t)) > H:
            return 'lag'
        if len(self.x.g) != len(self.y.g):
            return 'count'
        if discrepancy(self.x, self.y) > M:
            return 'gaps'
        return 'role' if self.state in ('RS', 'SR') else 'ok'


def report(label, cases):
    outcomes = Counter(q.state for q in cases)
    pos = [q for q in cases if q.state != 'RR']
    causes = Counter(q.issue() for q in pos)
    print(label, len(cases), 'RR RS SR SS', *(outcomes[t] for t in ('RR', 'RS', 'SR', 'SS')),
          f"match {causes['ok']}/{len(pos)}", 'lag count gaps role',
          *(causes[i] for i in ('lag', 'count', 'gaps', 'role')))


def rotation(label, cases):
    n = groups = observed = 0
    expectation = Fraction()
    pairs = index_rows(cases, lambda q: (q.a.rec, q.b.rec))
    for group in pairs.values():
        m = len(group)
        if m < 2:
            continue
        group.sort(key=lambda q: q.a.t)
        left, right = zip(*(q.state for q in group))
        hist = [sum(left[i] == 'S' and right[(i+s) % m] == 'S' for i in range(m))
                for s in range(m)]
        n += m
        groups += 1
        observed += hist[0]
        expectation += Fraction(sum(hist), m)
    print(label, 'rotate', groups, 'pairs', n, 'anchors', observed,
          'bilateral vs', expectation, float(expectation))


def retag_cases(cases, redo):
    used = {v.line: v for q in cases for v in (q.a, q.x, q.b, q.y)}
    candidates = {i: [v for v in redo[u.tag] if abs(u.t-v.t) <= M
                      and len(u.g) >= 2 and len(v.g) >= 2
                      and abs(v.g[0]-u.g[0]) <= M and abs(v.g[1]-u.g[1]) <= M]
                  for i, u in used.items()}
    print('retag multiplicity per distinct S01 row', Counter(map(len, candidates.values())))
    print('retag multiplicity per position', Counter(len(candidates[i]) for q in cases
                                                      for i in q.lines()))
    before, after = [], []
    omitted = Counter()
    for q in cases:
        links = [candidates[i] for i in q.lines()]
        if any(len(c) != 1 for c in links):
            omitted[(any(not c for c in links), any(len(c)>1 for c in links))] += 1
            print('retag abstain', q.lines(), [len(c) for c in links])
            continue
        new = flags(*(v[0] for v in links))
        before.append(q)
        after.append(Case(q.a, q.x, q.b, q.y, new))
        if q.state != new:
            print('retag changed', q.lines(), [c[0].line for c in links], q.state, new)
    print('retag exclusions (missing, ambiguous)', omitted)
    report('paired S01', before)
    report('paired S19A labels', after)


def diagnostics(cases):
    print('Post hoc diagnostics, not a replacement for the main test')
    universe = [q for q in cases if q.state != 'RR']
    for cutoff in (M/2, M, 2*M, 5*M, None):
        hits = [q for q in universe if q.state == 'SS'
                and q.issue() not in ('lag', 'count')
                and (cutoff is None or discrepancy(q.x, q.y) <= cutoff)]
        print('gap limit in ms', cutoff*1000 if cutoff else 'none',
              'matches', len(hits), 'of', len(universe), 'omitting March 31',
              sum(q.a.day() != '2015-03-31' for q in hits), 'of',
              sum(q.a.day() != '2015-03-31' for q in universe))
    categories = Counter()
    for q in universe:
        if q.issue() != 'gaps':
            continue
        # Subtract the relative pulse times. Deleting interior click j from
        # both sequences removes element j from the residual trajectory.
        residual = [l - r for l, r in zip(accumulate(q.x.g, initial=0),
                                          accumulate(q.y.g, initial=0), strict=True)]
        bad = [k for k in range(1, len(residual)) if abs(residual[k]-residual[k-1]) > M]
        candidates = []
        if len(bad) >= 2:
            for j in range(1, len(residual)-1):
                v = residual[:j] + residual[j+1:]
                if all(abs(a-b) <= M for a, b in zip(v, v[1:])):
                    candidates.append(j+1)
        categories[(abs(residual[-1]) <= M, bool(candidates))] += 1
        print('diagnostic', *q.lines(), 'duration abs ms', abs(residual[-1])*1000,
              'failed gap indices', bad, 'removable clicks', candidates)
    print('diagnostic (duration within 1 ms, removable click)', dict(categories))


def main(source, retag, *options):
    if options not in ((), ('--diagnostics',)):
        raise SystemExit('Usage: next_role_recount.py S01.csv S19A.csv [--diagnostics]')
    rows = list(import_rows(source, False))
    print('development rows', len(rows), 'clicks', sum(len(x.g)+1 for x in rows),
          'eligible', sum(x.valid() and len(x.g) >= 4 for x in rows))
    tags = index_rows(rows, lambda x: x.tag)
    recs = index_rows(rows, lambda x: x.rec)
    crowded = competing(tags)
    links = anchors(tags, crowded)
    print('anchors by day', Counter(a.day() for a, b in links))
    exclusions = Counter()
    cases = []
    for a, b in links:
        x, y = successor(a, recs[a.rec]), successor(b, recs[b.rec])
        if isinstance(x, str) or isinstance(y, str):
            exclusions[(x if isinstance(x, str) else 'seen', y if isinstance(y, str) else 'seen')] += 1
            print('skip', a.line, getattr(x, 'line', x), b.line, getattr(y, 'line', y))
            continue
        q = Case(a, x, b, y, flags(a, x, b, y))
        print('case', *q.lines(), q.state, q.issue(), 'min margin ms', q.margin()*1000)
        cases.append(q)
    print('exclusions', exclusions)
    report('pooled', cases)
    for day in DATES.values():
        report(day, [q for q in cases if q.a.day() == day])
        report('omit '+day, [q for q in cases if q.a.day() != day])
    clear = [q for q in cases if q.margin() >= H]
    report('overlap', [q for q in cases if q.margin() < 0])
    report('near', [q for q in cases if 0 <= q.margin() < H])
    report('clear', clear)
    report('second match', [q for q in cases if q.issue() in ('ok', 'role')])
    report('no second match', [q for q in cases if q.issue() not in ('ok', 'role')])
    report('no next competition', [q for q in cases if not crowded.intersection((q.x.line, q.y.line))])
    report('measurable', [q for q in cases if M/10 <= discrepancy(q.a, q.b) <= M/2])
    rotation('all', cases)
    rotation('clear', clear)
    retag_cases(cases, index_rows(import_rows(retag, True), lambda x: x.tag))
    if options:
        diagnostics(cases)


if __name__ == '__main__':
    main(*sys.argv[1:])
