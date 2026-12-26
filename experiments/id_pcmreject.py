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
    with (here/f'id-pcmreject-{key}.csv').open('w') as f:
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


prior = read(Path(sys.argv[3]),'cb720c00d4e467889870b3df759f63d69d67694d9243555dcd886ec5b0a8b5d5')
old = {(r["a"],r["b"],int(r["clip"])):r for r in prior if r["pool"]=="between" and r["oracle"]=="0"}
dates = sorted(set(day))
assert all(len(set(day[block==b]))==1 for b in set(block))


def supported(train):
    i,j = np.triu_indices(sum(train),1)
    return len(set((y[train][i]==y[train][j])[day[train][i]!=day[train][j]]))==2


def logits(model,left,right):
    estimator,mu,sd = model
    raw = abs(x[left,None]-x[right]).reshape(-1,40)
    return estimator.decision_function((raw-mu)/sd).reshape(len(left),-1)


mixed = np.array([len(set(y[block==b]))>1 for b in block])
support,calibration,decisions = [],[],[]
for panel in ('all','pure'):
    keep = ~mixed if panel=='pure' else np.ones(len(x),bool)
    for a,b in combinations(dates,2):
        train = (day<a)&keep
        def ids(mask):
            return np.array(sorted(np.flatnonzero(mask&keep),key=lambda j:clip[j]),int)
        refs,q,pool = ids(day==a),ids(day==b),ids((day>a)&(day<b))
        latest = max(day[pool],default='')
        model = fit(train,x) if supported(train) else None
        for test in ('raw','split'):
            key = dict(panel=panel,test=test,a=a,b=b)
            cal = pool if test=='raw' else pool[day[pool]==latest]
            offsets = pool if test=='raw' else pool[day[pool]<latest]
            valid = model is not None and min(map(len,[refs,q,cal,offsets]))>0
            support.append(dict(**key,train=sum(train),refs=len(refs),offsets=len(offsets),
                                cal_dates=len(set(day[cal])),cal_n=len(cal),cal_blocks=len(set(block[cal])),
                                queries=len(q),query_blocks=len(set(block[q])),supported=int(valid)))
            if not valid:
                continue
            parts = [block[train],block[refs],block[cal],block[q]]
            if test=='split':
                parts.append(block[offsets])
            assert all(set(i).isdisjoint(j) for i,j in combinations(parts,2))
            shift = logits(model,offsets,refs).mean(axis=0)
            subtract = shift if test=='split' else 0
            maxima = (logits(model,cal,refs)-subtract).max(axis=1)
            for i,s in zip(cal,maxima):
                calibration.append(dict(**key,date=day[i],clip=clip[i],component=block[i],
                                        missing=int(y[i] not in y[refs]),score=s))
            raw = logits(model,q,refs)
            centered = raw-shift
            top = raw.max(axis=1)
            accept = (top>=np.log(4))&(top>logits(model,q,np.flatnonzero(train)).max(axis=1))
            accept &= (raw==top[:,None]).sum(axis=1)==1
            query = (raw-subtract).max(axis=1)
            veto = accept&(query>max(maxima))
            order = sorted(np.flatnonzero(accept),key=lambda j:(-top[j],clip[q[j]]))
            matched = set(order[:sum(veto)])
            if test=='raw':
                assert matched==set(np.flatnonzero(veto))
            for j,i in enumerate(q):
                r,t = refs[raw[j].argmax()],refs[centered[j].argmax()]
                if panel=='all' and test=='raw':
                    prev = old.pop((a,b,clip[i]))
                    assert (clip[r],clip[t],accept[j])==(int(prev['raw']),int(prev['adjusted']),int(prev['accepted']))
                    assert abs(float(prev['adjusted_score'])-max(centered[j]))<1e-12
                decisions.append(dict(**key,clip=clip[i],component=block[i],actual=y[i],
                                      missing=int(y[i] not in y[refs]),raw=y[r],adjusted=y[t],
                                      raw_top=top[j],test_score=query[j],record=max(maxima),
                                      rank=1+int(sum(maxima>=query[j])),base=int(accept[j]),
                                      veto=int(veto[j]),matched=int(j in matched)))
assert not old
for k,g in [('support',support),('calibration',calibration),('decisions',decisions)]:
    write(k,g)
summary = []
for panel in ('all','pure'):
    for test in ('raw','split'):
        data = [r for r in decisions if r['panel']==panel and r['test']==test]
        groups = {'total':data,'noFeb1':[r for r in data if r['a']!='2005-02-01']}
        for a,b in sorted({(r['a'],r['b']) for r in data}):
            groups[a+'/'+b] = [r for r in data if r['a']==a and r['b']==b]
        for b in sorted({r['b'] for r in data}):
            groups['drop='+b] = [r for r in data if r['b']!=b]
        for method in ('base','veto','matched'):
            for scope,g in groups.items():
                issues = [r for r in g if r[method]]
                n = len(issues)
                z = dict(panel=panel,test=test,method=method,scope=scope,
                         folds=len({(r['a'],r['b']) for r in g}),queries=len(g),
                         blocks=len({r['component'] for r in g}),issued=n,abstain=len(g)-n,
                         reached=len({r['component'] for r in issues}),
                         missing=sum(r['missing'] for r in g),false_absent=sum(r['missing'] for r in issues))
                for label in ('raw','adjusted'):
                    hit = sum(r[label]==r['actual'] for r in issues)
                    z[label+'_hits'] = hit
                    z[label+'_wrong'] = n-hit
                    z[label+'_false5130'] = sum(r[label]=='5130'!=r['actual'] for r in issues)
                summary.append(z)
write('summary',summary)
