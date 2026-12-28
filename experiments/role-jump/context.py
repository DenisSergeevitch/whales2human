"""Refit the frozen models after masking pairs, never reconnecting rows."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def masks(r, c, dates, y):
    m = runpy.run_path(str(HERE.parent/'tempo-merge/run.py'))
    read = m['read']
    roles = read(r, m['R'])
    roster = m['roster'](roles, read(c, m['C']),
                         read(HERE.parents[1]/'tools/coda-pairs.csv', m['PAIRS']))
    flags = []
    for (date, _, _, n), events in roster:
        for a,b in zip(events,events[1:]):
            i = len(flags)
            assert date.isoformat() == dates[i] and int(a.role != b.role) == y[i]
            first, second = roles[a.rline], roles[b.rline]
            same = all(first[k].upper() not in m['MISSING'] and first[k] == second[k]
                       for k in ('REC','Bout'))
            duration = sum(Decimal(first[f'ICI{j}']) for j in range(1,n))
            flags.append((same, b.time-a.time <= 10, b.time-a.time >= duration))
    assert len(flags) == len(y) == 1569
    same, close, clear = np.array(flags).T
    return dict(all=np.ones(len(y),bool), same=same, close=close, clear=clear,
                same_close=same & close, strict=same & close & clear)


def main(r,c,folder=HERE):
    model = runpy.run_path(str(folder/'model.py'))
    x,y,dates,units = model['load'](r,c)
    summary, coverage = [], []
    for name, mask in masks(r,c,dates,y).items():
        for d in sorted(set(dates)):
            selected = mask & (dates == d)
            coverage.append([name,d,units[dates == d][0],int(selected.sum()),
                             int(y[selected].sum())])
        z,t,d,u = (v[mask] for v in (x,y,dates,units))
        keys = sorted(set(u))
        row = [name,len(z),int(t.sum()),len(set(d)),len(keys),
               sum(len(set(t[u==k]))==2 for k in keys)]
        if len(keys) >= 2 and all(len(set(t[u!=k]))==2 for k in keys):
            base, shape = (np.array(model['score'](v,t,d,u)) for v in (z[:,:5],z))
            gain = base-shape
            assert np.isfinite(gain).all() and len(gain) == len(keys)
            omit = (gain.sum()-gain)/(len(keys)-1)
            row += [int(sum(gain>0)), *(f'{value:.8f}' for value in
                    (base.mean(),shape.mean(),gain.mean(),omit.min(),omit.max()))]
        else:
            row += ['']*6
        summary.append(row)
    for path,fields,rows in [
            ('context.csv','subset pairs switches dates units mixed_units positive baseline shape gain omit_min omit_max',summary),
            ('context-days.csv','subset date unit pairs switches',coverage)]:
        with (HERE/path).open('w',newline='') as h:
            writer = csv.writer(h,lineterminator='\n')
            writer.writerow(fields.split())
            writer.writerows(rows)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
