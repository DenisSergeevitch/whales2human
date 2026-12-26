"""Independent check of followup.md. Run from the repository root with DIR.

Reuse only the independent readers, duplicate flags, neighbouring edges and
arc union from check.py. Build all completed waits directly from the B rows.
"""

import sys
from bisect import bisect_left, bisect_right
from itertools import pairwise
from operator import attrgetter, itemgetter
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import Q, early, edges, flag_views, group, may, union


def band(duration):
    return bisect_right([1, 2, 4, 8, 16], duration)


def completed(batch, is_may):
    """Include isolated waits and the last observed return in each chain."""
    flags = [(c.begin, c.end) for c in batch if c.flag]
    blocks = [(c.begin if is_may else c.end, c.end+7) for c in batch
              if not c.complete and (is_may or c.role == 0)]
    for x, y in pairwise(c for c in batch if c.role == 1):
        e, t = x.end, y.begin
        if not x.complete or y.flag or x.cluster != y.cluster or not 0 < t-e <= 60:
            continue
        if any(lo < t and hi >= e-60 for lo, hi in flags):
            continue
        if any(lo < t and hi >= e for lo, hi in blocks):
            continue
        yield x, y


def panel(root, is_may, screen):
    calls = list(may(root, 'may') if is_may else early(root))
    flag_views(calls)
    all_waits, focus = {}, []
    events = 0
    for batch in group(calls, attrgetter('unit')).values():
        batch.sort(key=attrgetter('begin'))
        pairs = list(edges(batch, is_may))  # also labels every call's cluster
        bounds = {k: (v[0].begin, max(c.end for c in v))
                  for k, v in group(batch, attrgetter('cluster')).items()}
        b = sorted(t for c in batch if c.role == 1 for t in c.times)
        a = [c for c in batch if c.role == 0]
        if screen:
            a = [c for c in a if all(bisect_left(b, t-Q(1, 1000)) ==
                                      bisect_right(b, t+Q(1, 1000)) for t in c.times)]
        times = [c.begin for c in a]

        def window(lo, hi):
            return a[bisect_right(times, lo):bisect_right(times, hi)]

        for x, y in completed(batch, is_may):
            events += 1
            e, t = x.end, y.begin
            length = t-e
            if length < 1:
                continue
            first, last = bounds[x.cluster]
            marks = window(e, t)
            hits = window(t-1, t)
            overlap = any(c.complete and c.end >= t for c in hits)
            unknown = not overlap and any(not c.complete for c in hits)
            done = bool(hits) and not overlap and not unknown
            cover = union([c.begin-e for c in marks], length, 1)
            assert len(marks) != 1 or cover == 1/length
            flags = [bool(window(t+j-1, t+j)) for j in (-2, -1, 0, 1)]
            all_waits[x] = dict(unit=x.unit, day=x.day, key=x, cell=band(length),
                                size=length, count=len(marks), H=bool(hits), C=float(cover),
                                R=float(bool(hits)-cover), any=bool(marks), overlap=overlap,
                                incomplete=unknown, finished=done,
                                prior=bool(window(e-6, e)) if first <= e-6 else None,
                                four=flags if length >= 3 and last >= t+1 else None)

        for (x, y, z), _, (first, last) in pairs:
            s, length = sorted((y.begin-x.end, z.begin-y.end))
            if length < 1 or length <= 2*s-1:
                continue
            begins_short = y.begin-x.end == s
            case = all_waits[y if begins_short else x]
            focus.append(dict(case, cell=(band(s), band(length), begins_short),
                              trim=x.end >= first+6 and z.begin <= last-6))
    assert (events, len(focus)) == ((248, 88) if is_may else (959, 245))
    return list(all_waits.values()), focus


KEYS = ('H', 'C', 'R', 'any', 'overlap', 'incomplete', 'finished')


def compare(label, left, right, fields=('cell',), detail=False, windows=False):
    a, b = [group(rows, itemgetter(*fields)) for rows in (left, right)]
    cells = sorted(a.keys() & b.keys())
    if not cells:
        print(label, 'no shared cells')
        return
    weights = [1/(1/len(a[k])+1/len(b[k])) for k in cells]

    def means(groups):
        if windows:
            return [fmean([fmean(x['four'][i] for x in groups[k]) for k in cells], weights)
                    for i in range(4)]
        return [fmean([fmean(x[name] for x in groups[k]) for k in cells], weights)
                for name in KEYS]

    u, v = means(a), means(b)
    diff = [x-y for x, y in zip(u, v)]
    assert windows or abs(diff[0]-sum(diff[4:])) < 1e-12
    sizes = [sum(len(g[k]) for k in cells) for g in (a, b)]
    print(label, *sizes, *(f'{x:+.7f}' for x in diff))
    if detail:
        for side, values in [(' left', u), (' right', v)]:
            print(side, *(f'{x:+.7f}' for x in values))
    return u, v


def compare_where(label, panels, predicate, **kw):
    return compare(label, *([x for x in p if predicate(x)] for p in panels), **kw)


def paired(left, right):
    panels = left, right
    u, v = compare('focus', *panels, detail=True)
    f, g = u[3], v[3]
    p, q = u[2]/f, v[2]/g
    print('R prevalence and conditional terms', f'{(f-g)*(p+q)/2:+.7f}', f'{(p-q)*(f+g)/2:+.7f}')
    for once in (False, True):
        sample = panels
        if once:
            sample = [list({x['key']: x for x in reversed(rows)}.values()) for rows in panels]
            compare('unique', *sample)
        stem = 'unique ' if once else ''
        compare_where(stem+'nonempty', sample, lambda x: x['any'])
        compare_where(stem+'one A', sample, lambda x: x['size'] >= 2 and x['count'] == 1)
    compare_where('trim', panels, lambda x: x['trim'])
    for rows in panels:
        windows = [x['four'] for x in rows if x['four'] is not None]
        print('four windows: n, hits oldest to latest', len(windows), *map(sum, zip(*windows)))
    for label, rows in [('May', right), *sorted(group(right, itemgetter('day')).items())]:
        compare_where(label+' four oldest to latest', (left, rows),
                      lambda x: x['four'] is not None, windows=True, detail=True)


def within(label, rows):
    compare(label+' long-short', [x for x in rows if x['size'] >= 4],
            [x for x in rows if x['size'] < 4], ('unit',))
    compare(label+' prior-none', [x for x in rows if x['prior'] is True],
            [x for x in rows if x['prior'] is False], ('unit', 'cell'))


def run(root):
    for screen in (False, True):
        print('screen', screen, 'left n, right n, differences', *KEYS)
        home, focus_home = panel(root, False, screen)
        later, focus_later = panel(root, True, screen)
        paired(focus_home, focus_later)
        days = group(later, itemgetter('day'))
        for label, rows in [('May', later), *sorted(days.items())]:
            compare(label, home, rows, detail=True)
            for cell in range(1, 6):
                compare_where(f'{label} bin {cell}', (home, rows), lambda x: x['cell'] == cell)
            for long in (False, True):
                compare_where(label+(' long' if long else ' short'), (home, rows),
                              lambda x: (x['size'] >= 4) == long, detail=True)
        for label, rows in [('early', home), ('May', later)]:
            print(label, 'all raw n and totals', len(rows), *(sum(x[k] for x in rows) for k in KEYS))
            within(label, rows)
            for day, sample in sorted(group(rows, itemgetter('day')).items()):
                within(day, sample)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
