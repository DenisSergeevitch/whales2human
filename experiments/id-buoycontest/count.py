"""Recount all competing tracks with a fixed hidden receiver."""
from collections import defaultdict
from pathlib import Path
from runpy import run_path
import numpy as np

M = run_path(str(Path(__file__).resolve().parents[1]/'bearing-neighbors/check.py'))


def key(r):
    return r['wave'],r['date'],r['file'],r['seg_start'],r['ref']


def snapshots():
    tracks = defaultdict(lambda:defaultdict(list))
    for row in M['table']('s09-3of4-pace-clicks.tsv'):
        if row['is_3of4']=='0' and all(row[f'tau_{k}_ms'] for k in 'ABCD'):
            tracks[key(row)][row['tid']].append(row)
    marks = total = 0
    for snap in M['table']('s09-3of4-pace-buoys.tsv'):
        total += 1
        order,b,ms = M['geometry'](snap)
        chosen = []
        for items in tracks[key(snap)].values():
            options = []
            for row in items:
                x = np.array([float(row[f'tau_{k}_ms']) for k in order])
                t = float(row['t_abs_s'])
                distance = abs(float(snap['t0_abs'])-t)
                if np.isfinite(x).all() and distance<=1:
                    options.append((distance,t,x-x[0]))
            if options:
                chosen.append(min(options,key=lambda item:item[:2])[2])
        marks += len(chosen)
        if len(chosen)>=2:
            yield snap['date'],b,ms,np.array(chosen)
    assert (total,marks)==(140,308)


def counts(mask,i):
    rivals = int(mask.sum())-int(mask[i])
    return [mask[i] and not rivals,not mask[i] and rivals==1,mask.sum()!=1,rivals>0,rivals==1]


def run():
    totals = defaultdict(list)
    for date,b,ms,delays in snapshots():
        for h in range(1,4):
            keep = [k for k in range(4) if k!=h]
            extra = np.array([2.5,3.,3.])
            radius = np.linalg.norm(b[keep]-b[h],axis=1)*ms+extra
            offers = delays[:,h]
            for i,query in enumerate(delays):
                observed = query[keep]
                limits = (offers>=max(observed-radius)) & (offers<=min(observed+radius))
                _,pred = M['surface'](b,query,h,ms,True)
                fit = np.any(abs(offers[:,None]-pred)<=2.5,axis=1)
                totals[date].append([counts(fit,i),counts(limits,i)])
    print('scope rule queries correct wrong abstain rival removed')
    rates = []
    for day,rows in [*sorted(totals.items()),('pooled',sum(totals.values(),[]))]:
        sums = np.array(rows,dtype=int).sum(axis=0)
        assert np.all(sums[:,:3].sum(axis=1)==len(rows))
        for name,c in zip(('surface','bounds'),sums):
            print(day,name,len(rows),*c)
        if day!='pooled':
            rates.append(sums/len(rows))
    print('equal-date rates in the same column order')
    for name,row in zip(('surface','bounds'),np.mean(rates,axis=0)):
        print(name,*(f'{v:.9f}' for v in row))
    gain = [s[0,0]-s[1,0] for s in rates]
    omit = [(sum(gain)-v)/(len(gain)-1) for v in gain]
    print('gain min_omit max_omit',np.mean(gain),min(omit),max(omit))


if __name__ == '__main__':
    run()
