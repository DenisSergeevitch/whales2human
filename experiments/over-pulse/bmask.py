"""Restrict frozen proposals after scoring all views, without recalibration."""
import csv
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
METHODS = ('timing', 'pulse', 'count', 'gap')
CLASSES = ('single', 'sequential', 'overlapping')


def summarize(rows, role, day, kind):
    complete = [r for r in rows if r['complete']]
    common = [r for r in complete if set(METHODS) <= r['supported']]
    for method in METHODS:
        result = dict(role=role, day=day, kind=kind, method=method,
                      incomplete=len(rows)-len(complete),
                      unsupported_complete=sum(method not in r['supported'] for r in complete),
                      lost_to_other=sum(method in r['supported'] for r in complete)-len(common))
        for name, pool in [('all', rows), ('complete', complete), ('common', common)]:
            supported, issued, exact = (sum(method in r[field] for r in pool)
                                        for field in ('supported', 'issued', 'right'))
            result.update({name+'_'+k: v for k, v in dict(
                n=len(pool), supported=supported, refused=supported-issued,
                issued=issued, exact=exact, false=issued-exact,
                precision=f'{exact/issued:.6f}' if issued else '').items()})
        yield result


def main(path, folder=HERE):
    evaluate = runpy.run_path(str(folder/'blind.py'))['evaluate']
    data = [r for r in evaluate(path) if r['confirmed']]
    for r in data:
        assert r['right'] <= r['issued'] <= r['supported']
        assert not r['right'] or r['kind'] == 'overlapping'
        assert ('pulse' not in r['supported']) or r['complete']
    output = []
    for role, counts in [('dev', (216,12,56)), ('held', (217,30,13))]:
        rows = [r for r in data if r['role'] == role]
        assert tuple(sum(r['kind'] == k for r in rows) for k in CLASSES) == counts
        for day in ['all', *sorted({r['tag'][:-1] for r in rows})]:
            for kind in ('all', *CLASSES):
                group = [r for r in rows if day in ('all', r['tag'][:-1])
                         and kind in ('all', r['kind'])]
                output.extend(summarize(group, role, day, kind))
    with (HERE/'bmask.csv').open('w', newline='') as h:
        writer = csv.DictWriter(h, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
