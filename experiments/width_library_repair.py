"""T-743 correction. Preserve old scripts and enforce the promised 2005-2012 library."""
import argparse
from datetime import datetime
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.spatial import cKDTree


NAMES = ['shape24', 'fixed', 'shape12', 'shape48', 'tempo24', 'shuffled']


def summarize(label, day, err, radii, keep, detail):
    scores, coverage = [], []
    for t in np.unique(day[keep]):
        take = (day == t) & keep
        d = err[take]
        w = radii[:, take]
        loss = lambda r: 2*r + 10*np.maximum(d-r, 0)
        scores.append(np.r_[loss(w).mean(1), loss(w[0, :, None]).mean()])
        coverage.append((d <= w).mean(1))
        if detail:
            print(label, 'day', t, len(d), 'scores', *np.round(scores[-1], 7),
                  'coverage', *np.round(coverage[-1], 6))
    if not scores:
        print(label, 'no rows')
        return
    scores = np.array(scores)
    print(label, 'N, days', keep.sum(), len(scores), 'means', *scores.mean(0))
    print(label, 'coverage', *np.mean(coverage, 0))
    print(label, 'pooled', *(err[keep] <= radii[:, keep]).mean(1))
    print(label, 'misses', *(err[keep] > radii[:, keep]).sum(1))
    if len(scores) == 1:
        return
    draw = np.random.default_rng(3351 if label.startswith('S19A') else 743).integers(len(scores), size=(10000, len(scores)))
    for a, b in [(1, 0), (5, 0), (4, 0), (1, 2), (1, 3)]:
        gain = scores[:, a]-scores[:, b]
        omit = (gain.sum()-gain)/(len(gain)-1)
        ci = np.quantile(np.mean(gain[draw], axis=1), [.025, .975])
        print(label, NAMES[a], 'minus', NAMES[b], 'mean wins omissions CI',
              gain.mean(), sum(gain > 0), omit.min(), omit.max(), *ci)


def day(s):
    s = s.replace('-','/').replace('מרץ','03').replace('מאי','05')
    return datetime.strptime(s,'%d/%m/%Y').date().isoformat()


def run(d,w,detail,where):
    local = run_path(str(where/'width-library.py'))
    trans = run_path(str(where/'width_library_transfer.py'))
    old_full,new = local['inputs'](d)
    cat = dict(local['read'](d,local['HISTORY']))
    tags = dict(local['read'](d,local['EVAL']))
    ids = lambda seq: {x['codaNUM2018'] for x in seq}
    days = lambda seq: {day(x['Date']) for x in seq}
    tag_ids,tag_days = ids(tags.values()),days(tags.values())
    def audit(name,library):
        orig = {cat[i]['codaNUM2018']: (s,g) for s,i,g in library}
        known = {tuple(g) for t,i,g in library}
        overlap = [(orig[tags[i]['codaNUM2018']],(day(tags[i]['Date']),g)) for t,i,g in new
                   if tags[i]['codaNUM2018'] in orig]
        print(name,'library eligible n, days',len(library),len({t for t,i,g in library}))
        print(name,'S19A eligible ID matches, also date and 4 gaps, 4 gaps alone',
              len(overlap),sum(a==b for a,b in overlap),sum(tuple(g) in known for t,i,g in new))
    print('calendar dates in original S01',len(days(cat.values())))
    print('whole releases overlap IDs and dates',len(ids(cat.values())&tag_ids),len(days(cat.values())&tag_days))
    full = [(day(t),i,g) for t,i,g in old_full]
    audit('uncorrected',full)
    old = [(t,i,g) for t,i,g in full if '2005'<=t[:4]<='2012']
    assert {t for t,i,g in old}.isdisjoint(tag_days)
    assert ids(cat[i] for t,i,g in old).isdisjoint(tag_ids)
    audit('corrected',old)
    print('calendar dates kept',min(t for t,i,g in old),max(t for t,i,g in old))
    x = trans['opening'](old)
    dates = np.array([r[0] for r in old])
    held = []
    for t in np.unique(dates):
        held.extend(cKDTree(x[dates!=t]).query(x[dates==t])[0])
    maximum = np.quantile(held,.95)
    fixed = local['pooled'](old)
    print('historical cutoff, fixed full width', maximum,2*fixed)
    print('columns', *trans['NAMES'])
    for name in ['S19A','S02','S03']:
        cases = new if name=='S19A' else trans['external'](w,name)
        distance = cKDTree(x).query(trans['opening'](cases))[0]
        valid = distance<=maximum
        print(name,'out of range',sum(~valid),'of',len(valid))
        sample = local['neighbors'](old,cases,24)
        center = np.median(sample,axis=1)
        widths = np.array([local['radius'](sample),np.full(len(center),fixed)] +
                          [local['radius'](local['neighbors'](old,cases,n,tempo))
                           for n,tempo in [(12,False),(48,False),(24,True)]])
        y = np.log(np.asarray([row[2][3] for row in cases],float))
        residual = abs(y-center)
        day_id = np.array([t for t,_,_ in cases])
        summarize(name,day_id,residual,widths,np.ones(len(cases),bool),detail)
        summarize(name+' in-range',day_id,residual,widths,valid,False)
        if detail:
            for label,rad in zip(trans['NAMES'],widths):
                for i in np.flatnonzero(residual>rad):
                    print(name,label,'miss, data row, actual lo hi s',cases[i][1],
                          *np.exp([y[i],center[i]-rad[i],center[i]+rad[i]]))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('history',type=Path)
    p.add_argument('other',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    run(args.history,args.other,args.details,Path(__file__).parent)
