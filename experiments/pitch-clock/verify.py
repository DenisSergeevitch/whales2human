"""Separate Decimal and augmented-system implementation of the first test."""
import sys, csv
from pathlib import Path
import numpy as np
from collections import Counter,defaultdict
from hashlib import sha256
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[2]
DTA=Path(sys.argv[1])
EXP=ROOT/'experiments'
import runpy
from types import SimpleNamespace
s06=SimpleNamespace(**runpy.run_path(str(ROOT/'tools'/'s06.py')))
def read(file,sep=','):
    with file.open(newline='') as stream:
        return list(csv.DictReader(stream,delimiter=sep))
def check(file,checksum):
    assert sha256(file.read_bytes()).hexdigest()==checksum
checksum={f.strip():h for h,f in (line.rstrip().split(None,1) for line in (EXP/'heard-call.sha256').read_text().splitlines())}
check(DTA/'s.csv',checksum['S19A/retag.csv'])
obs=defaultdict(list)
for i,r in enumerate(read(DTA/'s.csv'),2):
    obs[r['Tag'][2:]].append((D(r['TsTo']),i,r))
members=defaultdict(set)
for path in checksum:
    if path.startswith('S06/'):
        t=path.split('_')[1][:4]
        name=Counter(r['Name'] for _,__,r in obs[t] if r['Focal']=='1.0')
        members[t[:3]].add(name.most_common(1)[0][0] if name else t)
groups={}
for day in members:
    days={day}
    for _ in range(len(members)):
        names=set.union(*(members[d] for d in days))
        days.update(d for d in members if members[d]&names)
    groups[day]=min(days)
files=read(EXP/'coda-in-progress/inputs.tsv','\t')
bounds={r['tag']:(D(r['on_whale_s'])+30,D(r['off_whale_s'])-30) for r in read(EXP/'behaviour-labels/deployments.csv')}
def make():
    for f in files:
        file=DTA/f['path']
        if not f['path'].startswith('S06/'): continue
        assert checksum[f['path']]==f['sha256']
        check(file,f['sha256'])
        code=file.name.split('prh')[0]
        tag=code[-4:]
        if tag=='115b': continue
        rec=s06.loadmat(str(file),repair=s06.KNOWN,blame='acc')
        fs=D(str(rec['fs'].item()))
        pitch=np.rad2deg(np.ravel(rec['pitch']).astype(np.float64))
        depth=np.ravel(rec['p']).astype(np.float64)
        lo,hi=bounds[code]
        hi=min(hi,D(min(len(pitch),len(depth))-1)/fs)
        jumps=s06.jumps(code)+([6432] if tag=='091a' else [])
        bad=[(D(str(a)),D(str(a))) for a in jumps]+[(D(str(a))-1,D(str(b))+1) for a,b in s06.FAULTS.get(code,[])]
        stats=Counter()
        for t,j,r in sorted(obs[tag]):
            if r['Focal']!='0.0': continue
            g1,g2=(D(r[key] or '0') for key in ('ICI1','ICI2'))
            if int(r['nClicks'])<3 or not all(x.is_finite() and D('.015')<=x<=1 for x in (g1,g2)):
                stats['gaps']+=1; continue
            d=g1+g2
            l,h=t-12,t+d+4
            if l<lo or h>hi:
                stats['bounds']+=1; continue
            if any(a<=h and b>=l for a,b in bad):
                stats['jump']+=1; continue
            def interp(x,positions):
                vals=np.array([float(fs*z) for z in positions])
                idx=vals.astype(int)
                return (1-(vals-idx))*x[idx]+(vals-idx)*x[np.minimum(idx+1,len(x)-1)]
            prior=[t-D(n)/10 for n in range(120,0,-1)]
            assert D(int(np.ceil(float(prior[-1]*fs))))<t*fs
            past=interp(pitch,prior)
            fcast=interp(pitch,[h-2,h])
            z=interp(depth,[prior[-51],prior[-1]])
            if not np.isfinite(np.r_[past,z,fcast]).all():
                stats['finite']+=1; continue
            history=[row['Focal']=='1.0' for tt,_,row in obs[tag] if t-10<=tt<t]
            H=np.array([float(d),z[1],z[1]-z[0],past.mean(),past[-1]-past.mean(),past[-1]-past[-11],past[-1]-past[-21],past[-1]-past[-51],past.std(),np.sqrt(np.mean(np.diff(past)**2)),len(history),sum(history)])
            stats['used']+=1
            yield j,tag[:3],groups[tag[:3]],float(np.log(float(g2/g1))),H,past,fcast[1]-fcast[0]
        print(code,fs, sorted(stats.items()))


rows=list(make())
line,day,group,timbre,H,past,target=map(np.array,zip(*rows))
assert len(rows)==1789
print('cases',len(rows))
deco=np.empty_like(timbre)
for dt in set(day):
    cells=day==dt
    deco[cells]=np.roll(timbre[cells],1)
n=len(day)
t=np.arange(-120,0,1)/10
w=2*np.pi*np.arange(8,31)/100
fit=np.empty((n,len(w),4))
error=np.empty((n,len(w)))
for j,omega in enumerate(w):
    design=np.column_stack([np.ones(120),t,np.cos(t*omega),np.sin(t*omega)])
    coef,_,_,_=np.linalg.lstsq(design,past.T,rcond=None)
    fit[:,j]=coef.T
    error[:,j]=np.linalg.norm(past.T-design@coef,axis=0)
def build(fixed=False):
    m=np.argmin(error,axis=1) if not fixed else np.full(n,11)
    f=w[m]
    y,sl,c,s=fit[np.arange(n),m].T
    rmse=error[np.arange(n),m]/np.sqrt(120)
    def value(k):
        x=f*(H[:,0]+k)
        return (c-1j*s)*np.exp(x*1j)
    change=value(4)-value(2)
    P=change.real
    Q=-change.imag
    A=np.column_stack([H,f/(2*np.pi),np.hypot(c,s),sl,rmse])
    F=np.column_stack([A,P,Q])
    def add(z):
        return np.column_stack([F,z,P*z,Q*z])
    return [H,A,F,add(timbre),add(deco)]
def weights(block):
    out=np.zeros(n)
    for g in set(group[block]):
        ii=group==g
        days=set(day[ii])
        for d in days:
            jj=day==d
            out[jj]=1/(np.sum(jj)*len(days))
    return out/out.sum()
def loss(models,dropped):
    allrows=group!=dropped
    result=np.full((n,len(models)),np.nan)
    G=sorted(set(group[allrows]))
    for test in G:
        tr=(group!=test)&allrows
        te=(group==test)
        p=weights(tr)[tr]
        shift=p@target[tr]
        for i,X in enumerate(models):
            mean=p@X[tr]
            scale=np.sqrt(p@(X[tr]-mean)**2)
            scale[scale<1e-10]=1.
            U=(X-mean)/scale
            matrix=np.vstack((U[tr]*np.sqrt(p[:,None]),np.sqrt(.05)*np.eye(X.shape[1])))
            rhs=np.r_[(target[tr]-shift)*np.sqrt(p),np.zeros(X.shape[1])]
            beta=np.linalg.lstsq(matrix,rhs,rcond=None)[0]
            result[te,i]=(U[te]@beta+shift-target[te])**2
        if not dropped:
            print(test,weights(te)[te]@result[te])
    if not dropped:
        for d in sorted(set(day)):
            print("dt",d,result[day==d].mean(axis=0))
        print("worst lines",line[np.argmax(result,axis=0)])
    return weights(allrows)[allrows]@result[allrows]
if __name__=='__main__':
    for flag in (False,True):
        models=build(flag)
        for omitted in ['']+sorted(set(group)):
            z=loss(models,omitted)
            print("fixed" if flag else "free","omit",omitted,z,100*(1-z[2]/z[0]),100*(1-z[2]/z[1]),100*(1-z[3]/z[2]))
