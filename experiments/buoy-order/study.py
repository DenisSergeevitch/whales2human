"""Aggregate four-buoy causal exclusions. No station or source positions written."""
from collections import Counter
import sys
from directions import SETTINGS,evaluate
from reading import records
from artificial import examples
from independent import verify, measurements
from assignment import concentration as split_by_group, followup


def summary(data,key,keep=(0,1,2,3)):
    count = Counter()
    accepted = set()
    for i,(p,stations,motion,arrivals,fit,_) in enumerate(data):
        result,strict = evaluate(stations,motion,arrivals,SETTINGS[key],keep)
        verify(stations,motion,arrivals,SETTINGS[key],keep,result,strict)
        fit_ok = fit is not None
        count['pairs'] += 1
        count['fit'] += int(fit_ok)
        count['strict'] += int(strict)
        count['strict_fit'] += int(strict and fit_ok)
        measured = measurements(stations,motion,SETTINGS[key])
        lags = [measured(arrivals[1][j]-arrivals[0][j],j,j) for j in keep]
        if any(lo>0 for lo,_ in lags) and any(hi<0 for _,hi in lags):
            count['opposite_before_consistency_check'] += 1
        if key not in ('slow','fast') and fit_ok:
            for j in (0,1):
                assert not fit[j] or result[j]=='open'
            assert 'inconsistent' not in result
        for direction,name in enumerate(('forward','reverse')):
            label = result[direction].split('-')[0]
            count[name+'_'+label] += 1
            if fit_ok and key=='direct' and len(keep)==4:
                count['fit_'+name+'_'+label] += 1
        if result==('order','order'):
            count['opposite'] += 1
        if all(x!='open' and x!='inconsistent' for x in result):
            count['both'] += 1
        if strict and result[0].startswith('direction'):
            count['strict_geometry'] += 1
            if fit_ok:
                accepted.add(i)
    print(key,'receivers',len(keep),dict(sorted(count.items())),'strict geometry with baseline fit',len(accepted))
    return accepted


def concentration(data,accepted):
    by_day,by_track = Counter(),Counter()
    for i in accepted:
        p = data[i][0]
        by_day[p.group[2]] += 1
        by_track[(p.group,tuple(sorted(p.tracks)))] += 1
    dates = {p.group[2] for p,*_ in data}
    groups = {(p.group,tuple(sorted(p.tracks))) for p,*_ in data}
    print('Dates and track groups, all pairs',len(dates),len(groups))
    print('Primary counts across six dates in decreasing order',
          sorted((by_day[d] for d in dates),reverse=True))
    print('Dates, groups, largest group in primary hits',len(by_day),len(by_track),
          max(by_track.values(),default=0))
    left = [len(accepted)-by_day[k] for k in dates]
    print('Primary hits after dropping one represented date',min(left),max(left))
    used = set()
    separated = []
    for i,(p,*_) in enumerate(data):
        keys = {(p.group[0],x) for x in p.lines}
        if not used & keys:
            used.update(keys)
            separated.append(i)
    print('Non-reused rows, pairs and hits',len(separated),len(accepted.intersection(separated)))
    same = {i for i,(p,*_) in enumerate(data) if p.tracks[0]==p.tracks[1]}
    print('Same track, pairs and hits',len(same),len(accepted & same))
    print('Explicit baseline fits with possible causal ordering',
          sum(bool(fit and any(fit)) for *_,fit,_ in data))


def main(old,tracks):
    examples()
    data = list(records(old,tracks))
    if not data:
        raise SystemExit('Supply the navigation files or their packed arrays')
    population = summary(data,'direct')
    concentration(data,population)
    for key in SETTINGS:
        if key!='direct':
            print('  retained primary hits',len(population & summary(data,key)))
    stable = population.copy()
    for excluded in range(4):
        receivers = tuple(i for i in range(4) if i!=excluded)
        stable &= summary(data,'direct',receivers)
    print('Primary hits surviving all receiver deletions',len(stable))
    print('  dates, groups, largest group, deletion range',*split_by_group(data,stable))
    followup(data,population)


if __name__=='__main__':
    main(*sys.argv[1:])
