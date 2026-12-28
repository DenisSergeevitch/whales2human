"""Rebuild both directions after removing entire flagged links."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent


def flags(links):
    vectors = {}
    for _, _, a, b, x, y in links:
        for i, v in ((a, x), (b, y)):
            assert vectors.setdefault(i, v) == v
    counts = Counter(vectors.values())
    ticks = sorted(t for v in vectors.values() for t in v)
    low, high = (ticks[(p*len(ticks)-1)//100] for p in (1, 99))

    def extreme(v):
        return min(v) < low or max(v) > high or max(v)-min(v) > 120

    for _, _, _, _, x, y in links:
        offsets = {a-b for a, b in zip(x, y)}
        repeat = counts[x] > 1 or counts[y] > 1
        mask = dict(identical=x == y, constant=len(offsets) == 1, duplicated=repeat,
                    exact=repeat or len(offsets) == 1, corresponding=0 in offsets,
                    within=min(len(set(x)), len(set(y))) < len(x),
                    extreme=extreme(x) or extreme(y))
        yield dict(mask, union=any(mask.values()))


def report(parent, links, days, screen):
    strata = defaultdict(list)
    kept = Counter(a[:-1] for a, *_ in links)
    queries, rivals = Counter(), Counter()
    distance = parent['distances']
    for a, b, _, _, x, y, options in parent['comparisons'](links):
        queries[a[:-1]] += 1
        rivals[a[:-1]] += len(options)
        own = distance(x, y)
        others = [distance(x, z) for _, _, z in options]
        strata[a, b].append(tuple(mean(Fraction(1+(u[c]>own[c])-(u[c]<own[c]), 2)
                                       for u in others) for c in (0, 3)))
    daily = defaultdict(list)
    for (a, b), scores in strata.items():
        daily[a[:-1]].append(tuple(map(mean, zip(*scores))))
    averages = {d: tuple(map(mean, zip(*scores))) for d, scores in daily.items()}
    for name, group in ([('all', days)] + [(d, [d]) for d in days]
                        + [('omit_'+d, sorted(set(days)-{d})) for d in days]):
        data = [averages[d] for d in group if d in averages]
        scores = [f'{float(mean(z)):.6f}' for z in zip(*data)] if data else ['', '']
        yield [screen, name, len(data), *(sum(c[d] for d in group)
                for c in (kept, queries, rivals)), *scores]


def main(path, folder=HERE):
    parent = runpy.run_path(str(folder/'trace.py'))
    links = parent['links'](path)
    masks = list(flags(links))
    days = sorted({r[0][:-1] for r in links})
    with (HERE/'exact-flags.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['date', 'links', *masks[0]])
        for d in ['all', *days]:
            ms = [m for r, m in zip(links, masks) if d in ('all', r[0][:-1])]
            writer.writerow([d, len(ms), *(sum(m[k] for m in ms) for k in ms[0])])
    with (HERE/'exact.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['screen', 'panel', 'days', 'links', 'queries', 'comparisons',
                         'centred', 'reversed'])
        for screen in ('none', 'exact', 'corresponding', 'within', 'extreme', 'union'):
            keep = [r for r, m in zip(links, masks) if not m.get(screen, False)]
            writer.writerows(report(parent, keep, days, screen))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
