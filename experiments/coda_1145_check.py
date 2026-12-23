"""T-1145. Recount by detection runs, vector projections and L1 trees."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree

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


def fetch(clacks,identifiers,mats):
    def verify(path,expected):
        h = hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(1<<20), b''):
                h.update(chunk)
        if h.hexdigest()!=expected:
            raise ValueError('Input mismatch')
    verify(identifiers,NAMES)
    verify(clacks,CLICKS)
    tracks = {}
    with identifiers.open() as f:
        names = defaultdict(set)
        for row in csv.DictReader(f):
            names[row['Tag'][2:]].add(row['Name'])
    for tag,(name,digest) in TAGS.items():
        assert names[tag[-4:]] == {name}
        path = mats/(tag+'prh10.mat')
        verify(path,digest)
        mat = loadmat(path,squeeze_me=True,variable_names=['p','pitch','head','Aw','Mw','roll','fs'])
        assert mat['fs']==10
        tracks[tag] = (set(),mat)
    with clacks.open() as f:
        next(f)
        for line in f:
            fields = line.split()
            tag = fields[2].strip('"')
            if tag in tracks:
                tracks[tag][0].add(round(float(fields[1])*S))
    return {k:(sorted(v),d) for k,(v,d) in tracks.items()}


def ambiguous(times,other,q):
    first = times[bisect_right(times,q-20*S):bisect_right(times,q)]
    second = other[bisect_right(other,q-20*S):bisect_right(other,q)]
    waits = sorted(abs_diff for x in first for y in second
                   if abs(abs_diff:=x-y)<=3000000000)
    required = max(4,math.ceil(min(len(first),len(second))/5))
    return any(b-a <= 4000000 for a,b in zip(waits,waits[required-1:]))



C,MAXAGE,LEAD,DECOY=3,1,5,2
MAG=True
taper=.5-.5*np.cos(2*np.pi*np.arange(300)/299)
basis=np.exp(-2j*np.pi*np.outer(np.arange(4,19),np.arange(300))/300)*taper


def periodic(m,i):
    sl=slice(i-300,i)
    a=m['Aw'][sl,2]-np.prod(np.cos([m['pitch'][sl],m['roll'][sl]]),axis=0)
    raw=np.column_stack((a,m['Mw'][sl]))
    if not np.isfinite(raw).all():
        return
    z=raw-np.mean(raw,axis=0)
    power=np.square(np.abs(basis@z))
    k=np.argmax(power[:,0])
    rms=np.linalg.norm(z[:,0])/math.sqrt(len(a))
    flag=rms>0 and 5*power[k,0]>=sum(power[:,0])
    if MAG:
        flag=flag and abs(k-power[:,1:].sum(axis=1).argmax())<=2
    return (int(k)+4,2*math.sqrt(power[k,0])/sum(taper),rms,int(flag))


def classify(old,new):
    if old[3]*new[3]==0:
        return 2
    return int(not (new[0]-old[0]>=2 and new[1]/old[1]<=.9 and .75<=new[2]/old[2]<=1.25))


def seeds(times):
    # One pass from each qualifying run to the next mark.
    good=0
    for i in range(1,len(times)):
        dt=times[i]-times[i-1]
        good=good+1 if 2*S<=10*dt<=15*S else 0
        if good<5 or i<6:
            continue
        start=times[i]
        stop=min(times[i+1] if i+1<len(times) else start+7*S,start+MAXAGE*S)
        pace=median([times[k]-times[k-1] for k in range(i-4,i+1)])/S
        for q in range((start+S-1)//S,(stop+S-1)//S):
            yield q,q*S-start,times[i-5]-times[i-6],pace


def deg(x):
    return math.degrees(math.atan2(math.sin(x),math.cos(x)))


def past(m,j):
    if j<60 or j>len(m['p']):
        return
    z,p,r,h=[m[k][j-60:j] for k in ('p','pitch','roll','head')]
    if not np.isfinite([z,p,r,h]).all():
        return
    if '--strict' in sys.argv and (max(abs(p))>math.pi/3 or max(abs(r))>math.radians(150)):
        return
    means=[math.atan2(sum(np.sin(x)),sum(np.cos(x))) for x in np.split(h,6)]
    d1,d2=deg(means[-1]-means[-2]),deg(means[-2]-means[-3])
    z0,z1=sum(z[:10])/10,sum(z[-10:])/10
    r0,r1=[math.degrees(sum(x)/10) for x in np.split(r[-20:],2)]
    turn=abs(d1)+abs(d2)
    return ((z1/500,(z1-z0)/30,sum(p[-10:])/10,abs(r1)/90,deg(means[-1]-means[0])/30),
            (d1*d2>0 and turn>=2),r0,r1,turn)


def collect(records,day,shift):
    l,r,cs=PAIRS[day]
    offsets={day+l:0,day+r:cs*10**7+shift*S}
    events={k:[t+dt for t in records[k][0]] for k,dt in offsets.items()}
    found=[]
    for b,a in ((day+l,day+r),(day+r,day+l)):
        A,B=events[a],events[b]
        ma,m=records[a][1],records[b][1]
        old_cues=set()
        for q,age,gap,pace in seeds(A):
            w=q*S
            cue=2*S<=gap<=30*S
            if not cue and (q%10 or gap*10<2*S or gap*10>15*S):
                continue
            sham=cue
            if w-60*S<max(A[0],B[0]) or w+35*S>min(A[-1],B[-1]) or ambiguous(A,B,w):
                continue
            t=w+LEAD*S
            j=(t-offsets[b])//10**8
            ainfo=past(ma,(w-offsets[a])//10**8)
            state=past(m,j)
            if not ainfo or not state:
                continue
            depth=sum(m['p'][j-10*LEAD-10:j-10*LEAD])/10
            if not (depth>=100 and ainfo[0][0]>=.2):
                continue
            sep=abs(depth-ainfo[0][0]*500)>=30
            x=state[0]+((bisect_right(B,t)-bisect_right(B,t-10*S))/15,)
            if j<600 or j+300>len(m['p']):
                continue
            pre,current,post=[periodic(m,h) for h in (j-300,j,j+300)]
            if None in (pre,current,post):
                continue
            y=classify(current,post)
            prior=classify(pre,current)==0
            check=y in (0,1)
            x+=tuple(a/b for a,b in zip(current,(10,.02,.02,1)))
            found.append((b,q,cue,y,prior,sep,check,sham,x,ainfo[0]+(pace,)))
    return found


def preds(rows,panels,both):
    def feature(row):
        return row[-2]+(row[-1] if both else ())
    points=[feature(r) for r in rows]
    counts=np.ones((len(rows),C))
    for panel in panels:
        coords=[feature(r) for r in panel]
        tree=cKDTree(coords)
        dist,idx=tree.query(points,k=21,p=1)
        for i,ids in enumerate(idx):
            if abs(dist[i,20]-dist[i,19])<1e-10:
                ids=sorted(range(len(panel)),key=lambda j:sum(abs(a-b) for a,b in zip(points[i],coords[j])))
            for j in ids[:20]:
                counts[i,panel[j][3]]+=1
    return counts/(40+C)


def report(records,shift):
    groups={k:collect(records,k,shift) for k in PAIRS}
    for day,rows in groups.items():
        train=[v for k,v in groups.items() if day!=k]
        shared,own=[preds(rows,train,both) for both in [True,False]]
        for row,p,b in zip(rows,shared,own):
            tag,q,cue,y,prior,sep,check,sham,x,a=row
            def loss(u,flag=False,src=1,dest=0):
                v=list(u)
                if flag:
                    d=min(v[src],.05)
                    v[dest]+=d
                    v[src]-=d
                return sum((value-int(k==y))**2 for k,value in enumerate(v))
            errors=[loss(p,cue),loss(p),loss(b),loss(p,cue,0,1),loss(p,sham,1,DECOY)]
            print('case',shift,tag,q,int(cue),y,int(prior),int(sep),
                  int(check),int(sham),*(f'{e:.7f}' for e in errors))


if __name__=='__main__':
    records=fetch(*map(Path,sys.argv[1:4]))
    for shift in (0,-1,1):
        report(records,shift)
    for MAG,LEAD in ((False,5),(True,0)):
        report(records,0)
