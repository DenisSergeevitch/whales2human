"""Paired delay compatibility, with no change of queries across grids."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import numpy as np

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE.parent/'bearing-neighbors/check.py'))


def snapshots():
    def key(r):
        return tuple(r[k] for k in ('wave','date','file','seg_start','ref'))
    clicks = defaultdict(list)
    for r in m['table']('s09-3of4-pace-clicks.tsv'):
        if r['is_3of4']=='0' and all(r['tau_'+j+'_ms'] for j in 'ABCD'):
            clicks[key(r)].append(r)
    for r in m['table']('s09-3of4-pace-buoys.tsv'):
        order, b, ms = m['geometry'](r)
        selected = {}
        for c in clicks[key(r)]:
            t = float(c['t_abs_s'])
            rank = abs(t-float(r['t0_abs'])), t
            q = [Decimal(c['tau_'+j+'_ms']) for j in order]
            if rank[0] <= 1 and all(v.is_finite() for v in q):
                old = selected.get(c['tid'])
                if old is None or rank < old[0]:
                    selected[c['tid']] = rank, q
        if selected:
            x = [v for _,v in selected.values()]
            delays = np.array(x, dtype=float)
            yield r['date'], b, ms, [[u-v[0] for u in v] for v in x], delays-delays[:, :1]


def results():
    check = np.zeros((2,3), int)
    for day,b,ms,q,x in snapshots():
        for i,d in enumerate(x):
            for h in (1,2,3):
                distances = {j:abs(v[h]-q[i][h]) for j,v in enumerate(q) if j!=i}
                gap = min(distances.values(),default=None)
                rivals = [j for j,v in distances.items() if v==gap]
                original = None
                for grid in (0,1):
                    _, pred = m['surface'](b,d,h,ms,grid)
                    own = np.any(abs(pred-d[h])<=2.5)
                    shift = np.any(abs(pred-d[h]-30.)<=2.5)
                    check[grid] += [1,own,shift]
                    if not rivals:
                        continue
                    accepted = np.array([own,shift,*[np.any(abs(pred-x[j,h])<=2.5) for j in rivals]])
                    if grid:
                        assert (accepted >= original).all()
                    original = accepted
                    rival = accepted[2:].mean()
                    yield day, grid, ('below' if gap<30 else 'above' if gap>30 else 'equal'), [
                        1,len(pred)==0,len(rivals)>1,own,shift,rival,
                        shift*(1-rival),(1-shift)*rival]
    assert check.tolist()==[[924,858,254],[924,894,270]]


def main():
    grouped = defaultdict(list)
    for day, grid, gap, values in results():
        for scope in ('pooled',day,gap):
            grouped[grid,scope].append(values)
    with (HERE/'shift.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('grid scope queries empty tied own shifted rival shifted_only rival_only shifted_rate rival_rate'.split())
        for grid,name in enumerate(('nominal','expanded')):
            rates = []
            for (g,scope),rows in sorted(grouped.items()):
                if g!=grid:
                    continue
                totals = np.sum(rows,axis=0)
                assert np.isclose(totals[5]-totals[4],totals[7]-totals[6])
                rate = totals[4:6]/len(rows)
                out.writerow([name,scope,*map(int,totals[:5]),*map('{:.6f}'.format,totals[5:]),
                              *map('{:.6f}'.format,rate)])
                if scope[0].isdigit():
                    rates.append(rate)
            diff = np.diff(rates).ravel()
            omitted = (diff.sum()-diff)/(len(diff)-1)
            print(name,'equal-date shifted rival, omission difference range',
                  np.mean(rates,axis=0),min(omitted),max(omitted))


if __name__ == '__main__':
    main()
