"""Fit only on non-bout targets in 2023. Resample contributions of whole weeks."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import csv
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import data

FIXED = np.array([[1.,0.],[0.,1.],[0.,0.]])
NAMES = ('learned','last','earlier','neither')
STATES = ['both zero','low fall','low equal','low rise','high fall','high equal','high rise']


def group(cases):
    weeks = sorted({c.wk for c in cases})
    return [[c for c in cases if c.wk==w] for w in weeks]


def bridge(cases, control, parent=None):
    x = np.sum([c.cue for c in cases],axis=0)
    if parent is not None:
        x[2] = sum(c.parent[parent] for c in cases)
    y = np.sum([c.controls.mean(0) if control else c.uniform for c in cases],axis=0)
    return 100*(x[2]*y[:2]/(x[:2]*y[2])-1)


def differences(c):
    return c.cue-c.controls.mean(axis=0)


def moments(c):
    d=c.residuals
    return d.T@d/len(d)


def fit(mat):
    return np.linalg.solve(mat[...,:2,:2],mat[...,:2,2,None])[...,0]


def weights(b):
    # Dotting this vector with the three differences gives the prediction error.
    fixed=np.broadcast_to(FIXED,(*b.shape[:-1],3,2))
    models=np.concatenate([b[...,None,:],fixed],axis=-2)
    return np.concatenate([-models,np.ones_like(models[...,0:1])],axis=-1)


def pack(cases):
    # All entries add across cases before normalization.
    mat=sum(moments(c) for c in cases)
    return np.r_[mat.ravel(),sum(differences(c) for c in cases),
                 sum(c.cue[2] for c in cases),len(cases)]


def evaluate(blocks, v):
    m=blocks[...,:9].reshape(*blocks.shape[:-1],3,3)
    n=blocks[...,13,None]
    mse=((v@m)*v).sum(-1)/n
    error=(v*blocks[...,None,9:12]).sum(-1)
    expected=blocks[...,12,None]-error
    change=np.divide(100*error,expected,out=np.full_like(error,np.nan),where=expected>0)
    return mse,change,error/n/20


def resample(training, test):
    rng=np.random.default_rng(327427)
    train=np.array([pack(g)[:9] for g in group(training)])
    cases=np.array([pack(g) for g in group(test)])
    def totals(x):
        index=rng.integers(len(x),size=(9999,len(x)))
        # Convert a draw into multiplicities. Never resample individual tracks.
        count=np.zeros((len(index),len(x)),int)
        np.add.at(count,(np.arange(len(index))[:,None],index),1)
        return count@x
    cross=totals(train).reshape(-1,3,3)
    blocks=totals(cases)
    valid=np.linalg.matrix_rank(cross[:,:2,:2])==2
    betas=fit(cross[valid])
    values=evaluate(blocks[valid],weights(betas))
    ok=np.isfinite(betas).all(axis=1)
    for x in values:
        ok &= np.isfinite(x).all(axis=1)
    print('bootstrap attempted / full rank / finite',len(valid),valid.sum(),ok.sum())
    return betas[ok], *(x[ok] for x in values)


def state(x):
    l,e = x[:2]
    return 0 if l==e==0 else 2+3*int(l>=8)+int(l>e)-int(l<e)


def display(x):
    return ' '.join(f'{v:.6f}' if np.isfinite(v) else 'unavailable' for v in x)


def describe(cases, v):
    raw=np.array([c.residuals.mean(0) for c in cases])
    d=np.array([differences(c) for c in cases])
    expected=np.array([c.cue[2] for c in cases])[:,None]-d@v.T
    mse,ratio,rate=evaluate(pack(cases),v)
    print('control MSE',display(mse))
    print('signed control residual',display(v@raw.mean(0)))
    print('onset ratio (%)',display(ratio),'per second',display(rate))
    print('negative individual expectations',*(expected<0).sum(0))
    return mse,ratio,rate


def transport(cases, v):
    # Each case is one vote in a state it contains, even if it has many anchors.
    cue=Counter(state(c.cue) for c in cases)
    pools=[[] for _ in STATES]
    outside=unmatched=0
    for c in cases:
        x=c.controls[:,:2]
        outside+=int(np.any((c.cue[:2]<x.min(0)) | (c.cue[:2]>x.max(0))))
        s=np.array([state(u) for u in c.controls])
        unmatched+=int(state(c.cue) not in s)
        for k in np.unique(s):
            errors=c.residuals[s==k]@v.T
            pools[k].append(((errors**2).mean(0),errors.mean(0)))
    print('cue count outside own coordinate ranges / missing own state',outside,unmatched)
    print('state / cues / control cases / MSE / signed residual')
    total=np.zeros((2,len(v)))
    for k, pool in enumerate(pools):
        means=np.mean(pool,axis=0) if pool else np.full_like(total,np.nan)
        print(STATES[k],cue[k],len(pool),display(means[0]),'/',display(means[1]))
        if cue[k]:
            total+=means*(cue[k]/len(cases))
    print('weighted by cue state',display(total[0]),'/',display(total[1]))
    return total[0]


def bounds(x):
    return np.percentile(x,[2.5,97.5],axis=0)


def uncertainty(mse, weighted, test, training):
    coef, errors, changes, speeds = resample(training,test)
    if not len(coef):
        return 'insufficient'
    print('weights 95% lower / upper',*(display(x) for x in bounds(coef)))
    gains=errors[:,1:]-errors[:,0:1]
    lb,ub=bounds(gains)
    print('control MSE saving %, versus last, earlier, neither',display(100*(1-mse[0]/mse[1:])))
    print('absolute saving 95% lower / upper',display(lb),'/',display(ub))
    for name,x in [('change in %',changes),('clicks/s',speeds)]:
        print(name,'95% lower / upper',display(bounds(x)[0]),'/',display(bounds(x)[1]))
        lo,hi=bounds(x[:,:1]-x[:,1:])
        print('learned minus fixed 95% lower / upper',display(lo),'/',display(hi))
    if (len(training)<100 or len(test)<200 or len(group(test))<12 or
            len({c.year for c in test})!=2 or not np.isfinite(weighted).all() or len(coef)!=9999):
        return 'insufficient'
    if (np.all(mse[0]<=.95*mse[1:]) and np.all(lb>0) and np.all(weighted[0]<weighted[1:])):
        return 'supported for control times'
    return 'failed here'


def deletions(cases, v, each):
    groups=group(cases)
    sums=np.array([pack(g) for g in groups])
    error,ratio,rate=evaluate(sums.sum(0)-sums,v)
    gain=error[:,1:]-error[:,0:1]
    if each:
        print('omitted UTC week, MSE savings, learned onset % and clicks/s')
        for g,r,e,y in zip(groups,gain,ratio,rate):
            print(g[0].wk,display(r),display([e[0],y[0]]))
    print('week deletion saving min / max',display(gain.min(0)),'/',display(gain.max(0)))
    print('week deletion onset % min / max',display(ratio.min(0)),'/',display(ratio.max(0)))
    print('week deletion clicks/s min / max',display(rate.min(0)),'/',display(rate.max(0)))


def recount(seasons):
    selected={}
    conflict=set(c.wk for c in seasons[2023]) & {c.wk for y in [2022,2024] for c in seasons[y]}
    print('weeks shared across splits',len(conflict))
    for year,cases in seasons.items():
        use=[c for c in cases if year!=2023 or c.wk not in conflict]
        picks=[c for c in use if c.state()=='keep']
        selected[year]=picks
        print(year,'cases',len(cases),'screen',sorted(Counter(c.state() for c in use).items()),
              'weeks',len(group(picks)),'dates',len({c.name.split('.')[1][:8] for c in picks}),
              'onsets',len({(c.name,c.start) for c in picks}),'targets',sum(len(c.controls) for c in picks))
    for year in [2022,2023,2024,'test']:
        a,b=(seasons[year],selected[year]) if year!='test' else (
            seasons[2022]+seasons[2024],selected[2022]+selected[2024])
        print(year,'ratios last / earlier (%) original, retained, quiet',
              display(bridge(a,False)),display(bridge(b,False)),display(bridge(b,True)))
        for p in (0,1):
            if not np.array_equal(bridge(a,False,p),bridge(a,False)):
                print('float clock',p,display(bridge(a,False,p)))
    return selected


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--each',action='store_true',help='show every test-week omission')
    parser.add_argument('--rows',type=Path,help='optional new local file for an independent count')
    args=parser.parse_args()
    seasons=data()
    if args.rows:
        with args.rows.open('x',newline='') as f:
            out=csv.writer(f)
            out.writerow('season recording start_cs listener state n L E Y'.split())
            for cases in seasons.values():
                for c in cases:
                    out.writerow([c.year,c.name,c.start,c.listener,c.state(),len(c.controls),*c.cue])
    retained=recount(seasons)
    train=retained[2023]
    test=retained[2022]+retained[2024]
    cross=sum(moments(c) for c in train)
    if np.linalg.matrix_rank(cross[:2,:2])!=2:
        print('insufficient training rank')
        return
    b=fit(cross)
    v=weights(b)
    print('2023 coefficients L E',display(b))
    print('order',*NAMES)
    for key,cases in [('2022',retained[2022]),('2024-25',retained[2024]),
                      ('without another bout', [c for c in test if not c.mix]),('combined',test)]:
        print(key,len(cases),'weeks',len(group(cases)))
        mse,ratio,rate=describe(cases,v)
    weighted=transport(test,v)
    decision=uncertainty(mse,weighted,test,train)
    deletions(test,v,args.each)
    print('primary decision',decision)


if __name__=='__main__':
    main()
