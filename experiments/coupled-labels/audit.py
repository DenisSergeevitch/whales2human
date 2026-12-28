"""Simultaneous edits to overlap and return labels, Python 3.11+."""
import argparse
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D, getcontext
from fractions import Fraction
from hashlib import sha256
from itertools import chain, combinations
from pathlib import Path

getcontext().prec = 50
HASH = (
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
)


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong file or version: {path.name}")
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return dict(enumerate(DictReader(handle), 2))


def sequence(row):
    times = [D(row['TsTo'])]
    for i in range(1, int(row['nClicks'])):
        v = row.get(f"ICI{i}")
        if not v or D(v) <= 0:
            return ()
        times.append(times[-1] + D(v))
    return tuple(times)


def candidates(R, S, tol, exact):
    """Use the complete two-piece cover, including the tail of each row."""
    pieces = defaultdict(list)

    def name(r):
        return r['REC'] if exact else r['REC'][:6]

    for j, r in S.items():
        if r['Whale'] == '1' and len(seq := sequence(r)) >= 2:
            pieces[name(r), len(seq)].append((j, seq))

    found = defaultdict(set)
    owners = defaultdict(set)
    for i, r in R.items():
        if r['Focal'] != '1.0' or r['Whale'] != '1':
            continue
        seq = sequence(r)

        def hits(part):
            return [j for j, p in pieces[name(r), len(part)]
                    if all(abs(x-y) <= tol for x, y in zip(part, p))]

        for cut in range(2, len(seq)-1):
            for a in hits(seq[:cut]):
                for b in hits(seq[cut:]):
                    if a != b:
                        found[i].add((a, b, cut))
                        owners[a].add(i)
                        owners[b].add(i)
    kept = {i: (a, b, cut) for i, matches in found.items() if len(matches) == 1
            for a, b, cut in matches if owners[a] == owners[b] == {i}}
    return kept, len(found), sum(map(len, found.values()))


def sets(rows):
    return chain.from_iterable(combinations(rows, k) for k in range(len(rows)+1))


def variants(series, choices):
    for lines in sets(sorted(series.keys() & choices.keys())):
        spans = []
        for i, p in series.items():
            if i in lines:
                cut = choices[i][2]
                spans.extend([(p[0], p[cut-1]), (p[cut], p[-1])])
            else:
                spans.append((p[0], p[-1]))
        yield lines, spans


def flags(spans, t):
    return (int(any(a < t < b for a, b in spans)),
            int(any(t < a <= t+4 for a, _ in spans)))


def table(rows):
    c = Counter(rows)
    return tuple(c[i // 2, i % 2] for i in range(4))


def plus(a, b):
    return tuple(i+j for i, j in zip(a, b, strict=True))


def support(options):
    """Block -> {tuple of split row numbers: outcome table}.

    Retain a witness with fewest edits for every sum. Distinct blocks must
    have disjoint edit sets. Equal partial sums have identical continuations.
    """
    total = {(0, 0, 0, 0): ()}
    for block in options:
        new = {}
        for a, old in total.items():
            for ids, b in block.items():
                u = plus(a, b)
                witness = tuple(sorted(old + ids))
                if u not in new or (len(witness), witness) < (len(new[u]), new[u]):
                    new[u] = witness
        total = new
    return total


def rate(v):
    a, b, c, d = v
    return Fraction(d, c+d) - Fraction(b, a+b)


def limits(total):
    pairs = [(rate(v), v) for v in total if sum(v[:2]) and sum(v[2:])]
    return min(pairs), max(pairs)


def ids(nums):
    return ','.join(map(str, sorted(nums))) or '-'


def bits(pair):
    return str(pair[0]) + str(pair[1])


def compute(R, S, B, run, cases):
    def emit(*row):
        if cases:
            print(run, *row, sep='\t')

    def show(*row):
        if not cases:
            print(*row)

    info = {}
    for r in B.values():
        full = r['tag']
        tag = full[:2] + full[5:]
        if tag in info:
            raise ValueError(f'Deployment key collision {tag}')
        date = full[2:8]
        if date == '15_091':
            date = '15_090'
        info[tag] = (date, D(r['on_whale_s']), D(r['off_whale_s']))
    tol = D('0.000020' if run == '20' else '0.000100')
    pairs, nc, nm = candidates(R, S, tol, run == 'rec')
    show('run', run, 'R rows with matches, covers, kept', nc, nm, len(pairs))
    for i, val in sorted(pairs.items()):
        emit('pair', i, *val)
    show('kept R lines', ids(pairs))
    blocks = defaultdict(dict)
    starts = Counter()
    for i, r in R.items():
        blocks[r['Tag'], r['REC'], r['Bout']][i] = r
        starts[r['Tag'], D(r['TsTo'])] += 1
    results = []
    x, y, both, witnesses = set(), set(), set(), set()
    incomplete = 0
    for (tag, _, _), block in blocks.items():
        unit, on, off = info[tag]
        series = {i: sequence(r) for i, r in block.items() if r['Focal'] == '1.0'}
        if not all(series.values()):
            incomplete += 1
            continue
        times = sorted(chain.from_iterable(series.values()))
        cues = {i: t for i, r in block.items() if r['Focal'] == '0.0'
                and starts[tag, (t := D(r['TsTo']))] == 1
                and on <= t-7 and t+4 < off and any(t-7 < tt < t for tt in times)}
        if not cues:
            continue
        paths = {ls: {i: flags(spans, t) for i, t in cues.items()}
                 for ls, spans in variants(series, pairs)}
        original, edited = paths[()], paths[max(paths, key=len)]
        for i, initial in original.items():
            changed = []
            for key, marks in paths.items():
                if marks[i][0] != initial[0]:
                    x.add(i)
                if marks[i][1] != initial[1]:
                    y.add(i)
                if len(key) == 1 and marks[i] != initial:
                    changed.append(key[0])
                    if initial == (1, 0) and marks[i] == (0, 1):
                        both.add(i)
                        witnesses.add(unit)
                        show('joint witness: unit, cue, split R line', unit, i, key[0])
            emit('cue', i, bits(initial), bits(edited[i]), ids(changed))
        joint = {k: table(m.values()) for k, m in paths.items()}
        frozen = {k: table((original[i][0], v[1]) for i, v in m.items())
                  for k, m in paths.items()}
        results.append((unit, joint, frozen))
    units = sorted({u for u, _, _ in results})
    show('units, blocks, blocks excluded for incomplete wearer', len(units), len(results), incomplete)
    show('X, Y, intersection, one edit joint, units with witness',
         len(x), len(y), len(x & y), len(both), len(witnesses))
    for j, label in [(1, 'joint'), (2, 'hold X')]:
        opts = [r[j] for r in results]
        for state, key in [('joined', min), ('split', max)]:
            fixed = [{(): d[key(d, key=len)]} for d in opts]
            v, = support(fixed)
            show(label, state, v, f'{100*float(rate(v)):.6f}')
        total = support(opts)
        if j == 1:
            for v in total:
                emit('table', *v)
        show(label, 'distinct tables', len(total))
        for q, v in limits(total):
            show('extreme, points, edits', v, f'{float(q)*100:.6f}', ids(total[v]))
    for unit in units:
        pruned = support([a for u, a, _ in results if u != unit])
        show('omit', unit, *(f'{100*float(q):.6f}' for q, _ in limits(pruned)))


def tests():
    spans = dict(variants({1: (-2, -1, 1, 2)}, {1: (2, 3, 2)}))
    a, b = spans[()], spans[(1,)]
    assert flags(a, 0) == (1, 0) and flags(b, 0) == (0, 1)
    assert flags(a + [(4, 5)], 0) == (1, 1)
    assert flags(b + [(4, 5)], 0) == (0, 1)
    assert flags([(0, 2), (-1, 0), (5, 6)], 0) == (0, 0)
    block = {(): (0, 0, 1, 0), (1,): (0, 1, 0, 0)}
    assert len(support([block, {(): block[()], (2,): block[(1,)]}])) == 3


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs=3, type=Path, help='R D bounds, in this order')
    parser.add_argument('--cases', action='store_true', help='print only private comparison keys')
    args = parser.parse_args()
    tests()
    r, s, b = [read(p, h) for p, h in zip(args.inputs, HASH, strict=True)]
    for run in ('100', '20', 'rec'):
        compute(r, s, b, run, args.cases)
