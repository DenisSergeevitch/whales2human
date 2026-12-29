"""Separate recount from log profiles, interpolation and direct losses."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from math import log, sqrt
from statistics import fmean
from pathlib import Path
import csv
import sys
from importlib.util import module_from_spec,spec_from_file_location


spec = spec_from_file_location('screens',Path(__file__).with_name('screens.py'))
quality = module_from_spec(spec)
spec.loader.exec_module(quality)


def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)


def parse(tag,path,pairs):
    # Independent grid check using nanoseconds on the ledger's window.
    omit_dates = set()
    if tag=='S02':
        for r in read(path):
            label = r['date'].strip()
            if len(label)!=10 or label[:4]!=r['year'].strip():
                continue
            if quality.first_month<=label[:7]<=quality.last_month:
                gaps = [int(Decimal(v)*10**9) for k,v in r.items()
                        if k.startswith('ICI') and v.strip() and v.strip() not in ('NA','#N/A')]
                if all(min(z%5000000,(-z)%5000000)<51000 for z in gaps if z>0):
                    omit_dates.add(label)
        assert len(omit_dates)==21
    d_drop = set()
    for r in read(pairs):
        if r['table']=='DominicaCodas':
            a,b = int(r['line']),int(r['other_line'])
            d_drop.add(int(r['click_twice'] or sorted([a,b])[1]))
    for i,r in enumerate(read(path),2):
        if tag=='S02':
            raw = r['date'].strip()
            if raw in omit_dates:
                continue
            try:
                d = date.fromisoformat(raw)
            except ValueError:
                continue
            if d.year!=int(r['year']):
                continue
        if tag=='S782M':
            if int(r['codanum']) in quality.repeats or r['codacontam'].strip().casefold()!='clean':
                continue
            d = date(int(r['year']),int(r['month']),int(r['day']))
        if tag=='S01':
            if i in d_drop:
                continue
            d = date(*reversed(list(map(int,r['Date'].strip().replace('-','/').split('/')))))
            if d.isoformat()==quality.excluded:
                continue
            if d.isoformat()==quality.later:
                d=date.fromisoformat(quality.earlier)
        k = float(r.get('nclicks',r.get('nClicks')))
        assert k==int(k)
        durations = [Decimal(r.get('ICI'+str(pos),'0'))*10**9 for pos in range(1,int(k))]
        assert all(t==int(t) for t in durations)
        t = tuple(map(int,durations))
        x = tuple(log(v/1e9) if v>=15000000 else None for v in t)
        yield d,t,x


def cross_year(rows):
    # Joint bins for the first two durations, then exact nanoseconds.
    pool = defaultdict(list)
    flagged = set()
    tol = 2000000
    for i,(d,t,x) in enumerate(rows):
        if len(x)>9 or len(x)<3 or None in x:
            continue
        p,q = t[0]//tol,t[1]//tol
        for a in range(p-1,p+2):
            for b in range(q-1,q+2):
                for j in pool.get((len(t),a,b),()):
                    old,z,_ = rows[j]
                    if old.year!=d.year and max(abs(v-w) for v,w in zip(t,z))<=tol:
                        flagged.update([i,j])
        pool[len(t),p,q].append(i)
    print('different-year screen',len(flagged))
    return [r for i,r in enumerate(rows) if i not in flagged]


def center(values):
    return [fmean(c) for c in zip(*values)]


def weighted(pairs):
    # One row contribution times its exact fraction of overall mass.
    days = Counter(d for d,v in pairs)
    years = Counter(d.year for d in days)
    def weight(d):
        return 1/(days[d]*years[d.year]*len(years))
    return [sum(weight(d)*v[i] for d,v in pairs) for i in range(len(pairs[0][1]))]


def interpolate(x):
    k = len(x)
    return [x[0]]+[(j*x[j-1]+(k-j)*x[j])/k for j in range(1,k)]+[x[-1]]


def diff(x):
    return [a+c-b-b for a,b,c in zip(x,x[1:],x[2:])]


def build(past):
    series = defaultdict(list)
    for d,t,x in past:
        if 3<=len(x)<=8 and None not in x:
            series[len(x)].append((d,x))
    profiles = {k:weighted(v) for k,v in series.items()
                if len(v)>=10 and len(set(d for d,_ in v))>=3}
    preds = {}
    for m in range(5,10):
        if not (m-1 in profiles and m-2 in profiles):
            continue
        x,y = profiles[m-1],profiles[m-2]
        short = diff(y)
        left,right = diff(x)[1:],diff(x)[:-1]
        one = diff(interpolate(x))[1:-1]
        two = diff(interpolate(interpolate(y)))[1:-1]
        preds[m] = [(a+b-c,a,b,0,r,2*r-s) for a,b,c,r,s in zip(left,right,short,one,two,strict=True)]
    return preds


def parameters(past,f):
    mixes = []
    overlap = False
    for d,t,x in past:
        if len(x)>=4 and None not in x[:4]:
            observed = diff(x[1:4])[0]
            m = len(x)
            overlap |= m in f
            forecast = f[m][0] if m in f else (observed,)*6
            mixes.append((d,(*forecast,observed)))
    if overlap and len(mixes)>=10 and len({d for d,v in mixes})>=3:
        return weighted(mixes)


def predict(rows,model):
    values = {}
    for idx,(d,t,x) in enumerate(rows):
        prefix = x[:3]
        if len(prefix)==3 and None not in prefix and model is not None:
            v,w,z = prefix
            values[idx] = [z+(z-w)+u for u in model]+[z,fmean(prefix)]
    return values


def compare(label,rows,a):
    if not rows:
        assert label+ ' none' in a
        return
    by_m = defaultdict(list)
    for d,m,z in rows:
        by_m[m].append((d,z))
    loss = center(weighted(pairs) for pairs in by_m.values())
    if label.startswith('A'):
        loss[-2] = sqrt(loss[-2])
    line = next(s for s in a if s.split()[0]==label and s.split()[1].isdigit())
    count = [len(rows),len({d for d,m,z in rows}),len({d.year for d,m,z in rows}),len(by_m)]
    items = line.replace('RMS-E-R ','').replace('ties ','').split()
    assert count==list(map(int,items[1:5]))
    expected = list(map(float,items[5:5+len(loss)]))
    assert max(abs(p-q) for p,q in zip(loss,expected,strict=True))<5.001e-10
    if label in ('A','B','A-cross-year-guard'):
        print(label,count,' '.join('%.9f'%v for v in loss))


def pair_loss(values):
    # Sum of squared differences over unordered pairs, divided by n^2.
    s = t = total = 0.
    for i,x in enumerate(values):
        total += i*x*x-2*x*s+t
        s += x
        t += x*x
    return total/len(values)**2


def check_bounds(graded):
    days = defaultdict(list)
    slopes = defaultdict(list)
    for d,y,z in graded:
        days[d].append(y-z)
        slopes[d].append((y,z))
    years = defaultdict(list)
    per_date = []
    for d,v in days.items():
        per_date.append((d,[pair_loss(v)]))
        years[d.year].append(fmean(v))
    day_loss = weighted(per_date)[0]
    year_loss = day_loss + fmean(pair_loss(means) for means in years.values())
    print('pair differences, b=1: date %.9f year %.9f'%(day_loss,year_loss))
    # Independent optimisation by centring individual residuals and
    # solving a least-squares problem at each trial threshold.
    params = {}
    for d,points in slopes.items():
        y,z = zip(*points)
        avg_z = fmean(z)
        u = [t-avg_z for t in z]
        denom = sum(t*t for t in u)
        params[d] = sum(a*b for a,b in zip(u,y))/denom if denom else 0.
    target = weighted([(d,[y*y]) for d,y,_ in graded])[0]
    def error(c,individual):
        losses = []
        for d,points in slopes.items():
            b = max(c,params[d]) if individual else c
            errors = [y-b*z for y,z in points]
            avg = fmean(errors)
            losses.append((d,[fmean((x-avg)**2 for x in errors)]))
        return weighted(losses)[0]-target
    for sign,individual in [(-1,False),(1,False),(1,True)]:
        lo,hi = 0.,1. if individual else 4.
        if individual and error(1.,True)<=0:
            print('daily b at least 1 permits tie or better')
            continue
        assert error(0.,individual)<=0<error(sign*hi,individual)
        for _ in range(35):
            mid = (lo+hi)/2
            if error(sign*mid,individual)>0:
                hi = mid
            else:
                lo = mid
        print('daily minimum b' if individual else 'common b edge','%.9f'%(sign*lo))


def recount(rows,ref,sensitivity=False):
    a,b,raw = [],[],[]
    issued = 0
    years = sorted({d.year for d,t,x in rows})
    for year in years:
        past = [r for r in rows if r[0].year<year]
        test = [r for r in rows if r[0].year==year]
        f = build(past)
        for d,t,x in test:
            m = len(x)
            if None in x or m not in f:
                continue
            comparisons = []
            for actual,vector in zip(diff(x)[1:-1],f[m],strict=True):
                z = [(actual-v)**2 for v in vector]
                sep = vector[0]-vector[4]
                comparisons.append(z+[sep**2,int(abs(sep)<=1.e-12)])
            a.append((d,m,center(comparisons)))
        if sensitivity:
            continue
        model = parameters(past,f)
        forecasts = predict(test,model)
        # Truncate every eligible target to three gaps, then extend
        # all to 23 fictional gaps. Neither the issued set nor values
        # may change. The archive inclusion screens have already run.
        truncated = [(d,t[:3],x[:3]) for d,t,x in test]
        altered = [(d,t+(1,)*20,x+(999.,)*20) if len(x)==3 else (d,t,x)
                   for d,t,x in truncated]
        assert forecasts==predict(truncated,model)==predict(altered,model)
        issued += len(forecasts)
        for i,v in forecasts.items():
            d,t,x = test[i]
            if len(x)>=4 and x[3] is not None:
                b.append((d,0,[(x[3]-p)**2 for p in v]))
                raw.append((d,x[3]-x[2],x[2]-x[1]))
    if sensitivity:
        compare('A-cross-year-guard',a,ref)
        return
    print('unchanged issued predictions',issued)
    compare('A',a,ref)
    compare('B',b,ref)
    check_bounds(raw)
    for y in years:
        for label,table in [('A',a),('B',b)]:
            compare(label+'-year-'+str(y),[r for r in table if r[0].year==y],ref)
    for k in range(5,10):
        compare('A-m'+str(k),[r for r in a if r[1]==k],ref)
    for k in (6,7):
        compare('A-min'+str(k),[r for r in a if r[1]>=k],ref)
    found = 0
    for s in ref:
        if s.startswith('cell '):
            _,year,m,n,units,*values = s.split()
            scores = [(d,z) for d,k,z in a if k==int(m) and d.year==int(year)]
            if values==['abstain']:
                assert not scores
                continue
            found += len(scores)
            assert int(n)==len(scores) and int(units)==len(set(d for d,v in scores))
            assert max(abs(p-float(q)) for p,q in zip(weighted(scores),values))<5.001e-10
    assert found==len(a)
    print('all primary, year, length and threshold panels agree')


def main():
    archive = Path(__file__).with_name('forecast.txt').read_text(encoding='utf-8-sig')
    for tag,file in zip(('S02','S782M','S01'),sys.argv[1:4],strict=True):
        rows = list(parse(tag,file,sys.argv[4]))
        print(tag,len(rows))
        ref = archive.split(tag+' {',1)[1].split('\nS',1)[0].splitlines()
        recount(rows,ref)
        recount(cross_year(rows),ref,True)


if __name__=='__main__':
    main()
