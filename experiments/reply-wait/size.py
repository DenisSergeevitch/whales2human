"""Check sensitivity to simulated panel size. See size-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_wide import compare
from replay import near, qual, rd, read
from wide import TARGET, bounds, joint, library, ratios, shared, simulate


def recorded(tags):
    for which, rows in [('raw', tags), ('cut', {k: near(t) for k, t in tags.items()})]:
        keep = qual(rows)
        pairs = [sum(sum(rd.classify(t)[d]) for t in rows.values()
                     if t and t[0]['date'] in keep) for d in 'WN']
        print('tags', which, 'dates', len(keep), 'pairs W N', *pairs, 'total', sum(pairs))


def report(tags, margin, seed, blocks, panels):
    close, raw, cut, n, overlaps, days = simulate(tags, margin, seed, blocks, panels)
    print('own overlaps %d/%d' % (overlaps, n))
    assert margin < 1.6 or overlaps == 0
    cols = [close]
    for label, results, ndays in zip(['raw', 'cut'], [raw, cut], days):
        counts, log_ok, passes = zip(*results)
        pairs = np.array(counts)[:, 0].sum(axis=1)
        print('%s dates mean %.3f [%d, %d], pairs mean %.2f [%d, %d]' %
              (label, np.mean(ndays), *bounds(np.array(ndays)), pairs.mean(), *bounds(pairs)))
        print(' pooled W %.4f N %.4f, log %d A %d/%d' %
              (*ratios(np.sum(counts, axis=0)), sum(log_ok), sum(passes), panels))
        cols.extend(ratios(np.array(counts)).T)
    for label, val, obs in zip(['close', 'raw W', 'raw N', 'cut W', 'cut N'], cols, TARGET):
        lo, hi = bounds(np.array(val))
        print('%5s %.4f to %.4f, observed %.4f %s' %
              (label, lo, hi, obs, 'in' if lo <= obs <= hi else 'out'))
    print('cut N at least observed %d/%d' % ((cols[-1] >= TARGET[-1]).sum(), panels))
    joint(np.column_stack(cols))


if __name__ == '__main__':
    tags = read(sys.argv[1])[0]
    recorded(tags)
    for blocks, panels, root in [(4, 200, 124800), (11, 200, 124800), (11, 1000, 124811)]:
        print('blocks per date', blocks, 'panels', panels, 'seed', root)
        for margin, seed in zip((.5, 1.6), np.random.SeedSequence(root).spawn(2)):
            if blocks == 11 and panels == 200:
                generator = np.random.default_rng(np.random.SeedSequence(root).spawn(2)[
                    int(margin == 1.6)].spawn(3)[0])
                x = shared(library(tags, margin), generator, 50*blocks)
                for filtered in (False, True):
                    compare(x[x[:, 0] < 10*blocks], filtered, blocks)
            report(tags, margin, seed, blocks, panels)
