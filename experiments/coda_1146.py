"""T-1146. Forecast acceleration magnitude error scaled by bank and bank retention."""
import csv
import hashlib
import math
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist

S = 10**9
TAGS = {
    'sw14_119a': ('SALLY','1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48'),
    'sw14_119b': ('TBB','782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e'),
    'sw15_078b': ('NALGENE','d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef'),
    'sw15_078c': ('TWEAK','88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704'),
    'sw15_090a': ('PINCHY','3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371'),
    'sw15_090b': ('FORK','277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')}
CLICKS = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
NAMES = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PAIRS = {'sw14_119': ('a','b',187017), 'sw15_078': ('b','c',124262), 'sw15_090': ('a','b',144972)}
def verify(p, digest):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != digest:
            raise ValueError('Source mismatch '+p.name)


def load(clicks, names, motion):
    verify(clicks,CLICKS)
    verify(names,NAMES)
    with names.open() as f:
        rows = list(csv.DictReader(f))
    raw = {k: [] for k in TAGS}
    identifiers = {('"'+k+'"').encode():k for k in raw}
    with clicks.open('rb') as f:
        next(f)
        for line in f:
            _,ts,name,z = line.split()
            if name in identifiers:
                time = round(Decimal(ts.decode())*S)
                raw[identifiers[name]].append((time,float(z) if z != b'NA' else math.nan))
    result = {}
    for tag,(wearer,digest) in TAGS.items():
        assert {r['Name'] for r in rows if r['Tag']=='sw'+tag[5:]} == {wearer}
        mat = motion/(tag+'prh10.mat')
        verify(mat,digest)
        data = loadmat(mat,squeeze_me=True,variable_names=['p','pitch','roll','head','Aw','Mw','fs'])
        assert data['fs'] == 10
        t,z = map(np.array,zip(*raw[tag]))
        i = t//(S//10)
        ok = (i>=0)&(i<len(data['p']))&np.isfinite(z)
        discrepancy = np.nanmedian(abs(z[ok]-data['p'][i[ok]]))
        print('input',tag,wearer,len(t),len(np.unique(t)),int(ok.sum()),f'{discrepancy:.3f}')
        result[tag] = np.unique(t),data
    return result


def wrap(d):
    return (d+180)%360-180


def shared(a,b,q):
    x,y = [v[v.searchsorted(q-20*S,side='right'):v.searchsorted(q,side='right')] for v in (a,b)]
    d = (x[:,None]-y).ravel()
    d = np.sort(d[abs(d)<=3*S])
    high = d.searchsorted(d+4000000,side='right')
    n = max(high-np.arange(len(d)),default=0)
    return n>=4 and 5*n>=min(len(x),len(y))

C, LEAD, H, MAXAGE = 4, 0, 10, 7


def side(v,stop):
    z=slice(stop-10,stop)
    a=v['Aw'][z,1]-np.sin(v['roll'][z])*np.cos(v['pitch'][z])
    return np.sqrt(np.mean(a**2))


def magnet(v,j,r0,r1):
    m=np.linalg.norm(v['Mw'][j-60:j+50],axis=1)
    ref=np.median(m[:60])
    if not (ref>0 and np.all(abs(m-ref)<=.10*ref)):
        return False
    for i,r in ((j,r0),(j+50,r1)):
        a=v['Aw'][i-10:i].mean(axis=0)
        if abs(wrap(np.rad2deg(np.arctan2(a[1],a[2]))-r))>10:
            return False
    return True


class Row(NamedTuple):
    tag: str
    q: int
    cue: bool
    x: tuple
    a: tuple
    y: int
    before: bool
    sep: bool
    check: bool
    sham: bool


def posture(m, j, limit_roll=True):
    if j<60 or j>len(m['p']):
        return
    z,p,r,h=[m[k][j-60:j].reshape(6,10) for k in ('p','pitch','roll','head')]
    if not np.isfinite([z,p,r,h]).all() or np.abs(p).max()>np.pi/3:
        return
    if limit_roll and np.abs(r).max()>np.deg2rad(150):
        return
    z=z.mean(axis=1)
    r=np.rad2deg(r.mean(axis=1))
    h=np.angle(np.exp(1j*h).mean(axis=1),deg=True)
    turns=wrap(np.diff(h[-3:]))
    turning=turns[0]*turns[1]>0 and sum(abs(turns))>=2
    return (z[-1]/500,(z[-1]-z[0])/30,p[-1].mean(),abs(r[-1])/90,
            wrap(h[-1]-h[0])/30),turning,r,turns


def train(a,q):
    j=a.searchsorted(q,side='right')-1
    if j<6:
        return
    x=np.diff(a[j-6:j+1])
    if np.all((x[1:]>=S//5)&(x[1:]<=3*S//2)):
        return q-a[j], x[0], np.median(x[1:])/S


def opportunities(a,lo,hi):
    j=a.searchsorted(np.arange(lo,hi+1)*S,side='right')-1
    for q,i in enumerate(j,start=lo):
        if i>=6 and q*S-a[i]<MAXAGE*S:
            yield q


def cases(data,day,shift):
    left,right,cs=PAIRS[day]
    offset={day+left:0,day+right:cs*(S//100)+shift*S}
    d={k:data[k][0]+dt for k,dt in offset.items()}
    lo=(max(v[0] for v in d.values())+S-1)//S+60
    hi=min(v[-1] for v in d.values())//S-35
    out=[]
    for b,a in ((day+left,day+right),(day+right,day+left)):
        A,B=d[a],d[b]
        m,v=data[a][1],data[b][1]
        flow=Counter(grid=hi-lo+1)
        for q in opportunities(A,lo,hi):
            w=q*S
            u=train(A,w)
            if u is None:
                continue
            age,last,pace=u
            cue=age>=2*S
            earlier=train(A,w-S)
            sham=earlier is not None and 2*S<=earlier[0]<7*S
            key='cue' if cue else 'control'
            flow[key]+=1
            if shared(A,B,w):
                flow[key+'_copies']+=1
                continue
            i=(w-offset[a])//(S//10)
            j=(w-offset[b])//(S//10)
            sa=posture(m,i,limit_roll='--strict' in sys.argv)
            sb=posture(v,j+10*LEAD)
            if not sa or not sb or min(sa[0][0]*500,np.mean(v['p'][j-10:j]))<100:
                flow[key+'_history']+=1
                continue
            z1=sa[0][0]*500
            z2=v['p'][j-10:j].mean()
            if not math.isfinite(z2):
                flow[key+'_history']+=1
                continue
            sep=abs(z1-z2)>=30
            t=w+LEAD*S
            n=B.searchsorted(t,'right')-B.searchsorted(t-10*S,'right')
            x=sb[0]+(n/15,)
            ax=sa[0]+(pace,)
            _,turn,r,steps=sb
            if not (turn and sa[1] and min(abs(r[-2:]))>=15 and r[-1]*r[-2]>0):
                flow[key+'_maneuver']+=1
                continue
            old,current=side(v,j-10),side(v,j)
            if not np.isfinite([old,current]).all():
                flow[key+'_history']+=1
                continue
            prior=current<=.75*old
            x+=(current/.02,old/.02,abs(r[-2])/90,sum(abs(steps))/10)
            late=posture(v,j+50)
            if not late or not np.isfinite(v['Aw'][j:j+50]).all():
                flow[key+'_late']+=1
                continue
            end=late[2][-1]
            stay=abs(end)>=15 and r[-1]*end>0
            y=(0 if stay else 2)+int(side(v,j+50)>.75*current)
            check=magnet(v,j,r[-1],end)
            out.append(Row(b,q,bool(cue),x,ax,y,bool(prior),bool(sep),bool(check),bool(sham)))
            flow[key+'_scored']+=1
        print('flow',shift,b,dict(flow))
    return out


def baseline(test,train,shared):
    f=lambda r:r.x+r.a if shared else r.x
    X=np.array([f(r) for r in test])
    counts=np.ones((len(test),C))
    for panel in train:
        assert len(panel)>=20
        Y=np.array([f(r) for r in panel])
        classes=np.eye(C)[[r.y for r in panel]]
        for i in range(0,len(test),64):
            distances=cdist(X[i:i+64],Y,'cityblock')
            idx=distances.argsort(axis=1,kind='stable')[:,:20]
            counts[i:i+64]+=classes[idx].sum(axis=1)
    return counts/(40+C)


def update(p,src,dest,mask):
    r=p.copy()
    move=np.minimum(.05,p[:,src])*mask
    r[:,src]-=move
    r[:,dest]+=move
    return r


def forecast(rows,train):
    cue=np.array([r.cue for r in rows])
    other=np.array([r.sham for r in rows])
    p=baseline(rows,train,True)
    own=baseline(rows,train,False)
    obs=np.eye(C)[[r.y for r in rows]]
    models=(update(p,1,0,cue),p,own,update(p,0,1,cue),update(p,1,0,other))
    return np.stack([np.sum((v-obs)**2,axis=1) for v in models],axis=1)


def spaced(rows):
    last={}
    for r in rows:
        keep=r.cue and r.q-last.get(r.tag,-H)>=H
        if keep:
            last[r.tag]=r.q
        yield keep


def evaluate(data,shift):
    groups={day:cases(data,day,shift) for day in PAIRS}
    summary={}
    for day,rows in groups.items():
        errors=forecast(rows,[g for d,g in groups.items() if d!=day])
        if '--cases' in sys.argv:
            for r,e in zip(rows,errors):
                print('case',shift,r.tag,r.q,int(r.cue),r.y,int(r.before),int(r.sep),
                      int(r.check),int(r.sham),*(f'{x:.7f}' for x in e))
        cues=np.array([r.cue for r in rows])
        for mode,keep in [('cue',cues),('control',~cues),('spaced',list(spaced(rows))),
                          ('new',[r.cue and not r.before for r in rows]),
                          ('apart',[r.cue and r.sep for r in rows]),
                          ('verified',[r.cue and r.check for r in rows]),
                          ('union',[r.cue or r.sham for r in rows])]:
            sub=[r for r,yes in zip(rows,keep) if yes]
            count=[sum(r.y==k for r in sub) for k in range(C)]
            print('n',shift,day,mode,len(sub),*count)
            if len(sub):
                scores=errors[keep].mean(axis=0)
                print('loss',shift,day,mode,*(f'{x:.8f}' for x in scores))
                summary.setdefault(mode,{})[day]=scores
    for mode,d in summary.items():
        if len(d)!=3:
            continue
        for omit in (['none']+list(PAIRS) if mode=='cue' else ['none']):
            avg=np.mean([v for k,v in d.items() if k!=omit],axis=0)
            print('mean',shift,mode,omit,*(f'{x:.8f}' for x in avg),f'{avg[1]-avg[0]:.8f}')


if __name__=='__main__':
    data=load(*map(Path,sys.argv[1:4]))
    for shift in (0,-1,1):
        evaluate(data,shift)
