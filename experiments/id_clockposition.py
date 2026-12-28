"""Post-result deletion-position sensitivity. Report no event times."""
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).parent
loss = runpy.run_path(str(here/'id_clockloss.py'))
old, api, stamps = loss['load'](Path(sys.argv[1]))


def directions(x, y):
    f = set(api.extended(old.windows(x,8),y))
    b = {(i,j) for j,i in api.extended(old.windows(y,8),x)}
    return f,b


def trial(i,x,y):
    lag,_,_,starts,copy = api.plant(old,x,y,352600+i)
    result = []
    for pos in range(1,7):
        keep = np.ones(copy.shape,bool)
        keep[:2,pos] = False
        alone = np.sort(copy[keep])
        mix = np.union1d(y,alone)
        score = api.score(old,x,mix)
        base,hit = api.recover(score,lag)
        row = [i,pos+1,base,hit]
        if hit:
            f,b = directions(x,mix)
            refs = set(zip(starts,np.searchsorted(mix,copy[:,0])))
            edge = score[-1][1]
            select = lambda pairs: {(a,c) for a,c in pairs if edge <= x[a]-mix[c] <= edge+2}
            winning = select(f|b)
            stripped = api.peak(set.union(*directions(x,alone)),x,alone)
            row += [len(select(f-b)),len(select(b-f)),len(select(b&f)),len(refs & winning),
                    len(winning-refs),stripped[0],int(stripped[0]>=3 and abs(stripped[1]-lag)<=2)]
        else:
            row += ['']*7
        result.append(row)
    return result


with ThreadPoolExecutor(max_workers=3) as pool:
    trials = [pool.submit(trial,*args) for args in loss['pairs'](old,stamps)]
    rows = [r for t in trials for r in t.result()]
with (here/'id-clockposition.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(('pair ordinal base recovered forward_only reverse_only both planted_starts '
                  'other_starts no_background_minutes no_background_recovered').split())
    out.writerows(rows)
for pos in range(2,8):
    print(pos, sum(r[3] for r in rows if r[1]==pos))
