"""Balance changing predictions within the same train pair and receiver."""
from collections import defaultdict
import csv
from pathlib import Path
import runpy
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
paired = runpy.run_path(str(HERE/'paired.py'))


def group(r):
    return r['night'], r['event'][:2], r['receiver']


def comparisons(pool, common):
    groups = defaultdict(list)
    for r in pool:
        if r['past'] is not None and (not common or r['future'] is not None):
            groups[group(r)].append(r)
    strata = defaultdict(list)
    for rows in groups.values():
        changing = len({r['past'] for r in rows}) == 2
        strata['changing' if changing else 'fixed' if len(rows)>1 else 'single'].extend(rows)
    for name in ('changing','fixed','single'):
        rows = strata[name]
        for omit in [None]+sorted({r['night'] for r in rows}):
            kept = [r for r in rows if r['night'] != omit]
            split = [r for r in kept if common and r['past'] != r['future']]
            summary = [name, omit or 'none', sum(r['night']!=omit for r in pool),
                       len(kept), len({r['event'] for r in kept}), len({group(r) for r in kept}),
                       len({r['night'] for r in kept}), len(split) if common else '',
                       sum(r['past']==r['hit'] for r in split) if common else '']
            for method in ('past','remote','future'):
                if not kept or (method=='future' and not common):
                    summary.extend(['',''])
                    continue
                sides = defaultdict(lambda: defaultdict(list))
                for r in kept:
                    sides[group(r)][r['past']].append(r[method]==r['hit'])
                nights = defaultdict(list)
                for (night,_,_), values in sides.items():
                    nights[night].append(mean(map(mean,values.values())))
                score = mean(map(mean,nights.values()))
                summary.extend([sum(r[method]==r['hit'] for r in kept), f'{score:.8f}'])
            yield summary


def main(helper):
    records = runpy.run_path(str(helper))['records']
    blocked = {r['minute']//600 for r in records()}
    rows = [r for r in records(detail=True,close_only=True) if r['n']==1]
    for r in rows:
        assert r['arm']=='C'
        for method,sign in [('past',-1),('future',1)]:
            r[method] = paired['check'](r,sign)
            assert r[method] == paired['history']['choose'](r,sign)
    with (HERE/'flip.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('panel support stratum omitted singletons decisions events groups nights '
                      'disagree earlier_wins past_correct past_mean remote_correct remote_mean '
                      'future_correct future_mean').split())
        for panel in ('all','disjoint'):
            pool = [r for r in rows if panel=='all' or r['minute']//600 not in blocked]
            for common in (False,True):
                for summary in comparisons(pool,common):
                    out.writerow([panel, 'both' if common else 'earlier', *summary])


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'main.py')
