"""Bounds with impossible knowledge of test outcomes. Run after forecast.py."""
from collections import defaultdict
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import sqrt
from pathlib import Path
from statistics import fmean
import sys


spec = spec_from_file_location('forecast',Path(__file__).with_name('forecast.py'))
f = module_from_spec(spec)
spec.loader.exec_module(f)


def best(rows):
    """rows is a list of (Y,Z) pairs from one date."""
    ey = fmean(y for y,z in rows)
    ez = fmean(z for y,z in rows)
    pairs = [(y-ey,z-ez) for y,z in rows]
    a = fmean(z*z for y,z in pairs)
    if all(z==rows[0][1] for y,z in rows):
        a = 0.
    g = fmean(y*z for y,z in pairs) if a else 0.
    c = fmean(y*y for y,z in pairs)
    return ey-ez,a,g,c


def cost(b,t):
    _,a,g,c = t
    return (a*b-2*g)*b+c


def floor_at(minimum,t):
    _,a,g,c = t
    return cost(max(minimum,g/a),t) if a else c


def average(values):
    return fmean(fmean(v) for v in values.values())


def analyse(calls,omit=None):
    rows = [r for r in calls if r.day[:4]!=omit]
    stats = f.splitting(f.complete(rows))
    dates = defaultdict(list)
    offsets = {}
    years = sorted({c.day[:4] for c in rows})
    for year in years:
        history = [r for r in rows if r.day[:4]<year]
        rules = f.fit(stats,year,None)
        weights = f.learn_continuation(history,rules)
        if weights is None:
            continue
        offsets[year] = weights[0]
        for r in rows:
            if r.day[:4]!=year or len(r.logs)<4 or None in r.logs[:4]:
                continue
            _,p,q,r4 = r.logs[:4]
            dates[r.day].append((r4-q,q-p))
    terms = defaultdict(list)
    first,year_best,day_best,last = (defaultdict(list) for _ in range(4))
    for day,values in dates.items():
        y = day[:4]
        terms[y].append(best(values))
        first[y].append(fmean((v-z-offsets[y])**2 for v,z in values))
        last[y].append(fmean(v*v for v,z in values))
        day_best[y].append(cost(1.,terms[y][-1]))
    for y,days in terms.items():
        mu = fmean(t[0] for t in days)
        year_best[y] = [cost(1.,t)+(t[0]-mu)**2 for t in days]
        assert abs(fmean(first[y])-fmean(year_best[y])-(offsets[y]-mu)**2)<1e-12
        assert abs(fmean(first[y])-fmean(day_best[y])
                   -fmean((t[0]-offsets[y])**2 for t in days))<1e-12
    ref = average(last)
    date_bound,annual_bound = map(average,[day_best,year_best])
    if omit:
        return annual_bound-ref,date_bound-ref

    print('graded / date units / years / singleton date units',
          sum(map(len,dates.values())),len(dates),len(terms),
          sum(len(v)==1 for v in dates.values()))
    print('last / E / year-opt / date-opt / E minus date-opt',
          ' '.join('%.9f'%v for v in (ref,average(first),annual_bound,date_bound,
                                    average(first)-date_bound)))
    a,g,c = [average({y:[v[i] for v in days] for y,days in terms.items()})
             for i in [1,2,3]]
    assert a>0 and c<=ref+1e-12
    w = sqrt(max(0.,g*g+a*(ref-c)))
    print('A G C: %.12f %.12f %.12f'%(a,g,c))
    print('common b interval: %.9f %.9f'%((g-w)/a,(g+w)/a))

    def optimum(limit):
        return average({y:[floor_at(limit,t) for t in days] for y,days in terms.items()})

    print('free date slopes at least 1, plus free date offsets: %.9f'%optimum(1.))
    if optimum(1.)<=ref:
        print('minimum slope 1 permits tie or better')
    else:
        lo,hi = 0.,1.
        for _ in range(30):
            mid = (lo+hi)/2
            if optimum(mid)<=ref:
                lo = mid
            else:
                hi = mid
        assert optimum(lo)<=ref<optimum(hi)
        print('largest admissible minimum slope in [0,1]: %.10f to %.10f'%(lo,hi))


def main():
    paths = dict(zip(f.DIGESTS,map(Path,sys.argv[1:]),strict=True))
    for k,path in paths.items():
        assert sha256(path.read_bytes()).hexdigest()==f.DIGESTS[k]
    copies = {int(r['click_twice']) if r['click_twice'] else max(int(r['line']),int(r['other_line']))
              for i,r in f.csv_rows(paths['pairs']) if r['table']=='DominicaCodas'}
    for key in ('S02','S782M','S01'):
        calls = f.load(key,paths[key],copies)
        analyse(calls)
        omitted = [analyse(calls,y) for y in sorted({r.day[:4] for r in calls})]
        for tag,deltas in zip(('year','date'),zip(*omitted)):
            print(tag,'b=1 oracle minus last after year omissions, range and losses',
                  '%.9f %.9f'%(min(deltas),max(deltas)),sum(x>0 for x in deltas),'of',len(deltas))


if __name__=='__main__':
    main()
