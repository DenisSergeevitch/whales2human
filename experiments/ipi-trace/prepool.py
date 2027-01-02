"""Measure reference recovery when any valid destination prefix can compete."""
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trace

RULES = ('time', 'pulse', 'agree')


def prefix(row):
    try:
        n = Decimal(row['nClicks'])
        u, v = (Decimal(row['ICI'+str(j)]) for j in (1, 2))
    except InvalidOperation:
        return None
    if not (n.is_finite() and n >= 3 and u.is_finite() and v.is_finite() and u > 0 and v > 0):
        return None
    p = trace.pulse(row, 3)
    return (u, u+v, p) if p else None


def roster(query, candidates):
    if not query:
        return {}
    x, y, p = query
    out = {}
    for j, (u, v, q) in candidates.items():
        gaps = (0, x-u, y-v)
        spread = max(gaps)-min(gaps)
        if spread <= Decimal('.005'):
            out[j] = spread, sum(abs(s-t) for s, t in zip(p, q))
    return out


def choices(pool):
    def winner(k):
        best = min((v[k] for v in pool.values()), default=None)
        tied = [j for j, v in pool.items() if v[k] == best]
        return tied[0] if len(tied) == 1 else None
    a, b = winner(0), winner(1)
    return a, b, a if a == b else None


def classify(pool, target):
    full = choices(pool)
    deleted = choices({k: v for k, v in pool.items() if k != target})
    return {rule: (x == target, x is not None and x != target, x is None, y is not None)
            for rule, x, y in zip(RULES, full, deleted)}


def collect(path):
    links = trace.links(path)
    linked, tags = defaultdict(set), defaultdict(dict)
    for a, b, i, j, *_ in links:
        linked[a, b].add(j)
        linked[b, a].add(i)
    for j, r in enumerate(trace.read(path, trace.PINS[0]), 2):
        if (p := prefix(r)):
            tags[r['Tag']][j] = p
    for a, b, i, j, *_ in links:
        for x, y, query, target in ((a,b,i,j), (b,a,j,i)):
            wide = roster(tags[x].get(query), tags[y])
            small = {k: v for k, v in wide.items() if k in linked[x,y]}
            assert target in linked[x,y] and (target in wide) == (target in small)
            yield (x[:-1], len(small), len(wide), target in wide,
                   classify(small, target), classify(wide, target))


def summary(rows, date):
    known = [r for r in rows if r[1] >= 2]
    new = [r for r in rows if r[1] < 2 <= r[2]]
    for panel, items, col in [('original', known, 4), ('expanded', known, 5),
                              ('new', new, 5), ('combined', known + new, 5)]:
        for rule in RULES:
            out = dict(date=date, panel=panel, rule=rule, queries=len(rows),
                       target_screened_in=sum(r[3] for r in rows),
                       linked_empty=sum(r[1] == 0 for r in rows),
                       broad_empty=sum(r[2] == 0 for r in rows),
                       ambiguous=len(items), represented=sum(r[3] for r in items),
                       candidates=sum(r[col-3] for r in items),
                       larger=sum(r[2] > r[1] for r in items))
            for k, name in enumerate(('right','wrong','abstain','substitute')):
                out[name] = sum(r[col][rule][k] for r in items)
                if panel == 'expanded':
                    changes = [r[5][rule][k] - r[4][rule][k] for r in items]
                    out[name+'_gain'] = changes.count(1)
                    out[name+'_loss'] = changes.count(-1)
                else:
                    out[name+'_gain'] = out[name+'_loss'] = ''
            assert out['right'] + out['wrong'] + out['abstain'] == len(items)
            yield out


if __name__ == '__main__':
    rows = list(collect(Path(sys.argv[1])))
    assert len(rows) == 642
    output = list(summary(rows, 'all'))
    for day in sorted({r[0] for r in rows}):
        output.extend(summary([r for r in rows if r[0] == day], day))
    with (HERE/'prepool.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
