"""One channel and no observations in the gap. Train at another station."""
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, logsumexp
import soundfile as sf


@lru_cache(maxsize=1)
def read(name, digest):
    path = root/('ADEON' if name in sav_names else ('dual-audio' if (root/'dual-audio'/name).exists() else 'ADEON1152'))/name
    assert sha256(path.read_bytes()).hexdigest() == digest
    x,fs = sf.read(path,dtype='float32')
    assert fs == 16000 and x.shape[1] == 4
    return x[:,1].copy()


def features(v,x):
    m = np.median(v,axis=0)
    d = np.linalg.norm(x-m)
    radius = np.median(np.linalg.norm(v-m,axis=1))
    dist = np.linalg.norm(v-x,axis=1)
    return [d,radius,d/max(radius,1e-6),dist.min(),np.median(dist),dist[-1]]


def sources():
    hashes = ex.al.load_sha256_map(sav/'adeon-listener.sha256')
    for sp in ex.al.HOLDOUT_MANIFEST:
        if sp.site == 'SAV':
            n = sf.info(root/'ADEON'/sp.filename).frames//320000
            yield 'SAV',sp.filename,hashes[sp.filename],root/'adeonline-data'/(sp.date_utc+'.npz'),n
    seen = set()
    with (ble/'id-twoarrays.csv').open() as f:
        for r in csv.DictReader(f):
            name = r['first']
            day = name.split('.')[1][:8]
            split = 'transfer' if day in seen else 'screen'
            seen.add(day)
            yield split,name,r['first_sha256'],root/'twoarrays'/(Path(name).stem+'.npz'),9


def data():
    for split,name,digest,path,n in sources():
        with np.load(path) as z:
            times,labels = z['times'],z['labels']
        for i in range(n):
            t = times-20*i
            anchors = {}
            for key in np.unique(labels):
                idx = np.flatnonzero((labels == key)&(t>=2)&(t<7))
                if len(idx) >= 5:
                    anchors[key] = np.stack([gate.describe(name,digest,times[j]) for j in idx])
            if not anchors:
                continue
            keys = np.array(list(anchors))
            for j in np.flatnonzero((t>=12.02)&(t<16)):
                q = gate.describe(name,digest,times[j])
                feats = []
                for v in anchors.values():
                    feats.append(features(v[:,:12],q[:12])+features(v[:,12:],q[12:])+[np.log(len(v))])
                y = np.where(keys == labels[j])[0]
                target = y[0] if len(y) else -1
                yield split,name,len(keys)>1,False,target,np.array(feats)
                if target >= 0 and len(keys)>1:
                    yield split,name,True,True,-1,np.delete(feats,target,axis=0)


def pack():
    split,file,multi,masked,y,feats = map(list,zip(*data()))
    x = np.zeros((len(y),max(map(len,feats)),13))
    ok = np.zeros(x.shape[:2],bool)
    for i,v in enumerate(feats):
        x[i,:len(v)] = v
        ok[i,:len(v)] = True
    assert np.isfinite(x).all()
    return dict(x=x,ok=ok,**{k:np.array(v) for k,v in zip(
        ['split','name','multi','masked','y'],[split,file,multi,masked,y])})


def fit(x,ok,y,train):
    vals = x[train][ok[train]]
    z = (x-vals.mean(0))/np.maximum(vals.std(0),1e-8)
    design = np.concatenate([np.ones((*x.shape[:2],1)),z],axis=2)
    a = design[train]
    valid = ok[train]
    target = np.arange(x.shape[1])[None,:] == y[train,None]

    def loss(w):
        s = np.where(valid,a@w,-np.inf)
        norm = logsumexp(np.c_[s,np.zeros(len(a))],axis=1)
        value = norm.sum()-s[target].sum()+.5*w[1:]@w[1:]
        error = np.exp(s-norm[:,None])-target
        grad = np.einsum('ij,ijk->k',error,a)+np.r_[0.,w[1:]]
        return value,grad

    result = minimize(loss,np.zeros(a.shape[2]),jac=True,method='L-BFGS-B',
                      options={'ftol':1e-14,'maxiter':500})
    assert result.success and np.max(abs(result.jac)) < .001
    logits = np.where(ok,design@result.x,-np.inf)
    return softmax(np.c_[logits,np.zeros(len(ok))],axis=1)[:,:-1]


def report(x,ok,y,split,name,multi,masked):
    train = split == 'SAV'
    scores = {'full':fit(x,ok,y,train),
              'level':fit(x[:,:,6:],ok,y,train),
              'spec':fit(x[:,:,[0,1,2,3,4,5,12]],ok,y,train)}
    dist = np.where(ok,x[:,:,0],np.inf)
    pick = dist.argmin(1)
    ratio = x[np.arange(len(y)),pick,2]
    ranked = np.sort(dist,axis=1)
    gap = ranked[:,1]-ranked[:,0]
    preds = {k:v.argmax(1) for k,v in scores.items()}
    conf = {k:v.max(1) for k,v in scores.items()}
    issue = {k:v >= .95 for k,v in conf.items()}
    preds['radius'] = preds['gap'] = pick
    conf['radius'],conf['gap'] = -ratio,gap
    issue['radius'] = ratio <= 2
    days = np.array([s.split('.')[1][:8] for s in name])
    print('sample group day method known outside calls correct outside_calls masked_calls')
    for sample in ['transfer','screen']:
        for group in [True,False]:
            use = (split == sample)&(multi == group)
            label = 'multi' if group else 'single'
            matches = {}
            for method in ['level','radius','gap'] if group else ['level','radius']:
                retain = np.zeros(len(y),bool)
                for f in np.unique(name[use]):
                    loc = np.flatnonzero(use&(name==f)&~masked)
                    n = issue['full'][loc].sum()
                    retain[loc[np.argsort(-conf[method][loc],kind='stable')[:n]]] = True
                matches[method+'_matched'] = retain
            dates = sorted(set(days[use]))
            for day in ['all'] + dates + ['-'+d for d in dates]:
                include = use.copy()
                if day.startswith('-'):
                    include &= days != day[1:]
                elif day != 'all':
                    include &= days == day
                real = include & ~masked
                for m,flag in {**issue,**matches}.items():
                    call = real & flag
                    hit = preds[m.split('_')[0]] == y
                    wrong = (include & masked & flag).sum() if m in issue and group else '-'
                    print(sample,label,day,m,(real&(y>=0)).sum(),(real&(y<0)).sum(),
                          call.sum(),(call&hit).sum(),(call&(y<0)).sum(),wrong)


if __name__ == '__main__':
    sav,ble,lag,root,cache = map(Path,sys.argv[1:])
    sys.path[:0] = [str(sav.resolve()),str(lag.resolve())]
    import id_adeonline_extract as ex
    import id_lagtag_gate as gate
    sav_names = {s.filename for s in ex.al.HOLDOUT_MANIFEST if s.site == 'SAV'}
    gate.audio = read
    arrays = pack()
    np.savez(cache,**arrays)
    report(**arrays)
