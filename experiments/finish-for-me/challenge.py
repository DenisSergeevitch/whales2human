"""Sensitivity checks on the two primary samples. See plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def closest(ranges, target):
    """Return a single setting supported on two different dates."""
    possible = []
    for (d, a, b), (e, c, f) in combinations(ranges, 2):
        if d!=e and max(a, c)<=min(b, f):
            possible.append(min(max(target, a, c), b, f))
    return min(possible, key=lambda x: (abs(target-x), x), default=None)


def inside(x, y):
    return 3*y<=4*x<=5*y


def sensitivity(gaps, cut, rows):
    per_day = {}
    bridge, scale = [], []
    for day, y in rows:
        ratios = [a/b for a, b in zip(gaps, y)]
        error = max(abs(v-1) for v in ratios)
        per_day[day] = min(error, per_day.get(day, error))
        if all(i==cut or inside(a, b) for i, (a, b) in enumerate(zip(gaps, y))):
            bridge.append((day, F(3*y[cut], 4), F(5*y[cut], 4)))
        if 3*max(ratios)<=5*min(ratios)+1e-12:
            exact = [F(a, b) for a, b in zip(gaps, y)]
            scale.append((day, 4*max(exact)/5, 4*min(exact)/3))
    return sorted(per_day.values())[1], closest(bridge, gaps[cut]), closest(scale, 1)


def split(gaps, rows):
    # For total s the first part u must fit both u and s-u.
    for k, s in enumerate(gaps):
        options = []
        for day, y in rows:
            if all(inside(a, y[i+(i>k)]) for i, a in enumerate(gaps) if i!=k):
                low = max(40000, 3*y[k], 4*s-5*y[k+1])
                high = min(4*s-40000, 5*y[k], 4*s-3*y[k+1])
                if low<=high:
                    options.append((day, low, high))
        if closest(options, 2*s) is not None:
            return k
    return None


def test_bridges(joins, ref, book):
    results = defaultdict(list)
    counts = Counter()
    for a, b in joins:
        if len(a.times)!=4:
            continue
        def accepts(pause):
            return book(a.gaps+(pause,), 3).full>=2

        # Test each lower endpoint until two reference dates overlap.
        bounds = [(d, max(40000, 3*y[3]), min(4000000, 5*y[3])) for d, y in ref[5]
                  if all(inside(u, v) for u, v in zip(a.gaps, y))]
        counts['possible'] += any(len({d for d, lo, hi in bounds if lo<=s<=hi})>=2
                                  for _, s, _ in bounds)
        pause = b.start-a.times[-1]
        hit = accepts(pause)
        if hit:
            counts['hits'] += 1
            counts['delayed'] += pause>150000
            counts['both intact'] += all(book(r.gaps, 0).full>=2 for r in (a, b))
            print('tail', a.block[0], a.line, b.line, pause)
        choices = [(u, v) for u, v in joins if u!=a and a.block==u.block
                   and (a.role, b.role)==(u.role, v.role)]
        for label, pool in (
                ('all', choices),
                ('same B size', [(u,v) for u,v in choices if len(b.times)==len(v.times)]),
                ('same A size', [(u,v) for u,v in choices if len(a.times)==len(u.times)]),
                ('past', [(u,v) for u,v in choices if v.start<a.start])):
            if pool:
                expected = sum(accepts(v.start-u.times[-1]) for u, v in pool)/len(pool)
                results[label].append((a.group, hit, expected))
    print('tail totals', counts)
    for label, cells in results.items():
        print('pause', label, len(cells), len({d for d,h,p in cells}),
              sum(h for d,h,p in cells), sum(p for d,h,p in cells))


def audit(blocks, bad, ref, book, omit=(), names=None):
    joins = []
    prefixes = defaultdict(list)
    best, counts = [], Counter()
    shortest = 100
    scaled_null = []
    for key, rows in blocks.items():
        if key[0] in omit:
            continue
        clean = [r for r in rows if r not in bad]
        for a, b in pairwise(rows):
            if a in bad or b in bad or a.role==b.role:
                continue
            t = a.times+b.times
            if not 10000<=b.start-a.times[-1]<=10**6:
                continue
            joins.append((a, b))
            k = 5-len(a.times)
            if 1<=k<=len(b.times):
                head = a.gaps+(b.start-a.times[-1],)
                pool = [r for r in clean if r!=b and r.role==b.role and len(r.times)==len(b.times)]
                def completes(r):
                    return book(head+r.gaps[:k-1], len(a.gaps)).full>=2
                prefixes[k].append((a, b, completes(b), len(b.times)==k,
                                    [(r, completes(r)) for r in pool]))
            if len(t)>10:
                continue
            shortest = min(shortest, len(a.times), len(b.times))
            x = tuple(v-u for u, v in pairwise(t))
            cut = len(a.gaps)
            ident = (key[0], a.line, b.line)
            loss, bridge, scale = sensitivity(x, cut, ref[len(t)])
            best.append((loss, ident))
            hits = [book(r.gaps, 0).full>=2 for r in (a, b)]
            counts['both intact'] += all(hits)
            counts['A intact'] += hits[0]
            counts['B intact'] += hits[1]
            if bridge is not None or scale is not None:
                print('adjust', ident, x[cut], bridge, float(scale) if scale is not None else '-', hits)
            add = split(x, ref[len(t)+1]) if len(t)<10 else None
            edits = []
            for j in range(len(t)):
                if (len(a.times) if j<len(a.times) else len(b.times))<=2:
                    continue
                rest = t[:j]+t[j+1:]
                gaps = tuple(v-u for u, v in pairwise(rest))
                if book(gaps, 0).full>=2:
                    edits.append(j+1)
            if edits or add is not None:
                print('edit', ident, 'delete positions', edits, 'split gap', add,
                      (names[a.line], names[b.line]) if names else '-')
            counts['delete'] += bool(edits)
            counts['insert'] += add is not None
            donors = [r for r in clean if r!=b and r.role==b.role and len(r.times)==len(b.times)]
            if donors:
                hits = sum(book(x[:cut+1]+r.gaps, cut).scaled>=2 for r in donors)
                scaled_null.append((a.group, book(x, cut).scaled>=2, hits/len(donors)))
    test_bridges(joins, ref, book)
    for k, cases in prefixes.items():
        print('five', k, len(cases), sum(v[2] for v in cases), sum(v[3] for v in cases))
        for past in (False, True):
            keep = [(hit, [ok for r, ok in pool if not past or r.times[-1]<a.start])
                    for a, b, hit, end, pool in cases]
            print('five donors', past, sum(bool(ds) for h, ds in keep),
                  sum(h for h, ds in keep if ds), sum(sum(ds)/len(ds) for h, ds in keep if ds))
    print('challenge', len(best), shortest, min(best), counts)
    print('scaled donors', len(scaled_null), sum(v for d, v, p in scaled_null),
          sum(p for d, v, p in scaled_null))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    raw, blocks = run.dominica(root)
    ref = defaultdict(list)
    for d, g in raw:
        ref[len(g)+1].append((d, g))
    book = run.library(raw)
    with (root/'S19A/dswp-2014-2016-retagged-maor-2025.csv').open() as f:
        names = {i: r['guy_coda_type'] for i, r in enumerate(csv.DictReader(f), 2)}
    audit(blocks, run.screen(blocks)[0], ref, book, names=names)
    sheets, flags = run.worksheets(root)
    audit(sheets, run.screen(sheets, flags)[0], ref, book, run.may.DISPUTED)
