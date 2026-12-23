"""An opening, a listener's previous calling phase and a 200 ms clock."""
from bisect import bisect_right
from collections import defaultdict
from csv import DictReader
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import chain, combinations, product
from pathlib import Path
from struct import unpack_from
import sys

import numpy as np


S = 1000000
STEP = S//5
TRAIN = '106a 114b 119a 061b 078a 085a 090b'.split()
TEST = '091a 097a 100a 103a 115b 133a 134a'.split()
OTHER = ['091b', '097a', '100b'] + TEST[3:]
LIMITS = dict(zip(TRAIN, (30655, 23390, 33470, 26830, 35600, 34260, 32485)))
TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MANIFEST = '5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35'


def checked(path, expected):
    if not __debug__ or path.is_symlink() or path.stat().st_size>120000000:
        raise ValueError('Check input or flags')
    data = path.read_bytes()
    if sha256(data).hexdigest()!=expected:
        raise ValueError('Check input '+path.name)
    return data


def inputs(root):
    rows = defaultdict(list)
    raw = checked(root/'S19A/retagged.csv',TABLE)
    for line,r in enumerate(DictReader(raw.decode().splitlines()),2):
        tag = r['Tag'][2:]
        if tag=='133b':
            continue
        assert r['Focal'] in ('1.0','0.0')
        times = [round(float(r['TsTo'])*S)]
        for j in range(1,min(40,int(float(r['nClicks'])))):
            gap = float(r[f'ICI{j}'] or 0)
            if not gap>0:
                break
            times.append(times[-1]+round(S*gap))
        rows[tag].append((times[0],line,r['Focal']=='1.0',times))
    groups = defaultdict(list)
    for tag,calls in rows.items():
        for _,line,wearer,clicks in calls:
            if wearer:
                groups[tag[:3],len(clicks)].append((tag,line,np.diff(clicks)))
    disputed = set()
    for calls in groups.values():
        for (a,i,u),(b,j,v) in combinations(calls,2):
            if a!=b and np.all(abs(u-v)<=2000):
                disputed.update((i,j))
    files = checked(Path(__file__).parent/'translator/sensors.sha256',MANIFEST)
    sensors = {name[5:9]:(root/'S06'/name,key) for key,name in
               map(str.split, files.decode().splitlines())}
    return rows,disputed,sensors


def read_sensor(path,key):
    # Read only fs, p and pitch from the pinned uncompressed MATLAB v5 arrays.
    raw = checked(path,key)
    assert raw[126:128]==b'IM'
    i,values = 128,{}
    while i<len(raw):
        kind,n = unpack_from('<II',raw,i)
        assert kind==14 and i+n+8<=len(raw)
        width = unpack_from('<H',raw,i+42)[0]
        if width:
            name = raw[i+44:i+44+width]
            j = i+48
        else:
            width = unpack_from('<I',raw,i+44)[0]
            name = raw[i+48:i+48+width]
            j = i+48+8*((width+7)//8)
        code,span = unpack_from('<II',raw,j)
        if name==b'fs':
            if code>>16:
                assert code==65538 and span==10
                values[name] = 10
            else:
                assert code==9 and span==8
                values[name] = unpack_from('<d',raw,j+8)[0]
        if name in (b'p',b'pitch'):
            count,cols = unpack_from('<ii',raw,i+32)
            assert cols==1 and code in (7,9) and count*(8 if code==9 else 4)==span
            assert j+8+span<=i+n+8 and name not in values
            values[name] = np.frombuffer(raw,'<f8' if code==9 else '<f4',count,j+8).astype(float)
        i += n+8
    fs = values[b'fs']
    assert i==len(raw) and fs in (10,12.5) and len(values[b'p'])==len(values[b'pitch'])
    return int(2*fs),values[b'p'],np.degrees(values[b'pitch'])


@dataclass
class Clock:
    bout: int
    now: int
    previous: int
    history: list
    cue: bool
    delayed: bool
    future: bool
    outcome: int


def schedule(rows,tag,offset=0):
    # Reconstruct the #794 grid independently using a union of active spans.
    owner = sorted(t for t,_,w,_ in rows if w)
    others = sorted(t for t,_,w,_ in rows if not w)
    mine,external = [sorted(chain.from_iterable(xs for t,i,w,xs in rows if w==flag))
                     for flag in (True,False)]
    ready = sorted((t,xx[2]+S//10) for t,_,w,xx in rows if not w and len(xx)>=3)
    bouts = np.cumsum([1]+[int(t-u>30*S) for u,t in zip(owner,owner[1:])])
    end = (LIMITS.get(tag,10**7)-30)*S
    grid = set()
    for t in owner:
        start = t+S
        grid.update(range(start+(offset-start)%STEP,t+8*S+1,STEP))
    for t in sorted(grid):
        i = bisect_right(owner,t)-1
        b = owner[i]
        age = t-b
        if age<S or age>8*S or t+STEP>end:
            continue
        def count(xs,a,z):
            return min(5,bisect_right(xs,t-a)-bisect_right(xs,t-z))
        gap = b-owner[i-1] if i else 10*S
        age_group = min(13,2*(age-S)//S)
        flag = count(others,STEP,4*STEP)>0
        e = count(external,STEP,4*STEP)
        features = [1]+[int(j==age_group) for j in range(14)]
        features += [min(1,gap/(10*S)),int(i>0 and abs(age-gap)<=S//2),
                     count(owner,0,8*S),count(others,4*STEP,8*S),int(count(others,0,STEP)>0),
                     count(mine,0,STEP),count(mine,STEP,4*STEP),count(external,0,STEP),e,int(e>0)]
        delayed = flag and any(t-4*STEP<u<=t-STEP and seen<=t for u,seen in ready)
        future = count(others,-4*STEP,-STEP)>0
        target = int(i+1<len(owner) and owner[i+1]<=t+STEP)
        yield Clock(int(bouts[i]),t,b,features,flag,delayed,future,target)


def upper_index(t,rate):
    return -((-t*rate)//(2*S))


def depth(rate,p,t):
    j = upper_index(t-S,rate)-1
    if 5*rate<=j<len(p):
        a,b,c = p[[j,j-rate,j-5*rate]]
        if np.isfinite([a,b,c]).all():
            return [a/100,(a-b)/2,(a-c)/10,0]
    return [0,0,0,1]


FREQ = np.arange(30,61)/200


@lru_cache(maxsize=12)
def templates(rate,length):
    x = np.arange(length)*2/rate
    # Fit the line and sinusoid jointly, with phase relative to the first sample.
    wave = 2*np.pi*FREQ[:,None]*x
    ones = np.ones_like(wave)
    design = np.stack([ones,ones*(x-x.mean()),np.cos(wave),np.sin(wave)],axis=2)
    q,r = np.linalg.qr(design)
    return q, np.linalg.inv(r)


def fit_pitch(tag,trace,anchors,clear):
    rate,_,pitch = trace
    groups = defaultdict(list)
    for t in sorted(anchors):
        i = upper_index(t-(19+clear)*S,rate)
        j = upper_index(t-clear*S,rate)
        if i<0 or j>len(pitch) or (tag=='091a' and i<=64324 and t+S//10>=6432400000):
            continue
        groups[j-i].append((t,i))
    fits = {}
    for length,keys in groups.items():
        q,inv = templates(rate,length)
        for start in range(0,len(keys),512):
            t,i = np.array(keys[start:start+512]).T
            values = pitch[i[:,None]+np.arange(length)]
            projections = q.transpose(0,2,1) @ values.T
            score = (projections[:,2:]**2).sum(axis=1)
            trend = q[0,:,:2] @ projections[0,:2]
            residual = ((values.T-trend)**2).sum(axis=0)
            best = score.argmax(axis=0)
            for k,idx in enumerate(best):
                if not (residual[k]>0 and score[idx,k]>=.4*residual[k]):
                    continue
                a,b = (inv[idx]@projections[idx,:,k])[2:]
                amp = np.hypot(a,b)
                if amp>=1:
                    angle = 2*np.pi*FREQ[idx]*(t[k]/S-2*i[k]/rate)-np.arctan2(b,a)
                    fits[int(t[k])] = (angle,FREQ[idx],amp)
    return fits


def measure(tick,curve):
    a,b = curve.get(tick.now),curve.get(tick.previous)
    seconds = (tick.now-tick.previous)/S+.1
    fixed = np.cos(.4*np.pi*seconds)
    if a is None or b is None:
        return [0,0,0,0,fixed,0,0,0,0]
    x,f,amp = a
    y,h,old = b
    g = np.cos(x+.2*np.pi*f-y)
    return [1,g,np.cos(2*np.pi*h*seconds),np.cos(2*np.pi*f*seconds),fixed,
            f/.2,h/.2,min(amp,20)/10,min(old,20)/10]


def prepare(root):
    rows,bad,sensors = inputs(root)
    panels = {}
    for tag in dict.fromkeys(TRAIN+TEST+OTHER):
        trace = read_sensor(*sensors[tag])
        schedules = {
            'main':list(schedule(rows[tag],tag)),
            'shift':list(schedule(rows[tag],tag,STEP//2)),
            'clean':list(schedule([r for r in rows[tag] if r[1] not in bad],tag))}
        anchors = {t for seq in schedules.values() for z in seq for t in (z.now,z.previous)}
        stale = {t-20*S for t in anchors}
        one = fit_pitch(tag,trace,anchors | stale,1)
        old = {t+20*S:v for t,v in one.items() if t in stale}
        two = fit_pitch(tag,trace,anchors,2)
        for key,series in schedules.items():
            items = []
            for z in series:
                items.append((z,depth(*trace[:2],z.now),measure(z,one),measure(z,old),measure(z,two)))
            panels[tag,key] = items
    return panels


def make(panels,tags,mode):
    design,labels,info = [],[],[]
    key = mode if mode in ('shift','clean') else 'main'
    for day,tag in enumerate(tags):
        for tick,pressure,current,stale,extra in panels[tag,key]:
            cue = {'delay':tick.delayed,'future':tick.future}.get(mode,tick.cue)
            motion = {'extra':extra,'stale':stale}.get(mode,current)
            e,g,h,j,f = motion[:5]
            interactions = tick.history[1:15]+[tick.history[16],e,h,j,f]
            x = tick.history+[int(cue)]+pressure+motion+[int(cue)*v for v in interactions]
            if mode=='future':
                x.append(int(tick.cue))
            design.append(x)
            labels.append(tick.outcome)
            info.append((day,10000*day+tick.bout,int(cue),e,int(cue)*(g-h),tick.previous))
    return np.array(design),np.array(labels),np.array(info).T


def expit(z):
    return np.exp(-np.logaddexp(0,-z))


def loss(z,y):
    return np.logaddexp(0,z)-y*z


def train(x,y,offset=0.,constant=True):
    penalty = np.eye(x.shape[1])
    if constant:
        penalty[0,0] = 0
    beta = np.zeros(x.shape[1])
    for _ in range(60):
        p = expit(offset+x@beta)
        gradient = x.T@(p-y)+penalty@beta
        curvature = (x.T*(p*(1-p)))@x+penalty
        if np.max(abs(gradient))<1e-8:
            return beta
        beta -= np.linalg.solve(curvature,gradient)
    raise ArithmeticError('No convergence')


def means(values,groups):
    return np.array([values[groups==g].mean() for g in np.unique(groups)])


def benchmark(training,testing):
    x,y,_ = training
    u,v,z = testing
    scores = []
    for cols in (25,26):
        slope = train(x[:,:cols],y)
        scores.append(loss(u[:,:cols]@slope,v))
    delta = means(scores[0]-scores[1],z[0])
    print('benchmark, C slope, gain per 1000',slope[-1],1000*delta.mean())
    assert abs(slope[-1]-.748775)<1e-6 and abs(1000*delta.mean()-1.131285)<1e-6


def describe(tags,panel):
    x,y,(day,bout,c,e,d,_) = panel
    print('clocks, starts, flags, flagged starts, phase eligible, active, active starts, bouts, active bouts')
    for j in [*range(len(tags)),None]:
        k = day==j if j is not None else day>=0
        active = k & (c*e>0)
        print(tags[j] if j is not None else 'all',sum(k),sum(y[k]),int(sum(c[k])),
              int(y[k]@c[k]),int(sum(e[k])),sum(active),sum(y[active]),
              len(np.unique(bout[k])),len(np.unique(bout[active])))
    error = d-x@np.linalg.lstsq(x,d,rcond=None)[0]
    print('correction norm raw, residual',np.linalg.norm(d),np.linalg.norm(error))


def forecast(panels,mode):
    before = [t for t in TRAIN if not (mode=='omit61' and t=='061b') and
              not (mode=='omitpair' and t in ('078a','085a'))]
    later = OTHER if mode=='alternate' else TEST
    a = make(panels,before,mode)
    b = make(panels,later,mode)
    x,y,summary = a
    u,v,(day,bout,c,e,d,last) = b
    active = c*e>0
    if mode=='main':
        benchmark(a,b)
        describe(before,a)
        describe(later,b)
    base = train(x,y)
    slope = train(summary[4,:,None],y,x@base,False)[0]
    logits = u@base
    gain = 1000*(loss(logits,v)-loss(logits+slope*d,v))
    by_day = means(gain,day)
    print(mode,'clocks active hits slope gain per 1000, equal bouts, pooled active',
          len(d),sum(active),sum(v[active]),round(float(slope),8),round(float(by_day.mean()),8),
          round(float(means(gain,bout).mean()),8),round(float(gain[active].mean()),8))
    if mode=='main':
        print('date gains',by_day.round(8))
        print('omit dates',((by_day.sum()-by_day)/(len(by_day)-1)).round(8))
        signs = np.array(list(product((-1,1),repeat=len(by_day))))
        print('sign-flip tail',np.mean(signs@by_day>=by_day.sum()-1e-12))
        print('largest bout hit count',max(sum(v[active & (bout==k)]) for k in set(bout)))
        derivative = means((v-expit(logits))*d,day).mean()
        print('date-balanced derivative at zero',derivative)
        assert derivative<0
        return logits[active],d[active],bout[active].astype(int),last[active].astype(int)


def oracle(logits,d,bout):
    # Fixed clocks. Exposures are covariates, not an actual response trajectory.
    print('active clocks, active bouts and squared contrast',len(d),len(set(bout)),float(d@d))
    keep = []
    for group in np.unique(bout):
        ix = np.flatnonzero(bout==group)
        keep.append(ix[np.argmax(abs(d[ix]))])
    for ix in [np.arange(len(d)), np.array(keep)]:
        for multiple in (2,4,10):
            delta = d[ix]*np.log(multiple)
            p = expit(logits[ix])
            q = expit(logits[ix]+delta)
            rho = np.prod(np.sqrt(p*q)+np.sqrt((1-p)*(1-q)))
            bound = (np.sqrt(.05)*rho+np.sqrt(.95*max(0.,1-rho*rho)))**2
            if rho<=np.sqrt(.05):
                bound = 1.
            print('size .05 independent n, multiplier, affinity, power upper',
                  len(ix),multiple,round(float(rho),8),round(float(bound),8))
            if len(ix)!=len(d):
                continue
            # Dependence stress. Use the same uniform in every tick of a bout.
            # Score by the independent log likelihood ratio, recalibrated under
            # the dependent null. Estimate the cutoff with one sample and
            # measure both rejection rates on separate samples.
            _,col = np.unique(bout[ix],return_inverse=True)
            gen = np.random.default_rng(358000+multiple)
            def scores(prob,n=100000):
                chunks = []
                for i in range(0,n,5000):
                    u = gen.random((min(n-i,5000),len(keep)))
                    chunks.append(((u[:,col]<prob) @ delta).round(10))
                return np.concatenate(chunks)
            base = scores(p)
            cutoff = np.sort(base)[-5000]
            mix = (5000-np.count_nonzero(base>cutoff))/np.count_nonzero(base==cutoff)
            assert 0<=mix<=1
            def reject(values):
                return np.mean((values>cutoff)+mix*(values==cutoff))
            print('common uniform stress, simulated size and power',
                  round(float(reject(scores(p))),6),round(float(reject(scores(q))),6))


def main(root):
    panels = prepare(root)
    primary = forecast(panels,'main')
    for mode in ('stale','future','extra','omit61','omitpair','shift','alternate','delay','clean'):
        forecast(panels,mode)
    oracle(*primary[:3])
    return primary


if __name__=='__main__':
    main(Path(sys.argv[1]))
