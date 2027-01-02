"""T-3797. Signed pitch forecast with all donors outside the target group."""
import csv
from decimal import Decimal
import hashlib
import sys
from pathlib import Path
from collections import Counter, defaultdict
import runpy

import numpy as np

BASE = Path(__file__).resolve().parents[2]
E = BASE / 'experiments'
TIMES = np.arange(-120, 0)/10
FREQ = np.arange(8, 31)/100
W = TIMES[:,None]*(2*np.pi*FREQ)
DESIGN = np.stack([np.ones_like(W), np.broadcast_to(TIMES[:,None], W.shape),
                   np.cos(W), np.sin(W)],axis=-1).transpose(1,0,2)
PINV = np.linalg.pinv(DESIGN)
NOTES = {'tools/s06.py': '092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225',
         'experiments/nose-axis/stays.csv':'3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82',
         'experiments/coda-in-progress/inputs.tsv':'c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0',
         'experiments/behaviour-labels/deployments.csv':'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'}


def verify(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError('check version of '+path.name)


def tables(root):
    for p,s in NOTES.items():
        verify(BASE/p,s)
    sensor=runpy.run_path(str(BASE/'tools/s06.py'))
    listing=[ln.split() for ln in (E/'heard-call.sha256').read_text().splitlines()]
    verify(root/'s.csv', listing[0][0])
    calls=defaultdict(list)
    with (root/'s.csv').open(encoding='utf-8-sig',newline='') as fh:
        for n,r in enumerate(csv.DictReader(fh),2):
            calls[r['Tag'][2:]].append((float(r['TsTo']), n,r))
    names=defaultdict(list)
    for _,p in listing[1:]:
        tag=Path(p).name[5:9]
        modal=Counter(r['Name'] for t,n,r in calls[tag] if r['Focal']=='1.0')
        names[modal.most_common(1)[0][0] if modal else tag].append(tag[:3])
    groups={d:d for ds in names.values() for d in ds}
    for _ in range(len(groups)):
        for ds in names.values():
            same={groups[d] for d in ds}
            groups={d:min(same) if k in same else k for d,k in groups.items()}
    with (E/'behaviour-labels/deployments.csv').open() as fh:
        bounds={r['tag']:(float(r['on_whale_s'])+30,float(r['off_whale_s'])-30)
                for r in csv.DictReader(fh)}
    with (E/'coda-in-progress/inputs.tsv').open() as fh:
        files=[r for r in csv.DictReader(fh,delimiter='\t') if r['path'].startswith('S06/')]
    if len(files)!=14 or len(listing)!=23:
        raise ValueError('wrong file roster')
    for r in files:
        path=root/r['path']
        verify(path, r['sha256'])
        tag=path.name[:9]
        if tag=='sw16_115b':
            print('exclude 115b',len(calls[tag[5:]]),'S19A marks')
            continue
        m=sensor['loadmat'](path, variable_names=('p','pitch','fs'),squeeze_me=True,
                            repair=['faults','end','compass','posture'],blame='acc')
        fs=float(m['fs'])
        barriers=[(t,t) for t in sensor['jumps'](tag)]
        barriers.extend((a-1,b+1) for a,b in sensor['FAULTS'].get(tag,[]))
        if tag=='sw15_091a':
            barriers.append((6432.,6432.))
        yield (tag,groups[tag[5:8]],sorted(calls[tag[5:]]),fs,
               np.degrees(m['pitch']),m['p'],bounds[tag],barriers)


def harmonic(x, d, fixed):
    b=PINV@x
    rss=np.mean((x-(DESIGN@b[...,None]).squeeze(-1))**2,axis=1)
    j=11 if fixed else rss.argmin()
    _,slope,c,s=b[j]
    angle=2*np.pi*FREQ[j]*np.array([d+2.,d+4.])
    dc=np.cos(angle[1])-np.cos(angle[0])
    ds=np.sin(angle[1])-np.sin(angle[0])
    return [FREQ[j], np.hypot(c,s), slope, np.sqrt(rss[j]), c*dc+s*ds, -c*ds+s*dc]


def panel(bundle,mode,prove=False):
    tag,group,events,fs,pitch,depth,(begin,end),barriers=bundle
    table=[]
    counts=Counter()
    shift={'early':-.5,'late':.5}.get(mode,0.)
    role='1.0' if mode=='own' else '0.0'
    starts=np.array([t for t,n,r in events])
    own=np.array([r['Focal']=='1.0' for t,n,r in events])
    last=-np.inf
    def get(x,q):
        ix=np.round(q*fs,9)  # sensor ticks, remove float roundoff at integers
        lo,hi=np.floor(ix).astype(int),np.ceil(ix).astype(int)
        return x[lo]+(ix-lo)*(x[hi]-x[lo])
    for t,n,r in events:
        if r['Focal']!=role:
            counts['role']+=1
            continue
        a,b=[float(r[f'ICI{k}'] or 'nan') for k in (1,2)]
        if int(r['nClicks'])<3 or not (.015<=a<=1 and .015<=b<=1):
            counts['gaps']+=1
            continue
        u,d=t+shift,a+b
        left,right=u-12,u+d+4
        if left<max(0,begin) or right>min(end,(len(pitch)-1)/fs):
            counts['coverage']+=1
            continue
        if any(left<=h and right>=l for l,h in barriers):
            counts['edge']+=1
            continue
        at=(Decimal(r['TsTo'])+Decimal(str(shift)))*Decimal(str(fs))
        if (at-Decimal('0.1')*Decimal(str(fs))).to_integral_value(rounding='ROUND_CEILING')>=at:
            counts['bracket']+=1
            continue
        x=get(pitch,u+TIMES)
        z=get(depth,u-np.array([.1,5.1]))
        y=get(pitch,u+d+4)-get(pitch,u+d+2)
        if not (np.isfinite(x).all() and np.isfinite(z).all() and np.isfinite(y)):
            counts['nan']+=1
            continue
        if mode=='sparse' and t-last<18:
            counts['dense']+=1
            continue
        if mode=='alone' and np.count_nonzero(abs(starts-t)<=1)>1:
            counts['neighbour']+=1
            continue
        if prove:
            # Read only the prefix up to, but excluding, the first sample >= u.
            cut=int(at.to_integral_value(rounding='ROUND_CEILING'))
            assert np.array_equal(x,get(pitch[:cut],u+TIMES))
            assert np.array_equal(z,get(depth[:cut],u-np.array([.1,5.1])))
        prev=(t-10<=starts)&(starts<t)
        h=[d,z[0],z[0]-z[1],np.mean(x),x[-1]-np.mean(x),
           *(x[-1]-x[-1-k] for k in (10,20,50)),np.std(x),
           np.sqrt(np.mean(np.diff(x)**2)),sum(prev),sum(own&prev)]
        f=h+harmonic(x,d,mode=='fixed')
        table.append([group,tag[5:8],n,y,f,np.log(b/a)])
        counts['kept']+=1
        last=t
    assert sum(counts.values())==len(events)
    if table:
        previous=table[-1][-1]
        for row in table:
            f,ratio=row[-2:]
            p,q=f[-2:]
            f.extend([ratio,ratio*p,ratio*q,previous,previous*p,previous*q])
            previous=ratio
    return table,counts


def sample(root,modes):
    series={name:[] for name in modes}
    totals={name:Counter() for name in modes}
    for info in tables(root):
        for mode in modes:
            cases,counts=panel(info,mode,mode=='main')
            series[mode].extend(cases)
            totals[mode].update(counts)
            if mode=='main':
                print('mask',info[0],info[1],info[3],len(cases),sorted(counts.items()))
    for mode in modes:
        print('support',mode,len(series[mode]),sorted(totals[mode].items()))
    return series


COLUMNS=[list(range(k)) for k in (12,16,18,21)]+[list(range(18))+[21,22,23]]
COMPARISONS=[(2,0),(2,1),(3,2),(3,4)]


def weights(g,d):
    # Input one column per case. Each connected group weighs 1/G.
    days=Counter(d)
    labels={day:group for day,group in zip(d,g)}
    ng=Counter(labels.values())
    return np.array([1/(len(ng)*ng[k]*days[b]) for k,b in zip(g,d)])


def fit(g,d,x,y):
    w=weights(g,d)
    center=w@x
    s=np.sqrt(w@((x-center)**2))
    s[s<1e-10]=1.
    z=(x-center)/s
    y0=w@y
    beta=np.linalg.solve((z.T*w)@z+.05*np.eye(z.shape[1]),(z.T*w)@(y-y0))
    return beta/s,y0-center@(beta/s)


def evaluate(panel,exclude=None):
    eligible=[r for r in panel if r[0]!=exclude]
    g,d,n,y,x,_=map(np.array,zip(*eligible))
    errors=np.empty((len(y),5))
    for hold in sorted(set(g)):
        tr=g!=hold
        for i,cols in enumerate(COLUMNS):
            b,a=fit(g[tr],d[tr],x[tr][:,cols],y[tr])
            errors[~tr,i]=(y[~tr]-a-x[~tr][:,cols]@b)**2
    return (g,d,n,errors), weights(g,d)@errors


def gains(scores):
    return np.array([100*(1-scores[i]/scores[j]) if scores[j]>0 else np.nan
                     for i,j in COMPARISONS])


def fmt(scores):
    return ' '.join(f'{v:.6f}' for v in scores)


def describe(panel,label):
    (g,d,n,err),all_scores=evaluate(panel)
    groups=sorted(set(g))
    coverage=sum(v>=5 for v in Counter(g).values())>=5
    print(label,len(panel),'mse',fmt(all_scores),'savings',fmt(gains(all_scores)))
    wins=np.zeros(4,dtype=int)
    omits=[]
    for k in groups:
        take=g==k
        within=weights(g[take],d[take])@err[take]
        wins+=gains(within)>0
        omit=gains(evaluate(panel,k)[1])
        omits.append(omit)
        if label=='main':
            print('group',k,sum(take),fmt(within),'omit savings',fmt(omit))
    for day in sorted(set(d)):
        if label=='main':
            print('day',day,sum(d==day),fmt(err[d==day].mean(axis=0)))
    minima=np.min(omits,axis=0)
    print('wins',*wins,'min',fmt(minima),'max',fmt(np.max(omits,axis=0)))
    ok=(wins*2>len(groups)) & (minima>0) & (gains(all_scores)>=[5,5,2,0])
    print('coverage',coverage,'primary',coverage and all(ok[:2]),
          'secondary',coverage and all(ok[2:]),'worst G',n[err[:,3].argmax()],
          f'{np.sqrt(err[:,3].max()):.5f}')
    return g,d,n,err


if __name__=='__main__':
    items=sample(Path(sys.argv[1]),['main','sparse','alone','own','early','late','fixed'])
    if '--support' not in sys.argv:
        for key,cases in items.items():
            describe(cases,key)
