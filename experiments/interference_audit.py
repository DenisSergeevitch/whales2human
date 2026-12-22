"""Post-result timestamp and indexed IPI audit. See interference-audit.md.

Print private JSON. IPIj is treated only as an indexed annotation.
All timing computations use exact rational milliseconds.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from math import gcd, lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interference as m


GRID = Q(1, 10)
CATEGORIES = ('subgrid', 'band', 'far')
TAGS = set(m.DAYS) - {'sw103a'}


def number(s):
    if s is None or s.strip().lower() in ('', 'nan', 'na', 'null', 'none'):
        return None
    return Q(s)


def key(r, tag):
    n = int(r['nClicks'])
    return tag, Q(r['TsTo']), n, tuple(Q(r[f'ICI{j}']) for j in range(1, n))


def records(path, transfer, candidates=None):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row['Tag'] if transfer else row['REC'][:6]
            if tag not in TAGS:
                continue
            # S19A includes a 54-click mark but has only 40 ICI columns.
            # Require a possible S01 count before accessing any active gaps.
            if candidates is not None and (tag, int(row['nClicks'])) not in candidates:
                continue
            yield i, row, key(row, tag)


def resolution(values):
    """Grid through zero implied by stored decimals, not a sensor specification."""
    data = [Q(s) for s in values]
    scale = lcm(*(x.denominator for x in data))
    tick = Q(gcd(*(int(x*scale) for x in data)), scale)
    return dict(n=len(data), max_decimal_places=max(-Decimal(s).as_tuple().exponent for s in values),
                grid_ms=float(1000*tick), seconds_exact=str(tick))


def grid(rows):
    return dict(TsTo=resolution([r['TsTo'] for r in rows]),
                ICI=resolution([r[f'ICI{j}'] for r in rows for j in range(1, int(r['nClicks']))]))


def links(s01, s19, used):
    if sha256(s19.read_bytes()).hexdigest() != m.S19A:
        raise ValueError('Unexpected S19A SHA-256')
    source = list(records(s01, False))
    keys = Counter(k for _, _, k in source)
    targets = defaultdict(list)
    candidates = {(k[0], k[2]) for k in keys}
    for i, r, k in records(s19, True, candidates):
        targets[k].append((i, r))
    linked = {}
    stats = {group: Counter(rows=0, matched=0, absent=0, multiple=0, ambiguous_source=0,
                            whale_disagrees=0, wearer_disagrees=0, focal_disagrees=0,
                            missing_whale=0, missing_focal=0)
             for group in ('selected', 'included')}
    for i, r, k in source:
        counts = Counter(rows=1)
        if not targets[k]:
            counts['absent'] += 1
        elif len(targets[k]) != 1:
            counts['multiple'] += 1
        elif keys[k] != 1:
            counts['ambiguous_source'] += 1
        else:
            linked[i] = targets[k][0]
            other = linked[i][1]
            role, whale, focal = Q(r['Whale']), number(other['Whale']), number(other['Focal'])
            counts.update(matched=1, missing_whale=int(whale is None), missing_focal=int(focal is None),
                          whale_disagrees=int(whale is not None and role != whale),
                          wearer_disagrees=int(whale is not None and (role == 1) != (whale == 1)),
                          focal_disagrees=int(focal is not None and (role == 1) != (focal == 1)))
        stats['selected'].update(counts)
        if i in used:
            stats['included'].update(counts)
    grids = dict(selected=grid([r for _, r, _ in source]),
                 included=grid([r for i, r, _ in source if i in used]))
    return linked, stats, grids


def category(distance):
    return 'subgrid' if distance < GRID else ('band' if distance <= 10 else 'far')


def rotations(blocks):
    full, nonzero = {k: defaultdict(Counter) for k in CATEGORIES}, defaultdict(Counter)
    details = []
    for block in blocks:
        n, day = len(block), block[0].day
        offsets = {k: [0]*n for k in CATEGORIES}
        for i, p in enumerate(block):
            for k in range(n):
                b = m.transplant(p.b, block[(i+k) % n].b)
                cat = category(m.nearest(p.a.clicks[1:4], b[1:4]))
                offsets[cat][k] += 1
        for cat, counts in offsets.items():
            full[cat][day].update(n=n, observed=counts[0], expected=Q(sum(counts), n))
        small = offsets['subgrid']
        nonzero[day].update(n=n, observed=small[0], expected=Q(sum(small[1:]), n-1))
        details.append(dict(rec=block[0].rec, a_role=block[0].a.role, b_role=block[0].b.role,
                            b_ids=[p.b.row for p in block], offsets=offsets))
    return {k: m.summary(v) for k, v in full.items()}, m.summary(nonzero), details


def bounds(differences, threshold, strict):
    """Intersect all open (strict) or closed flag intervals with [-0.1,0.1].
    The lower indicator is one iff their union covers that entire domain.
    """
    def before(x, y):
        return x < y if strict else x <= y

    intervals = sorted((d-threshold, d+threshold) for d in differences
                       if before(d-threshold, GRID) and before(-GRID, d+threshold))
    if not intervals:
        return 0, 0
    reach = -GRID
    for start, end in intervals:
        if not before(start, reach):
            return 0, 1
        reach = max(reach, end)
        if before(GRID, reach):
            return 1, 1
    return 0, 1


def compare_ipi(values):
    if values is None:
        return 'unlinked'
    if None in values:
        return 'missing'
    if min(values) <= 0:
        return 'nonpositive'
    return 'equal' if values[0] == values[1] else 'different'


def summarize(rows):
    def stats(subset):
        counts = dict(n=len(subset), multiple_subgrid=sum(r['subgrid_count'] > 1 for r in subset),
                      tied_minimum=sum(r['ties'] > 1 for r in subset))
        for kind in ('closest', 'others'):
            c = Counter(x for r in subset for x in r[kind])
            valid = c['equal'] + c['different']
            counts[kind] = dict(valid=valid, equal=c['equal'], different=c['different'],
                                missing=c['missing'], nonpositive=c['nonpositive'],
                                unlinked=c['unlinked'], rate=c['equal']/valid if valid else None)
        return counts

    return dict(**stats(rows), days={d: stats([r for r in rows if r['day'] == d])
                                     for d in sorted({r['day'] for r in rows})})


def inspect(p, linked):
    a, b = p.a, p.b
    pairs = {(i, j): a.clicks[i-1]-b.clicks[j-1] for i, j in product(range(2, 5), repeat=2)}
    closest = min(pairs, key=lambda ij: (abs(pairs[ij]), ij))
    gap = abs(pairs[closest])
    annotations = {}
    for i, j in pairs:
        values = None
        if a.row in linked and b.row in linked:
            values = (number(linked[a.row][1][f'IPI{i}']), number(linked[b.row][1][f'IPI{j}']))
        annotations[i, j] = compare_ipi(values)
    return dict(day=p.day, rec=p.rec, a=a.row, b=b.row,
                a_link=linked.get(a.row, (None,))[0], b_link=linked.get(b.row, (None,))[0],
                indices=closest, gap_ms=float(gap), exact_ms=str(gap), category=category(gap),
                ties=sum(abs(x) == gap for x in pairs.values()),
                subgrid_count=sum(abs(x) < GRID for x in pairs.values()),
                closest=[annotations[closest]], others=[v for ij, v in annotations.items() if ij != closest],
                subgrid=bounds(pairs.values(), GRID, True), ms10=bounds(pairs.values(), 10, False))


def timing(rows, key):
    low, high = zip(*(r[key] for r in rows))
    return dict(minimum=sum(low), maximum=sum(high),
                observed=sum(r['category'] == 'subgrid' if key == 'subgrid' else
                             r['category'] != 'far' for r in rows))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    pairs, _ = m.load(args.s01, m.S01)
    blocks = m.groups(pairs)
    used = {mark.row for block in blocks for p in block for mark in (p.a, p.b)}
    linked, stats, grids = links(args.s01, args.s19a, used)
    categories, nonzero, offsets = rotations(blocks)
    rows = [inspect(p, linked) for block in blocks for p in block]
    ipi = {cat: summarize([r for r in rows if r['category'] == cat]) for cat in CATEGORIES}
    for cat in CATEGORIES:
        if ipi[cat]['n'] != categories[cat]['flags']:
            raise ArithmeticError('Observed and zero-offset classifications differ')
    example = min(rows, key=lambda r: Q(r['exact_ms']))
    results = dict(inputs={'S01': m.S01, 'S19A': m.S19A}, n=len(rows), grid=grids,
                   links=stats, categories=categories, subgrid_nonzero=nonzero,
                   offsets=offsets, ipi=ipi, timing={k: timing(rows, k) for k in ('subgrid','ms10')},
                   example=example, pairs=rows)
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
