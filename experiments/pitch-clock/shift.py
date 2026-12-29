"""Fixed-case displacement controls. Exploratory, after mask comparison."""
from pathlib import Path
from collections import Counter
import runpy
import sys
import numpy as np

sel=runpy.run_path(str(Path(__file__).with_name('selection.py')))
s=sel['s']
freq,pinv,design,times=[s[k] for k in ['FREQ','PINV','DESIGN','TIMES']]


def read(series,t,fs):
    k=np.round(t*fs,9)
    a,b=np.floor(k).astype(int),np.ceil(k).astype(int)
    return series[a]+(k-a)*(series[b]-series[a])


def batch(bundle,shift,rows):
    tag,group,events,fs,pitch,depth,bounds,barriers=bundle
    starts={i:t for t,i,_ in events}
    d,prior,own=np.array([np.array(r[4])[[0,10,11]] for r in rows]).T
    ratio=np.array([r[5] for r in rows])
    t=np.array([starts[r[2]] for r in rows])
    n=len(rows)
    out=np.empty((len(shift),n,22))
    for start in range(0,len(shift),32):
        chunk=shift[start:start+32]
        u=(t+chunk[:,None]).ravel()
        k=len(chunk)
        a=np.tile(d,k)
        x=read(pitch,u[:,None]+times,fs)
        z=read(depth,u[:,None]-np.array([.1,5.1]),fs)
        y=read(pitch,u+a+4,fs)-read(pitch,u+a+2,fs)
        mean=x.mean(1)
        coef=pinv@x.T
        rms=np.array([np.mean((x-(m@b).T)**2,axis=1) for m,b in zip(design,coef)])
        j=rms.argmin(0)
        ix=np.arange(len(j))
        _,slope,c,v=coef[j,:,ix].T
        f=freq[j]
        angle=2*np.pi*f*(a+np.array([2.,4.])[:,None])
        dc=np.diff(np.cos(angle),axis=0)[0]
        ds=np.diff(np.sin(angle),axis=0)[0]
        p,q=c*dc+v*ds,-c*ds+v*dc
        r=np.tile(ratio,k)
        features=np.stack([a,z[:,0],z[:,0]-z[:,1],mean,x[:,-1]-mean,
                           *(x[:,-1]-x[:,-1-h] for h in (10,20,50)),np.std(x,1),
                           np.sqrt(np.mean(np.diff(x,axis=1)**2,axis=1)),
                           np.tile(prior,k),np.tile(own,k),f,np.hypot(c,v),
                           slope,np.sqrt(rms[j,ix]),p,q,r,p*r,q*r,y],axis=1)
        out[start:start+k]=features.reshape(k,n,-1)
    return out


def extended(bundle,i,t,d):
    _,_,events,fs,pitch,depth,(begin,end),barriers=bundle
    a,b=t-72,t+d+64
    if a<max(begin,0) or b>min(end,(len(pitch)-1)/fs):
        return False
    if any(a<=v and b>=u for u,v in barriers):
        return False
    lo,hi=int(np.floor(a*fs)),int(np.ceil(b*fs))+1
    return all(np.all(np.isfinite(v[lo:hi])) for v in (pitch,depth))


def collect(root,shift):
    groups,days,numbers,blocks=[],[],[],[]
    query=sel['masks'](root)
    for bundle in s['tables'](root):
        starts={i:t for t,i,_ in bundle[2]}
        base=[r for r in s['panel'](bundle,'main')[0] if query(r[2])['by3']]
        rows=[r for r in base if extended(bundle,r[2],starts[r[2]],r[4][0])]
        print('fixed',bundle[0],len(base),len(rows),flush=True)
        if not rows:
            continue
        a=batch(bundle,shift,rows)
        for offset,mode in [(-.5,'early'),(0,'main'),(.5,'late')]:
            if offset in shift:
                cmp={r[2]:r[4][:21]+[r[3]] for r in s['panel'](bundle,mode)[0]}
                ref=[cmp[r[2]] for r in rows]
                np.testing.assert_allclose(a[shift==offset][0],ref,atol=1e-7,rtol=1e-9)
        blocks.append(a)
        for g,d,n,*_ in rows:
            groups.append(g)
            days.append(d)
            numbers.append(n)
    print('fixed total',len(groups),sorted(Counter(groups).items()))
    return np.array(groups),np.array(days),np.array(numbers),np.concatenate(blocks,1)


def score(panel,g,d,verify=False):
    # All draws have the same supports and hierarchy. Fit using training rows only.
    x,y=panel[:,:-1],panel[:,-1]
    w=s['weights'](g,d)
    mse=np.zeros(4)
    for hold in sorted(set(g)):
        train=g!=hold
        t=w[train]/w[train].sum()
        u=x[train]
        center=t@u
        scale=np.sqrt(t@((u-center)**2))
        scale[scale<1e-10]=1
        z=(x-center)/scale
        y0=t@y[train]
        gram=(z[train].T*t)@z[train]+.05*np.eye(21)
        cross=(z[train].T*t)@(y[train]-y0)
        for j,k in enumerate([12,16,18,21]):
            b=np.linalg.solve(gram[:k,:k],cross[:k])
            mse[j]+=w[~train]@((y[~train]-y0-z[~train,:k]@b)**2)
    if verify:
        alt=sel['calc']((g,d,np.arange(len(g)),y,x),np.ones(len(g),bool),False)[0]
        np.testing.assert_allclose(mse,alt,atol=1e-9,rtol=1e-10)
        print('MSE',s['fmt'](mse))
    return sel['save'](mse)


def compare(scores,zero,name):
    print(name,len(scores),'at least as good',*(scores>=zero).sum(0),
          'median',s['fmt'](np.median(scores,0)),'best',s['fmt'](scores.max(0)))


def main(root,pilot):
    grid=np.arange(-600,601,10 if pilot else 1)
    g,d,n,panels=collect(root,grid/10)
    scores=np.array([score(a,g,d,i in (-5,0,5)) for a,i in zip(panels,grid)])
    zero=scores[grid==0][0]
    for i in [-5,0,5]:
        if i in grid:
            print('offset',i/10,s['fmt'](scores[grid==i][0]))
    for k in [1,120]:
        take=np.abs(grid)>=k
        compare(scores[take],zero,'both')
        compare(scores[grid<=-k],zero,'earlier')
        compare(scores[grid>=k],zero,'later')
    if pilot:
        return
    whole=(grid%10==0)&(grid!=0)
    compare(scores[whole],zero,'whole')
    groups=sorted(set(g))
    rng=np.random.default_rng(3797)
    picks=rng.choice(np.flatnonzero(abs(grid)>=120),size=(2000,len(groups)))
    index=np.array([groups.index(v) for v in g])
    cases=np.arange(len(n))
    random=np.array([score(panels[row[index],cases],g,d) for row in picks])
    compare(random,zero,'asynchronous')


if __name__=='__main__':
    main(Path(sys.argv[1]),'--pilot' in sys.argv)
