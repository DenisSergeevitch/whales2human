"""Paired absolute pulse errors using the same eligible histories and test slots."""
import csv
from pathlib import Path
import runpy
from statistics import median, mean
import sys


def predict(history, x):
    pairs = sorted(history)
    cuts = []
    for k in range(3, len(pairs)-2):
        if pairs[k-1][0] == pairs[k][0]:
            continue
        parts = (pairs[:k], pairs[k:])
        centers = [median(a for a, _ in p) for p in parts]
        loss = sum(abs(a-c) for p, c in zip(parts, centers) for a, _ in p)
        cuts.append((loss, k, centers))
    _, k, centers = min(cuts)
    high = x > mean(centers)
    chosen = pairs[k:] if high else pairs[:k]
    return median(b for _, b in chosen), x+median(b-a for a, b in pairs), int(high)


def collect(driver, root):
    groups = []
    models = driver['models']
    for gid, day, raw, bout in driver['groups'](root):
        group = dict(gid=gid, day=day, raw=raw, unique=len(bout), scores=[])
        groups.append(group)
        if len(bout) < 10:
            continue
        eligible = models['evaluate'](bout)[1]
        flags = driver['score'](bout)
        for flag, (row, test, fits, n) in zip(flags, eligible, strict=True):
            history = [r.values() for r in bout if r.values() is not None
                       and all(a < b for a, b in zip(r.end, row.start))]
            assert len(history) == n
            record = dict(stable=flag['a2'] and flag['b2'])
            for side, name in enumerate(('a','b')):
                x, y = test[side], test[1-side]
                pred, offset, high = predict([(v[side], v[1-side]) for v in history], x)
                ref = models['predict'](fits[side], x)[0]
                assert (pred, offset, high) == (ref[1], ref[4], flag[name])
                record[name] = (abs(pred-y), abs(offset-y))
            assert record['a'][1] == record['b'][1]
            group['scores'].append(record)
    return groups


def summarize(scope, day, gid, groups):
    for panel in ('all','stable'):
        rows = [r for g in groups for r in g['scores'] if panel == 'all' or r['stable']]
        used = sum(any(panel == 'all' or r['stable'] for r in g['scores']) for g in groups)
        for name in 'ab':
            errors = [r[name] for r in rows]
            def avg(values):
                return f'{mean(values):.6f}' if errors else ''
            yield dict(scope=scope, day=day, group=gid, panel=panel, predictor=name,
                       groups=len(groups), contributing=used, raw=sum(g['raw'] for g in groups),
                       unique=sum(g['unique'] for g in groups), n=len(rows),
                       two=avg(x for x, y in errors), offset=avg(y for x, y in errors),
                       gain=avg(y-x for x, y in errors), wins=sum(x < y for x,y in errors),
                       ties=sum(x == y for x,y in errors), losses=sum(x > y for x,y in errors))


def aggregate(groups):
    for g in groups:
        yield from summarize('group', g['day'], g['gid'], [g])
    for day in ['all', *sorted({g['day'] for g in groups})]:
        data = [g for g in groups if day == 'all' or g['day'] == day]
        yield from summarize('total', day, '', data)
        for g in data:
            if g['scores']:
                yield from summarize('omit', day, g['gid'], [r for r in data if r is not g])


if __name__ == '__main__':
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('id_ranktransfer.py')
    rows = list(aggregate(collect(runpy.run_path(str(driver)), Path(sys.argv[1]))))
    with Path(__file__).with_name('id-rankoffset.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
