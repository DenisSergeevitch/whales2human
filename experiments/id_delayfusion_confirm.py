"""Fixed training cutoff with optional early and late signal vetoes."""
from pathlib import Path
import sys
import numpy as np


def singleton():
    def measure(base,r,p,seeds,lags,t,start):
        residual = receiver.measure(base,r,p,seeds,lags,t,start)[0]
        k = next(iter(seeds))
        gate.audio_dir = base.name
        def get(u):
            return gate.describe(r['first'],r['first_sha256'],u+start-(int(r['offset'])-51))
        q = get(t)
        v = np.stack([get(u) for u in seeds[k]])
        features = model.features(v[:,:12],q[:12])+model.features(v[:,12:],q[12:])
        return features+[np.log(len(v)),k in lags,residual[7],residual[0]]
    split,names,_,y,features = map(np.array,zip(*first.examples(root,ble,lag,measure,True)))
    with np.load(root/'longgap.npz') as z:
        a = z['split']=='SAV'
        x,ok = z['x'][a],z['ok'][a]
        b = np.zeros((len(y),*x.shape[1:]))
        b[:,0] = features[:,:13]
        valid = np.zeros(b.shape[:2],bool)
        valid[:,0] = True
        p = model.fit(np.concatenate([x,b]),np.vstack([ok,valid]),np.r_[z['y'][a],y],
                      np.arange(len(x)+len(b))<len(x))[len(x):,0]
    return np.c_[np.log(p/(1-p)),features[:,13:]],split,names,y


def report(x,y,names,split,masked,ok,local):
    z = np.dstack([x[:,:,:3],np.load(residual)[:,:,0]])
    b,s,f,target = singleton()
    n = len(y)
    z = np.concatenate([z,np.zeros((len(b),*z.shape[1:]))])
    z[n:,0] = b
    valid = np.zeros((len(b),ok.shape[1]),bool)
    valid[:,0] = True
    ok = np.vstack([ok,valid])
    split,names,y = np.r_[split,s],np.r_[names,f],np.r_[y,target]
    masked = np.r_[masked,np.zeros(len(b),bool)]
    multi = np.arange(len(y))<n
    day = np.array([a.split('.')[1][:8] for a in names])
    original = split=='transfer'
    print('set group day rule known outside calls correct outside_calls masked_calls')
    for sample in ['transfer','interior']:
        use = split==sample
        scores = np.zeros_like(ok,dtype=float)
        issued = np.zeros(len(y),bool)
        for d in (sorted(set(day[use])) if sample=='transfer' else [None]):
            train = original & multi
            test = use.copy()
            if d:
                train &= day!=d
                test &= day==d
            p = model.fit(z,ok,y,train)
            cutoff = np.quantile(p[train&~masked].max(1),.70)
            scores[test] = p[test]
            issued[test] = p[test].max(1)>=cutoff
        pred = scores.argmax(1)
        for group,mask in [('multi',multi),('single',~multi)]:
            for d in ['all'] + sorted(set(day[use&mask])):
                sel = use & mask & ((day==d)|(d=='all'))
                real = sel & ~masked
                for rule,j in [('none',0),('early',1),('both',2)]:
                    calls = issued & sel
                    if j:
                        calls &= z[np.arange(len(y)),pred,j]>0
                    c = calls & real
                    print(sample,group,d,rule,(real&(y>=0)).sum(),(real&(y<0)).sum(),
                          c.sum(),(c&(pred==y)).sum(),(c&(y<0)).sum(),(calls&masked).sum())


if __name__ == '__main__':
    anchor,src,ble,lag,mono,root,cache,residual = map(Path,sys.argv[1:])
    sys.path[:0] = [str(d.resolve()) for d in (Path(__file__).parent,anchor,src,ble,lag,mono)]
    import id_delayfusion as first
    import id_delayfusion_wave as wave
    import id_delayfusion_receiver as receiver
    import id_oneanchor as one
    import id_crossmono_repeat
    import id_longgap as model
    import id_lagtag as tag
    import id_lagtag_gate as gate
    first.one,first.gate,first.tag = one,gate,tag
    one.repeat = id_crossmono_repeat
    receiver.wave = wave
    gate.folder = root
    with np.load(cache) as data:
        report(**data)
