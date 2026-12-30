"""check | rehearse | count MOVES.npz | judge COUNTS.npz [index] | real
Moves: one equal-length vector per recording (UTC name); count writes counts.npz here.
Judge defaults to treating the first moved draw as observation and the rest as chance.
PLAN overrides the rows and rehearsal folder; DATA overrides the clicks folder.
"""
import argparse
import csv
import os
from datetime import date, datetime, timezone
from pathlib import Path
from collections import defaultdict
import math
import numpy as np
from numba import njit
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get('DATA',HERE.parent)).expanduser()
PLAN = Path(os.environ.get('PLAN',HERE.parent.parent / 'trees/coda-answer/experiments/coda-answer')).expanduser()
NAMES = ('silent','pace','head','course')
MAIN, NEAR, POOL, PULSE, PLACE, BOUT, UNSEEN, OTHER, SLOW, UNRESTRICTED = range(10)
OPEN_AT = datetime(2026,12,28,tzinfo=timezone.utc)
WINDOWS = {'listeners': (0,16,32,48), 'courses': (0,72,132)}
RAD = math.pi / 180
COS3, COS6 = math.cos(3*RAD)+1e-9, math.cos(6*RAD)+1e-9


def table(name):
    with (PLAN / (name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def records():
    groups = defaultdict(list)
    rows = table('rows')
    asked = {r['recording'] for r in rows if not r['out']}
    for r in rows:
        if r['recording'] not in asked:
            continue
        for k in ('first','last','bearing','height','seconds'):
            r[k] = float(r[k])
        groups[r['recording']].append(r)
    return dict(sorted(groups.items()))


@njit
def vec(b,h):
    return np.array([math.cos(b*RAD)*math.cos(h*RAD), math.sin(b*RAD)*math.cos(h*RAD), math.sin(h*RAD)])


@njit
def horiz(b,c):
    return abs((b-c+180)%360-180)


@njit
def pace(t):
    d = np.diff(t)
    good = np.empty_like(d)
    n = 0
    for i in range(len(d)):
        m = np.median(d[max(0,i-5):i+6])
        if .3 < m < 2 and abs(d[i]/m-1) < .25:
            good[n] = d[i]
            n += 1
    return np.median(good[:n]) if n >= 8 else np.nan



@njit
def train(t,v,u,lo,hi):
    out = np.empty(hi-lo,np.int64)
    n = 0
    prev = -np.inf
    for j in range(lo,hi):
        if v[j,0]*u[0]+v[j,1]*u[1]+v[j,2]*u[2] > COS3:
            if t[j]-prev > .120:
                out[n] = j
                n += 1
            prev = t[j]
    return out[:n]


@njit
def listeners(t,h,l,v,a,z,cb,ch,allow_pre):
    lo = np.searchsorted(t,a-15)
    hi = np.searchsorted(t,a)
    n = hi-lo
    out = np.empty((n,7))
    found = 0
    if n < 9 or abs(ch)>=70:
        return out[:0]
    counts = np.ones(n,np.int64)
    for i in range(lo,hi):
        for j in range(i+1,hi):
            if abs(h[i]-h[j]) <= 3 and v[i,0]*v[j,0]+v[i,1]*v[j,1]+v[i,2]*v[j,2] > COS3:
                counts[i-lo]+=1
                counts[j-lo]+=1
    while True:
        k = np.argmax(counts)
        if counts[k]<9:
            break
        seed = k+lo
        ids = np.empty(n,np.int64)
        m = 0
        for j in range(lo,hi):
            if np.dot(v[j],v[seed]) > COS3:
                ids[m] = j
                m += 1
        # Coordinate-wise median of unit arrows (rule 1).
        u = np.empty(3)
        for axis in range(3):
            u[axis] = np.median(v[ids[:m],axis])
        u /= np.linalg.norm(u)
        bb = math.atan2(u[1],u[0])/RAD
        hh = math.asin(u[2])/RAD
        counts[k] = 0
        for j in range(lo,hi):
            if np.dot(v[j],u)>COS6:
                counts[j-lo] = 0
        if abs(hh)>=70 or horiz(bb,cb)<15-1e-6 or np.dot(u,vec(cb,ch))>math.cos(15*RAD)+1e-9:
            continue
        if any_near(out,found,bb):
            continue
        pre = train(t,v,u,lo,hi)
        if len(pre)<9:
            continue
        x = t[pre]
        p = pace(x)
        if np.isnan(p) or a-x[-1]>2*p:
            continue
        gap = max(4.,3*p)
        if x[0]-(a-15)>=gap or np.max(np.diff(x))>=gap:
            continue
        post = train(t,v,u,lo,np.searchsorted(t,z+17))[len(pre):]
        y = t[post]
        last = x[-1]
        silent = 0.
        for j in range(len(y)+1):
            if last>z+4:
                break
            next_t = y[j] if j<len(y) else np.inf
            if next_t-last>=gap:
                silent = next_t-last
                break
            last = next_t
        left = train(t,v,u,np.searchsorted(t,a-10),hi)
        right = train(t,v,u,np.searchsorted(t,z+1),np.searchsorted(t,z+11))
        head = np.median(l[right])-np.median(l[left]) if min(len(left),len(right))>=4 else np.nan
        after = t[train(t,v,u,np.searchsorted(t,z+1),np.searchsorted(t,z+16))]
        before = t[train(t,v,u,np.searchsorted(t,a-31),np.searchsorted(t,a-16))] if allow_pre else t[:0]
        out[found] = (bb,hh,p,silent,head,math.log(pace(after)/p) if len(after)>=9 else np.nan,math.log(p/pace(before)) if len(before)>=9 else np.nan)
        found += 1
    return out[:found]


@njit
def any_near(out,n,b):
    for i in range(n):
        if horiz(out[i,0],b)<15-1e-6:
            return True
    return False


@njit
def courses(times,v,ids,edges,z,cb,ch):
    out = np.empty((len(edges),4))
    n = 0
    eligible = lost = 0
    for k in range(len(edges)-1):
        t = times[edges[k]:edges[k+1]]
        points = np.zeros((3,3))
        for j in range(3):
            mid = round(z/2)*2 + 60*(j-1)
            lo = np.searchsorted(t,mid-10)
            hi = np.searchsorted(t,mid+10,'right')
            if hi-lo<5:
                if j==2:
                    lost += 1
                break
            for i in range(lo,hi):
                for d in range(3):
                    points[j,d] += v[edges[k]+i,d]
            points[j] /= np.linalg.norm(points[j])
            if j==1:
                p,q = points[0],points[1]
                b = math.atan2(q[1],q[0])/RAD
                h = math.asin(q[2])/RAD
                if horiz(b,cb)<15 or h>60 or np.dot(p,q)>math.cos(.5*RAD):
                    break
                eligible += 1
        else:
            r = points[2]
            if np.dot(q,r)>math.cos(.5*RAD):
                continue
            c = vec(cb,ch)
            want = c-q*np.dot(q,c)
            back = p-q*np.dot(q,p)
            ahead = r-q*np.dot(q,r)
            s = np.dot(want/np.linalg.norm(want),ahead/np.linalg.norm(ahead)+.3*back/np.linalg.norm(back))
            out[n] = (float(ids[k]),b,h,s)
            n += 1
    return out[:n],lost,eligible


def clicks(data,key):
    t,b,h,l,w = [data[f'{c}/{key}'] for c in 'tbhlw']
    assert np.all(t[1:]>=t[:-1])
    x,y = b*RAD,h*RAD
    v = np.column_stack((np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)))
    ids,n = np.unique(w[w>=0],return_counts=True)
    ids = ids[n>=60]
    order = np.flatnonzero(np.isin(w,ids))
    order = order[np.argsort(w[order],kind='stable')]
    return (t,h,l,v),(t[order],v[order],ids,np.r_[0,np.cumsum(n[n>=60])])


def rehearsal(groups):
    # Sampling convention retained from the earlier rehearsal.
    rng = np.random.default_rng(20261227)
    moves = {}
    for key,rows in groups.items():
        duration = rows[0]['seconds']
        samples = rng.uniform(0,duration,12*999)
        clear = np.ones(len(samples),bool)
        for r in rows:
            if r['out']:
                continue
            a = (r['first']+samples)%duration
            for other in rows:
                clear &= abs(a-other['first'])>20
        moves[key] = (samples[clear] if clear.sum()>=999 else samples)[:999]
    return moves


def listings(groups,moves):
    expected = defaultdict(list)
    for kind in ('listeners','courses'):
        for x in table('rehearsal-'+kind):
            key = x['recording']
            first = float(x['first'])
            r = next(r for r in groups[key] if r['first']==first)
            w = 0 if x['window']=='coda' else int(x['window'].split()[0])
            length = r['last']-first
            a = (first+moves[key][0])%r['seconds']
            if kind=='listeners':
                moment = a-w-length if w else a
                listed = float(x['start'])
            else:
                moment = a-w if w else a+length
                listed = float(x['moment'])
            if abs(moment-listed)>5.01e-7:
                raise ValueError(f'Cannot reconstruct {key} {first} {w}: {listed} vs {moment}')
            fields = ('pace','silence','loudness','pace_change','pace_change_before') if kind=='listeners' else ('score',)
            expected[kind,w,key,first].append(np.array([float(x[f] or 'nan') for f in ('bearing','height',*fields)]))
    return expected


def compare(expected,got):
    for kind,w in [(k,w) for k,windows in WINDOWS.items() for w in windows]:
        tol = [.05,.05,.0005,.0005,.005,.00005,.00005] if kind=='listeners' else [.05,.05,.00005]
        match = total = extra = 0
        for k in sorted(set(expected)|set(got)):
            if k[:2]!=(kind,w):
                continue
            left = list(got[k])
            for row in expected[k]:
                total += 1
                if not left:
                    print('missing',k,row)
                    continue
                j = np.argmin([math.hypot(horiz(x[0],row[0]),x[1]-row[1]) for x in left])
                y = left.pop(j).copy()
                y[0] = row[0]+((y[0]-row[0]+180)%360-180)
                ok = np.isclose(row,y,rtol=0,atol=np.array(tol)+1e-8,equal_nan=True)
                if ok.all():
                    match += 1
                else:
                    print(k,'expected',row,'got',y,'fields',np.where(~ok)[0])
            for y in left:
                print('extra',k,y)
                extra += 1
        print(kind,w,match,'of',total,'extra',extra)


@njit
def listener_sums(values):
    out = np.zeros((4,2))
    for v in values:
        out[0,0] += v[3]>0
        out[0,1] += 1
        if abs(v[5])<=.3:
            out[1,0] += v[5]
            out[1,1] += 1
        if np.isfinite(v[4]):
            out[2,0] += abs(v[4])
            out[2,1] += 1
        if abs(v[6])<=.3:
            out[3,0] += v[6]
            out[3,1] += 1
    for j in (1,3):
        if out[j,1]:
            out[j,0] /= out[j,1]
            out[j,1] = 1
    return out


@njit
def diagnostics(dst,values,a,starts,directions):
    for v in values:
        silent = v[3]>0
        dst[0,0] += silent and v[3]<=12
        dst[0,1] += 1
        reply = False
        for j in range(len(starts)):
            if a<starts[j]<=a+30 and np.dot(vec(v[0],v[1]),directions[j])>math.cos(10*RAD):
                reply = True
                break
        dst[1,0] += reply
        dst[1,1] += 1
        dst[2,0] += silent and reply
        dst[2,1] += silent


def far(moments,starts):
    allowed = np.ones(len(moments),bool)
    for t in starts:
        allowed &= abs(moments-t)>20
    return allowed


def count(groups,moves,check=False,real=False):
    if real and datetime.now(timezone.utc)<OPEN_AT:
        raise SystemExit(f'Closed until {OPEN_AT:%Y-%m-%d %H:%M UTC}')
    if real:
        rng = np.random.default_rng(20261226)
        moves = {k:rng.uniform(0,g[0]['seconds'],999) for k,g in groups.items()}
    days = sorted({date.fromisoformat(k[:8]) for k in groups})
    enc = {}
    for i,d in enumerate(days):
        enc[d] = d if not i or (d-days[i-1]).days>2 else enc[days[i-1]]
    labels = sorted(set(enc.values()))
    size = len(moves[next(iter(moves))])
    # draw, encounter, subset/look, question, sum/count
    result = np.zeros((size+int(real),len(labels),10,4,2))
    got = defaultdict(list)
    files = {}
    for key,rows in groups.items():
        duration = rows[0]['seconds']
        starts = np.array([r['first'] for r in rows])
        shifts = np.asarray(moves[key],float)
        if shifts.shape!=(size,) or not np.isfinite(shifts).all() or np.any(shifts%duration==0):
            raise ValueError('unsafe or inconsistent moves for '+key)
        if real:
            shifts = np.r_[0.,shifts]
        recorder = rows[0]['recorder']
        if recorder not in files:
            files[recorder] = np.load(DATA/(recorder+'.npz'))
        ls,cs = clicks(files[recorder],key)
        encounter = result[:,labels.index(enc[date.fromisoformat(key[:8])])]
        votes = defaultdict(list)
        directions = np.array([vec(r['bearing'],r['height']) for r in rows])
        for r in rows:
            if r['out']:
                continue
            first = r['first']
            bout = not np.any((starts<first)&(starts>=first-30))
            caller = r['bearing'],r['height']
            if abs(caller[1])>=70:
                continue
            subsets = [MAIN,PULSE if recorder in ('BLE2018-384','BLE2019-705') else PLACE]
            subsets.append(UNRESTRICTED if r['source']=='T-3213' else SLOW)
            if bout:
                subsets.append(BOUT)
            if not r['seen']:
                subsets.append(UNSEEN)
            length = r['last']-first
            moved = (first+shifts)%duration
            for w in WINDOWS['listeners']:
                end = moved-w if w else moved+length
                start = end-length if w else moved
                clean_head = True
                if w:
                    other = starts[(starts>=first-w-length-10)&(starts<=first-w+11)]
                    if np.any(other<=first-w+4):
                        continue
                    clean_head = not len(other)
                ok = (start>=15)&(moved+length+16<=duration)
                if not real:
                    ok &= far(start,starts)
                for i in np.flatnonzero(ok):
                    allow_pre = not w and bout and start[i]>=31
                    values = listeners(*ls,start[i],end[i],*caller,allow_pre)
                    if not len(values):
                        continue
                    if w or not bout:
                        values[:,5:] = np.nan
                    if not clean_head:
                        values[:,4] = np.nan
                    if check:
                        got['listeners',w,key,first].extend(values)
                        continue
                    sums = listener_sums(values)
                    if w:
                        encounter[i,POOL,:3] += sums[:3]
                        if w==16:
                            encounter[i,NEAR,:3] += sums[:3]
                    else:
                        for sub in subsets:
                            encounter[i,sub,:3] += sums[:3]
                        encounter[i,NEAR,1] += sums[3]
                        diagnostics(encounter[i,OTHER],values,start[i],starts,directions)
            for w in WINDOWS['courses']:
                if w and np.any((starts>=first-w-10)&(starts<=first-w+30)):
                    continue
                end = moved-w if w else (r['last']+shifts)%duration
                grid = np.rint(end/2)*2
                ok = (grid>=60)&(grid+60<=math.ceil(duration/2)*2)
                if not real:
                    ok &= far(end-length,starts)
                for i in np.flatnonzero(ok):
                    scores,lost,eligible = courses(*cs,end[i],*caller)
                    if not w:
                        encounter[i,OTHER,3] += (lost,eligible)
                    for whale,b,h,s in scores:
                        if check:
                            got['courses',w,key,first].append(np.array([b,h,s]))
                        elif w:
                            votes[i,POOL,whale].append(s)
                            if w==72:
                                votes[i,NEAR,whale].append(s)
                        else:
                            for sub in subsets:
                                votes[i,sub,whale].append(s)
        for (i,sub,_),scores in votes.items():
            encounter[i,sub,3] += (sum(scores)/len(scores),1)
    return got if check else dict(counts=result,encounters=np.array([d.strftime('%Y%m%d') for d in labels]))


def score(data):
    sums,n = data.transpose(2,0,1)
    cases = n[1:].sum(0)
    baseline = np.where(cases,sums[1:].sum(0)/np.maximum(1,cases),sums[1:].sum()/max(1,cases.sum()))
    residual = sums-n*baseline
    totals = n.sum(1)
    estimates = residual.sum(1)/np.maximum(totals,1)
    effect = estimates[0]
    # Only the rank test includes the observed draw in the encounter means.
    pooled = sums.sum(0)/np.maximum(cases+n[0],1)
    distances = abs((sums-n*pooled).sum(1))/np.maximum(totals,1)
    p = np.mean(distances>=distances[0]-1e-12) if totals[0] else np.nan
    active = n[0]>0
    leave = (residual[0].sum()-residual[0,active]) / np.where(totals[0]>n[0,active],totals[0]-n[0,active],np.nan)
    k = len(leave)
    width = np.inf
    if k>1:
        se = np.std(leave)*math.sqrt(k-1)
        width = student.ppf(.975,k-1)*max(se,np.nanstd(estimates[1:]))
    worst = np.argmin(leave*np.sign(effect)) if k>1 else 0
    drop = leave[worst] if k>1 else 0.
    carry = np.flatnonzero(active)[worst] if k else None
    return effect,p,width,drop,carry,totals[0],k,baseline@n[0]/max(1,totals[0])


def describe(s):
    x,p,w,_,_,n,e,usual = s
    return f'{n:.0f} cases, {e} encounters: {x:+.4f} (95% {x-w:+.4f} to {x+w:+.4f}) beside the usual {usual:+.4f}, p {p:.3f}'


def judge(data,index,labels):
    if not 0<=index<len(data) or len(data)<2:
        raise ValueError('need an observation and chance draws')
    data[[0,index]] = data[[index,0]]
    s,n = data[1:,:,MAIN,3].sum((0,1))
    limits = (.1,.06,.7,.25*(.95-s/n) if n else np.nan)
    main = [score(data[:,:,MAIN,q]) for q in range(4)]
    p = np.array([v[1] for v in main])
    order = np.argsort(p)
    adj = np.empty(4)
    adj[order] = np.minimum(1,np.maximum.accumulate(p[order]*np.arange(4,0,-1)))
    sizes = ('15 in 100 listeners','10%','15 in 100 listeners by 10 dB','40 in 100 whales')
    directions = (('falls silent more often','falls silent less often'),('clicks more slowly','clicks faster'),
                  ('its loudness changes more','its loudness changes less'),('turns towards the caller','turns away from the caller'))
    for q,name in enumerate(NAMES):
        effect,raw,w,drop,carry,*_ = main[q]
        looks = [score(data[:,:,NEAR,q])]
        if q!=1:
            looks.append(score(data[:,:,POOL,q]))
        pulse = score(data[:,:,PULSE,q])
        sign = np.sign(effect)
        reading = 'cannot tell'
        if adj[q]<=.05:
            if any(pp<=.05 and pre*sign>=abs(effect)/2 for pre,pp,*_ in looks):
                reading = 'already under way before the coda'
            elif drop*sign<abs(effect)/2:
                reading = 'a change that hangs on one encounter'
            elif pulse[0]*sign<abs(effect)/2:
                reading = 'a change only after callers known by the place and the hour'
            else:
                reading = 'A CHANGE: '+directions[q][int(effect<0)]
                if abs(effect)<=w:
                    reading += ', in these encounters; it need not hold in others'
        elif raw>.05 and abs(effect)+w<=limits[q]:
            reading = f'no change larger than {sizes[q]}, all rows together'
        print(f'{name}: {describe(main[q])}, corrected {adj[q]:.3f}')
        print('  READING:',reading)
        for label,look in zip(('the closest look','all looks together'),looks):
            print(f'  before the coda, {label}: {describe(look)}')
        if carry is not None:
            print(f'  without {labels[carry]}, the encounter that carries most of it: {drop:+.4f}')
        print('  after callers with pulses:',describe(pulse))
    lost,eligible = data[:,:,OTHER,3].sum(1).T
    if eligible[0] and eligible[1:].sum():
        print(f'No place after: {lost[0]:.0f} of {eligible[0]:.0f}, {lost[0]/eligible[0]:.0%}, usually {lost[1:].sum()/eligible[1:].sum():.0%}')
    print('No vote')
    for q,name in enumerate(('pause','reply','reply of silent')):
        print(name,describe(score(data[:,:,OTHER,q])))
    for sub,label in ((PLACE,'place'),(BOUT,'bout'),(UNSEEN,'unseen'),
                      (SLOW,'rows with a slow end, the first list'),(UNRESTRICTED,'rows found without asking for a rhythm')):
        for q,name in enumerate(NAMES):
            if sub!=BOUT or q!=1:
                print(label,name,describe(score(data[:,:,sub,q])))
    for j,label in enumerate(labels):
        print(label,', '.join(f'{name} {s[5]:.0f}'+(f' {s[0]:+.3f}' if s[5] else '')
              for name,s in ((name,score(data[:,j:j+1,MAIN,q])) for q,name in enumerate(NAMES))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['check','rehearse','count','judge','real'])
    parser.add_argument('file',nargs='?',type=Path)
    parser.add_argument('index',nargs='?',type=int,default=0)
    args = parser.parse_args()
    if args.action in ('check','rehearse'):
        groups = records()
        moves = rehearsal(groups)
        if args.action=='check':
            expected = listings(groups,moves)
            compare(expected,count(groups,{k:m[:1] for k,m in moves.items()},check=True))
        else:
            result = count(groups,moves)
            judge(result['counts'],0,result['encounters'])
    elif args.file is None and args.action!='real':
        parser.error('provide an npz file')
    elif args.action=='judge':
        result = np.load(args.file)
        judge(result['counts'],args.index,result['encounters'])
    else:
        real = args.action=='real'
        result = count(records(),None if real else np.load(args.file),real=real)
        np.savez(HERE/('real-counts.npz' if real else 'counts.npz'),**result)
        if real:
            judge(result['counts'],0,result['encounters'])


if __name__=='__main__':
    main()
