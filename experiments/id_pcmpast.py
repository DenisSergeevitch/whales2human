"""Anonymous clip retrieval using pre-reference-day training."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path

import sys
import numpy as np

here = Path(__file__).resolve().parent
release = Path(sys.argv[2]).resolve()
for name,sha in [('id_runoff','57b047c2389781c91b70cc13b838c18d3f871c9bf36bfcaa35963f5e7fcd9ee3'),
                 ('id_runoffmask','6106bf4ad2cc01156ae62bb31c7d47dbe335613ef1eb0ef1a7d036c6047acaa2')]:
    if sha256((release/(name+'.py')).read_bytes()).hexdigest()!=sha:
        raise ValueError(name)
sys.path.insert(0,str(release))
from id_runoffmask import clip,day,y,block,read


def write(key,rows):
    with (here/f'id-pcmpast-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from id_runoff import x
from sklearn.linear_model import LogisticRegression

def size(ix):
    pairs = list(zip(y[ix],block[ix]))
    counts = Counter(pairs)
    return np.array([counts[r] for r in pairs])


def fit(ix,features):
    ids = np.flatnonzero(ix)
    sz = size(ix)
    i,j = np.triu_indices(len(ids),1)
    i,j = i[day[ids[i]]!=day[ids[j]]],j[day[ids[i]]!=day[ids[j]]]
    a = y[ix]
    same = a[i]==a[j]
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(ids)+np.maximum(code[i],code[j])
    mass = 1./(sz[i]*sz[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert set(same)=={True,False}
    for s in (True,False):
        w[same==s] *= len(ids)/(2*w[same==s].sum())
    d = abs(features[ids[i]]-features[ids[j]])
    mu = np.average(d,axis=0,weights=w)
    sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
    sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    return model,mu,sd


prior = read(Path(sys.argv[3]),'6f46b71645fddea824bf706049702ac60f178af73d2c4aa81aa275eb9fcb4a34')
old = {(r['a'],r['b'],int(r['clip'])):r for r in prior if r['panel']=='all' and r['hidden']=='none'}
dates = sorted(set(day))
assert all(len(set(day[block==b]))==1 for b in set(block))


def supported(train):
    i,j = np.triu_indices(sum(train),1)
    return len(set((y[train][i]==y[train][j])[day[train][i]!=day[train][j]]))==2


def logits(model,left,right):
    estimator,mu,sd = model
    raw = abs(x[left,None]-x[right]).reshape(-1,40)
    return estimator.decision_function((raw-mu)/sd).reshape(len(left),-1)


def report(key,train,pool,refs,q):
    kind = key['pool']
    for indices in (train,pool):
        assert not set(block[indices])&set(block[np.r_[refs,q]])
        assert max(day[indices])<min(day[q])
    if kind in ('between','held'):
        assert not set(block[train])&set(block[pool])
    model = fit(train,x)
    # Offsets are complete before computing any query logits.
    calibration = logits(model,pool,refs)
    offsets = []
    for oracle in (0,1):
        values = []
        for j,c in enumerate(refs):
            keep = ~np.isin(block[pool],block[pool[y[pool]==y[c]]]) if oracle else np.ones(len(pool),bool)
            avg = calibration[keep,j].mean() if keep.any() else None
            values.append(avg)
            audit.append(dict(**key,oracle=oracle,clip=clip[c],n=sum(keep),same=sum(y[pool[keep]]==y[c]),offset=avg))
        ok = None not in values
        support.append(dict(**key,oracle=oracle,train=sum(train),calibration=len(pool),n=len(q),supported=int(ok)))
        if ok:
            offsets.append((oracle,np.array(values)))
    raw = logits(model,q,refs)
    maximum = raw.max(axis=1)
    passed = (maximum>=np.log(4)) & (maximum>logits(model,q,np.flatnonzero(train)).max(axis=1))
    passed &= (raw==maximum[:,None]).sum(axis=1)==1
    for i,c in enumerate(q):
        j = refs[np.argmax(raw[i])]
        if kind!='held':
            r = old[key['a'],key['b'],clip[c]]
            assert int(r['candidate'])==clip[j] and int(r['forward'])==passed[i]
            assert abs(float(r['score'])-1/(1+np.exp(-maximum[i])))<1e-12
        for oracle,offset in offsets:
            adjusted = raw[i]-offset
            t = refs[np.argmax(adjusted)]
            decisions.append(dict(**key,oracle=oracle,clip=clip[c],actual=y[c],component=block[c],
                                  missing=int(y[c] not in y[refs]),accepted=int(passed[i]),
                                  raw=clip[j],raw_name=y[j],raw_score=maximum[i],
                                  adjusted=clip[t],adjusted_name=y[t],adjusted_score=max(adjusted)))


audit,support,decisions = [],[],[]
for a,b in combinations(dates,2):
    train = day<a
    refs,q = [np.array(sorted(np.flatnonzero(day==d),key=lambda j:clip[j])) for d in (a,b)]
    c = max(day[train],default='')
    for kind in ('between','training','included','held'):
        use = day<c if kind=='held' else train
        pool = np.flatnonzero({'between':(day>a)&(day<b),'training':train,'included':day==c,'held':day==c}[kind])
        key = dict(a=a,b=b,pool=kind)
        if not supported(use) or not len(pool) or (kind=='included' and not supported(day<c)):
            for oracle in (0,1):
                support.append(dict(**key,oracle=oracle,train=sum(use),calibration=len(pool),n=len(q),supported=0))
            continue
        report(key,use,pool,refs,q)
write('decisions',decisions)
write('support',support)
write('offsets',audit)
summary = []
for kind in ('between','training','included','held'):
    for oracle in (0,1):
        rows = [r for r in decisions if r['pool']==kind and r['oracle']==oracle]
        groups = {'total':rows}
        for field in ('a','b','actual'):
            for value in sorted({r[field] for r in rows}):
                groups[field+'='+value] = [r for r in rows if r[field]==value]
                if field=='b':
                    groups['drop='+value] = [r for r in rows if r[field]!=value]
        for a,b in sorted({(r['a'],r['b']) for r in rows}):
            groups[a+'/'+b] = [r for r in rows if (r['a'],r['b'])==(a,b)]
        for scope,g in groups.items():
            for selective in (0,1):
                issued = [r for r in g if not selective or r['accepted']]
                z = dict(pool=kind,oracle=oracle,scope=scope,selective=selective,
                         folds=len({(r['a'],r['b']) for r in g}),n=len(g),issued=len(issued),
                         withheld=len(g)-len(issued),absent=sum(r['missing'] for r in g),
                         false_absent=sum(r['missing'] for r in issued))
                for method in ('raw','adjusted'):
                    hits = sum(r[method+'_name']==r['actual'] for r in issued)
                    z[method+'_hits'] = hits
                    z[method+'_wrong'] = len(issued)-hits
                    z[method+'_peak'] = max(Counter(r[method] for r in issued).values(),default=0)
                    z[method+'_false5130'] = sum(r[method+'_name']=='5130'!=r['actual'] for r in issued)
                summary.append(z)
write('summary',summary)
