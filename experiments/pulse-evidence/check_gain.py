"""Audit public paired gain experiments. No model calls."""
import csv
from itertools import product
from pathlib import Path
import runpy
import sys
from hashlib import sha256
import verify


def compare(left, right):
    for b, omit in product(verify.BATCH, '-XYZ'):
        for p in (*verify.PANELS, 'bare', 'single'):
            metric = 'C' if p == 'overlap' else 'W'
            for c in (*verify.CELLS, 'all') if p in verify.PANELS else ('all',):
                keys = [key for key, r in left.items() if r['batch'] == b and
                        r['panel'] == p and r['group'] != omit and (c == 'all' or r['cell'] == c)]
                match = [(left[k]['score'] == metric, right[k]['score'] == metric) for k in keys]
                yield [b, omit, c, p, metric, len(keys), *verify.paired(match)]


def crosscheck(folder, data, scores, changes):
    # Rebuild only the 13 applicable margins in the earlier public format.
    path = folder/'joint-blind/recount.py'
    assert sha256(path.read_bytes()).hexdigest() == '57e6bdfd416c8837a7384618047fa1f546951b8df1f3af2cbd513ed76a04b3cc'
    api = runpy.run_path(str(path))
    panels = api['AUDIO']
    for b in verify.BATCH:
        rows = []
        for p, cells in panels.items():
            for c, g in product(cells, 'XYZ'):
                sets = [[d[b, i, c, p]['score'] for i in range(36) if 'XYZ'[i//12] == g] for d in data]
                paired = list(zip(*sets, strict=True))
                counts = [s.count(k) for s in sets for k in 'CWMA']
                plus = sum(x == 'C' and y != 'C' for x, y in paired)
                minus = sum(y == 'C' and x != 'C' for x, y in paired)
                rows.append([p, c, g, *map(str, counts+[plus, minus])])
        assert len(rows) == 39
        table = api['check'](rows, panels)
        for p, c, omit, totals, absolute, lead in api['evaluate'](table, panels):
            key = [b, omit, c, p]
            for s, prefix in zip(scores, ('', 'ref_'), strict=True):
                r, = [r for r in s if r[:4] == key]
                assert r[5:9] == [totals[prefix+k] for k in 'cwma']
                if not prefix:
                    assert r[-1] == absolute
            if p == 'overlap':
                r, = [r for r in changes if r[:4] == key]
                assert r[-2:] == [totals['gain'], totals['loss']]
                assert lead == (r[-2] > r[-1])


def main(folder, prefix, models, batches):
    verify.BATCH = batches
    data = [verify.validate(m+'.csv') for m in models]
    assert data[0].keys() == data[1].keys()
    scores = [list(verify.tables(d)) for d in data]
    changes = list(compare(*data))
    crosscheck(folder, data, scores, changes)
    for name, title, rows in (
            ('scores', 'model batch omit cell panel n C W M A partial erased_slot_supported passed',
             ([m, *r] for m, s in zip(models, scores) for r in s)),
            ('pairs', 'model batch omit contrast n left right left_only right_only',
             ([m, *r] for m, d in zip(models, data) for r in verify.contrasts(d))),
            ('delta', 'batch omit cell panel metric n left right left_only right_only', changes)):
        with open(prefix+'_'+name+'.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(title.split())
            w.writerows(rows)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('verification requires assertions')
    main(Path(sys.argv[1]), 'gain', ('adaptive', 'baseline'), ('fixed', 'vary', 'drift'))
    main(Path(sys.argv[1]), 'local', ('slot', 'common'), ('fixed2', 'vary2', 'drift2'))
