"""Run in the same working directory as check.py with the two verified inputs."""
import csv
import math
import numpy as np
from check import extract
from scipy.stats import t


def predictive(y,indices):
    # Integrate both scale and state. Use normalized Student densities.
    f=np.ones((7,64))
    parity=np.ones(7)
    s=2.**np.arange(-2,5)
    mass=[]
    for path in range(64):
        k=path.bit_count()
        mass.append(sum(p**k*(1-p)**(6-k) for p in (.25,.5,.75,.9))/4)
    loc=np.zeros(64,int)
    seen=np.zeros((64,2),int)
    seen[:,1]=-1
    row=np.arange(64)
    history=[]
    for i in range(1,7):
        loc^=(row>>(i-1))&1
        j=seen[row,loc]
        d=y[i]-y[np.where(j<0,i-1,j)]
        widths=s[:,None]*np.where(j<0,8,1)
        f*=2/(math.pi*math.sqrt(3)*widths*(1+(d/widths)**2/3)**2)
        seen[row,loc]=i
        last=next((j for j in range(i-1,-1,-1) if (indices[i]-indices[j])%2==0),None)
        sd=8*s if last is None else s*math.sqrt((indices[i]-indices[last])/2)
        parity*=t.pdf(y[i]-y[i-1 if last is None else last],3,scale=sd)
        history.append([f.sum(axis=0)@mass,parity.sum(),f[:,0].sum()])
    return np.log(np.divide(history[-1],history[-2]))


def run(rev):
    with open('s.csv') as f:
        starts={i:float(r['TsTo']) for i,r in enumerate(csv.DictReader(f),2)}
    with open(str(rev)+'main') as f:
        masks=[]
        for header in f:
            date,n,m=header.split()
            times=np.array([starts[int(next(f).split()[0])] for _ in range(int(n))])
            for _ in range(int(m)):
                ids=np.array(list(map(int,next(f).split())))
                masks.append((ids,times[ids]))
    out=extract(rev,'main')
    scores=np.loadtxt('g%dmain'%rev,usecols=range(3,8))
    extra=[]
    for (idx,x),(_,_,_,_,_,lag) in zip(masks,out,strict=True):
        y=np.array(lag)
        flex,parity,one=predictive(y,idx)
        z=y[:-1]
        level=z.mean()
        u=x-x[:-1].mean()
        ss=u[:-1]@u[:-1]
        b=(z-level)@u[:-1]/ss
        r=z-level-b*u[:-1]
        sd0=z.std(ddof=1)*math.sqrt(7/6)
        sd1=math.sqrt((r@r)/4*(7/6+u[-1]**2/ss))
        def gain(df,mu,sd):
            return flex-t.logpdf(y[-1],df,loc=mu,scale=sd) if sd>0 else np.nan
        extra.append([flex-one,flex-parity,gain(5,level,sd0),gain(4,level+b*u[-1],sd1)])
    extra=np.array(extra)
    assert np.max(abs(scores[:,0]-extra[:,0]))<1e-8
    vals=np.column_stack([scores,extra[:,1:]])
    days=np.array([r[0] for r in out])
    contiguous=np.array([w[-1]-w[0]==6 for w,x in masks])
    def fmt(v):return ' '.join('%+.5f'%z for z in v)
    print('direction',rev,'abstain',np.isnan(vals).sum(0))
    for label,mask in [('all',days!=''),('consecutive',contiguous),('skipped',~contiguous)]:
        print(label,mask.sum())
        by=[]
        for d in sorted(set(days[mask])):
            sub=vals[(days==d)&mask]
            by.append(np.nanmean(sub,axis=0))
            print(d,len(sub),fmt(by[-1]))
        print('equal',fmt(np.mean(by,axis=0)))
        if label=='all':
            for k,d in enumerate(sorted(set(days))):
                print('omit',d,fmt(np.mean(by[:k]+by[k+1:],axis=0)))


for direction in range(2):run(direction)
