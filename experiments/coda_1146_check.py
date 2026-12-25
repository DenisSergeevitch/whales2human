"""T-1146. Recount by detection runs, vector projections and L1 trees."""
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



C,MAXAGE,LEAD,DECOY=4,7,0,0


def load_rms(m,i):
    def gravity(k):
        return math.cos(m['pitch'][k])*math.sin(m['roll'][k])
    return math.sqrt(sum((m['Aw'][k,1]-gravity(k))**2 for k in range(i-10,i))/10)


def consistent(m,j,first,last):
    mags=np.sqrt((m['Mw'][j-60:j+50]**2).sum(axis=1))
    mid=median(mags[:60])
    if not mid>0 or not np.all((mags>=.9*mid)&(mags<=1.1*mid)):
        return False
    for end,theta in ((j,first),(j+50,last)):
        y,z=m['Aw'][end-10:end,1:].sum(axis=0)
        if abs(deg(math.atan2(y,z)-math.radians(theta)))>10:
            return False
    return True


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


def past(m,j,sender=False):
    if j<60 or j>len(m['p']):
        return
    z,p,r,h=[m[k][j-60:j] for k in ('p','pitch','roll','head')]
    if not np.isfinite([z,p,r,h]).all() or max(abs(p))>math.pi/3:
        return
    if (not sender or '--strict' in sys.argv) and max(abs(r))>math.radians(150):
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
            cue=age>=2*S
            if cue:
                old_cues.add(q)
            sham=q-1 in old_cues
            if w-60*S<max(A[0],B[0]) or w+35*S>min(A[-1],B[-1]) or ambiguous(A,B,w):
                continue
            t=w+LEAD*S
            j=(t-offsets[b])//10**8
            ainfo=past(ma,(w-offsets[a])//10**8,sender=True)
            state=past(m,j)
            if not ainfo or not state:
                continue
            depth=sum(m['p'][j-10*LEAD-10:j-10*LEAD])/10
            if not (depth>=100 and ainfo[0][0]>=.2):
                continue
            sep=abs(depth-ainfo[0][0]*500)>=30
            x=state[0]+((bisect_right(B,t)-bisect_right(B,t-10*S))/15,)
            _,turn,r0,r1,total=state
            if not (ainfo[1] and turn and abs(r0)>=15 and abs(r1)>=15 and r0*r1>0):
                continue
            future=past(m,j+50)
            if not future or not np.isfinite(m['Aw'][j:j+50]).all():
                continue
            old,initial,final=[load_rms(m,h) for h in (j-10,j,j+50)]
            if not math.isfinite(old+initial+final):
                continue
            prior=4*initial<=3*old
            angle=future[3]
            check=consistent(m,j,r1,angle)
            falls=4*final<=3*initial
            stays=angle>=15 if r1>0 else angle<=-15
            y={(True,True):0,(True,False):1,(False,True):2,(False,False):3}[stays,falls]
            x+=(initial/.02,old/.02,abs(r0)/90,total/10)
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
