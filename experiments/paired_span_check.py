"""Exploratory follow-up. See paired-span-check.md. Keep JSON private."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_span as m


def shape(row):
    return [(t-row.start)/row.length for t in row.marks[1:-1]]


def anchors(groups, bad):
    audit = defaultdict(Counter)
    results = []
    for rec, rows in sorted(groups.items()):
        c = audit[m.DATES[rec[:6]]]
        seq = sorted(rows, key=lambda r: (r.start, r.line))
        times = Counter(r.start for r in seq)
        tracks = defaultdict(list)
        for r in seq:
            tracks[r.role].append(r)
        before, after = {}, {}
        for track in tracks.values():
            for r, s in zip(track, track[1:]):
                before[s.line] = r
                after[r.line] = s
        for u, v in zip(seq, seq[1:]):
            c['pairs'] += 1
            if (u.role == 1) == (v.role == 1) or not 0 < v.start-u.start <= 2000:
                c['roles_or_time'] += 1
                continue
            if any(times[z.start] != 1 or z.line in bad for z in (u, v)):
                c['unclear_anchor'] += 1
                continue
            c['anchors'] += 1
            a, b = after.get(u.line), after.get(v.line)
            if not a or not b:
                c['missing_both' if not a and not b else 'missing_a' if not a else 'missing_b'] += 1
                continue
            if any(times[z.start] != 1 or z.line in bad for z in (a, b)):
                c['unclear_return'] += 1
                continue
            if max(a.start-u.start, b.start-v.start) > 10000:
                c['late'] += 1
                continue
            if u.marks[-1] >= a.start or v.marks[-1] >= b.start:
                c['overlap_self'] += 1
                continue
            c['eligible'] += 1
            # Keep the original order of the anchor roles, even for reversed returns.
            r = dict(rec=rec, roles=(u.role, v.role), day=m.DATES[rec[:6]], start=v.start,
                     ids=[z.line for z in (u, v, a, b)], na=len(a.marks), nb=len(b.marks),
                     a=a.length, b=b.length, pa=a.start-u.start, pb=b.start-v.start,
                     ia=a.marks[1]-a.start if len(a.marks)>1 else None,
                     ib=b.marks[1]-b.start if len(b.marks)>1 else None,
                     lag=b.start-a.start, diff=b.length-a.length)
            r['drift'] = r['pb']-r['pa']
            if r['na'] == r['nb'] == 5:
                r.update(sa=shape(a), sb=shape(b))
            old = before.get(u.line), before.get(v.line)
            if all(p and p.line not in bad and times[p.start] == 1
                   and z.start-p.start <= 10000 and z.start > p.marks[-1]
                   for p, z in zip(old, (u, v))):
                r.update(qa=u.start-old[0].start, qb=v.start-old[1].start)
                c['histories'] += 1
            results.append(r)
    return results, audit


def features(group, name):
    if name in ('period', 'first', 'length', 'span'):
        return [(-x, y) for x, y in (m.components(r)[name] for r in group)]
    if name == 'shape':
        return [(r['sa'], r['sb']) for r in group]
    if name == 'change':
        return [(r['pa']-r['qa'], r['pb']-r['qb']) for r in group]
    if name == 'residual':
        a, b = (mean(r[k] for r in group) for k in ('pa','pb'))
        return [(r['pa']-(r['qa']+a)/2, r['pb']-(r['qb']+b)/2) for r in group]
    raise ValueError(name)


def compare(rows, name, local=False):
    """Each donor occurs exactly once in a full set of cyclic offsets."""
    if name == 'first':
        rows = [r for r in rows if r['ia'] is not None and r['ib'] is not None]
    blocks = m.groups_of(rows)
    if local:
        blocks = [g[i:i+4] for g in blocks for i in range(0, len(g)-1, 4)]
    def distance(x, y):
        if name == 'shape':
            return sum(abs(i-j) for i, j in zip(x, y))/3
        return abs(x-y)
    vals = defaultdict(list)
    for block in blocks:
        pairs = features(block, name)
        for x, y in pairs:
            observed = distance(x, y)
            rotated = mean(distance(x, donor) for _, donor in pairs)
            vals[block[0]['day']].append(dict(observed=observed, rotated=rotated, gain=rotated-observed))
    days = {d: m.avg(v) for d, v in sorted(vals.items())}
    return dict(n=sum(map(len, vals.values())), blocks=len(blocks), equal=m.avg(days.values()),
                days=days, counts={d: len(v) for d, v in vals.items()},
                pooled=m.avg(item for group in vals.values() for item in group),
                omit={d: m.avg(v for other, v in days.items() if other != d) for d in days})


def panel(path, digest):
    g, bad, _ = m.load(path, digest, 30)
    rows, counts = anchors(g, bad)
    orig, _ = m.select(g, bad)
    split = [dict(r, roles=(*r['roles'], r['na'], r['nb'])) for r in orig]
    subsets = dict(free=rows, disjoint=list(m.disjoint(rows)), local=rows,
                   different=[r for r in rows if r['na'] != r['nb']],
                   five=[r for r in rows if r['na'] == r['nb'] == 5],
                   history=[r for r in rows if 'qa' in r], fixed_counts=split)
    fields = {k: ('period', 'length', 'first', 'span') for k in ('free','disjoint','local')}
    fields.update(different=('period','length'), five=('period','length','shape'),
                  history=('period','change','residual'), fixed_counts=('span',))
    out = {k: {name: compare(subsets[k], name, local=k=='local') for name in names}
           for k, names in fields.items()}
    example = max((r for r in orig if r['na'] != r['nb']), key=lambda r: abs(r['drift']), default=None)
    return dict(results=out, cases=rows, daily=counts, total=sum(counts.values(), Counter()),
                example=example, small_date=[r for b in m.groups_of(orig) for r in b
                                            if r['day']=='2014-04-29'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    print(json.dumps(dict(s01=panel(args.s01, m.S01), s19a=panel(args.s19a, m.S19A)),
                     indent=2, sort_keys=True, default=float, allow_nan=False))
