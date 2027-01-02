"""Descriptive statistics only. Functions that compute estimates never see world labels."""
from pathlib import Path
import numpy as np
from itertools import product
import sys, hashlib, csv, json
D=Path(__file__).resolve().parent


def passive(data):
    x,e,f,y=data.astype(float).T
    X=np.column_stack([np.ones(len(x)),x,e,f])
    def risk(k,split):
        train=X[:split,:k]
        coef=np.linalg.lstsq(train,y[:split],rcond=None)[0]
        start=split if split<len(x) else 0
        pred=X[start:,:k]@coef
        assert np.all((0<=pred)&(pred<=1))
        return np.mean((y[start:]-pred)**2)
    linear=risk(3,len(x))-risk(4,len(x))
    holdout=risk(3,len(x)//2)-risk(4,len(x)//2)
    info=matched=0.
    for a,b in product((-1,1),repeat=2):
        take=(x==a)&(e==b)
        mu=y[take].mean()
        for u in (-1,1):
            sel=take&(f==u)
            assert sel.any()
            prob=y[sel].mean()
            matched+=u*prob*take.mean()
            info+=sel.mean()*(prob*np.log2(prob/mu)+(1-prob)*np.log2((1-prob)/(1-mu)))
    assert info>=0 and linear>=0
    limits=[max(abs(matched)-b,0.) for b in (0.,.1,.2,.3)]
    return [linear,holdout,info,matched,*limits]


def moments(data):
    # Index a given intervention inside each randomized block.
    i=data[:,:,:,0].argsort(axis=2)
    def column(k):
        return np.take_along_axis(data[:,:,:,k],i,axis=2).astype(float).transpose(2,0,1)
    f,r,y=[column(k) for k in (1,2,3)]
    orig,muted,late,reverse,loud,other=y
    p=(orig+reverse)/2-muted
    q=f[0]*(orig-.5)-f[3]*(reverse-.5)
    first=(f[0]*r[0]-f[3]*r[3]).mean(1)
    ratio=np.divide(q.mean(1),first,out=np.full(len(data),np.nan),where=np.abs(first)>=.1)
    return np.column_stack((p.mean(1),p.std(1,ddof=1)/np.sqrt(p.shape[1]),
        q.mean(1),q.std(1,ddof=1)/np.sqrt(q.shape[1]),first,ratio,y.mean(2).T))


def main(folder):
    a=np.load(D/'passive.npy')
    assert all(hashlib.sha256(z.tobytes()).hexdigest()==r['sha256']
        for z,r in zip(a,json.loads((D/'passive.json').read_text())))
    rows=[passive(q) for q in a]
    assert rows[1]==rows[3]
    with (D/'observational.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('world linear_gain held_gain conditional_bits matched remain0 remain10 remain20 remain30'.split())
        for i,z in enumerate(rows):
            out.writerow([i+1,*z])
    allstats=[]
    with (D/'contrasts.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(('world stress P seP Q seQ first_stage wald original mute late inverted louder other').split())
        for doc in json.loads((D/'assignments.json').read_text()):
            w,s=doc['world'],doc['stress']
            path=Path(folder)/f'r{w}_{s}.npy'
            assert hashlib.sha256(path.read_bytes()).hexdigest()==doc['sha256']
            d=np.load(path,mmap_mode='r')
            vals=np.vstack([moments(d[i:i+100]) for i in range(0,len(d),100)])
            assert vals.shape==(2000,12) and np.isfinite(vals).all()
            assert int(vals[:,6:].sum()*1024)==doc['events']
            assert np.allclose(vals[:,0],.5*(vals[:,6]+vals[:,9])-vals[:,7])
            assert np.max(np.abs(vals[:,4]-(1.458 if s else 2)))<.2
            allstats.append(vals)
            out.writerow([w,s,*vals.mean(0)])
    np.save(D/'moments.npy',np.array(allstats))
    print("PASS 10 passive comparisons, 20 intervention settings, 40000 contrasts and first stages")

if __name__=='__main__':main(sys.argv[1])
