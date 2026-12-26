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
    with (here/f'id-pcmcenter-{key}.csv').open('w') as f:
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
old = {(r["hidden"],r["panel"],r["a"],r["b"],int(r["clip"])):r for r in prior}
mixed = np.array([len(set(y[block==b]))>1 for b in block])
dates = sorted(set(day))
folds = [('none',a,b) for a,b in combinations(dates,2)]
for n in sorted(set(y)):
    seen = sorted(set(day[y==n]))
    folds.extend((n,a,b) for a,b in zip(seen[1:],seen[2:]))


def score(train,refs,q):
    model,mu,sd = fit(train,x)
    def logits(indices):
        raw = abs(x[q,None]-x[indices]).reshape(-1,40)
        return model.decision_function((raw-mu)/sd).reshape(len(q),-1)
    raw = logits(refs)
    h = logits(train).max(axis=1)
    best = raw.max(axis=1)
    f = (best>=np.log(4))&(best>h)&((raw==best[:,None]).sum(axis=1)==1)
    k = int(f.sum())
    outside = block[q,None]!=block[q]
    counts = outside.sum(axis=1)
    assert counts.min()>0 and not set(block[q])&set(block[refs])
    centered = raw-outside@raw/counts[:,None]
    for j in range(len(q)):
        check = raw[j]-raw[block[q]!=block[q[j]]].mean(axis=0)
        np.testing.assert_allclose(centered[j],check,rtol=0,atol=1e-12)
    out = []
    for method,s in [('raw',raw),('center',centered)]:
        top = s.max(axis=1)
        order = sorted(range(len(q)),key=lambda i:(-top[i],clip[q[i]]))
        tied = int(0<k<len(q) and top[order[k-1]]==top[order[k]])
        for i,j in enumerate(q):
            opts = refs[s[i]==top[i]]
            r = min(opts,key=lambda v:clip[v])
            out.append(dict(method=method,clip=clip[j],actual=y[j],query_block=block[j],
                            outside=counts[i],missing=int(y[j] not in y[refs]),
                            candidate=clip[r],label=y[r],ref_block=block[r],logit=top[i],
                            raw_logit=raw[i,np.flatnonzero(refs==r).item()],
                            forced=1,budget=int(i in order[:k]),same=int(f[i]),
                            ties=int(len(opts)>1),cutoff_tie=tied))
    return out


decisions,support = [],[]
for hidden,a,b in folds:
    past = day<a
    past &= ~np.isin(block,block[past&(y==hidden)])
    for panel in ['all','pureAB','pureAll']:
        keep = ~mixed if panel!='all' else np.ones(len(x),bool)
        train = past&~mixed if panel=='pureAll' else past
        refs,q = [np.flatnonzero((day==t)&keep) for t in (a,b)]
        i,j = np.triu_indices(sum(train),1)
        same = (y[train][i]==y[train][j])[day[train][i]!=day[train][j]]
        key = dict(schedule='all' if hidden=='none' else 'masked',hidden=hidden,panel=panel,a=a,b=b)
        fit_ok = len(set(same))==2 and len(refs)>0 and len(q)>0
        valid = fit_ok and len(set(block[q]))>=2
        data = score(train,refs,q) if valid else []
        support.append(dict(**key,train=sum(train),refs=len(refs),queries=len(q),fit_ok=int(fit_ok),
                            supported=int(valid),k=sum(r['same'] for r in data if r['method']=='raw'),
                            ties=sum(r['ties'] for r in data),cutoff_tie=any(r['cutoff_tie'] for r in data)))
        for r in data:
            if r['method']=='raw':
                ref = old.pop((hidden,panel,a,b,r['clip']))
                assert abs(float(ref['score'])-1/(1+np.exp(-r['logit'])))<1e-12
                assert int(ref['candidate'])==r['candidate'] and int(ref['forward'])==r['same']
            decisions.append(dict(**key,**r))
assert all(key[3]=='2005-03-02' for key in old)
write('support',support)
write('decisions',decisions)

summary = []
for schedule in ['all','masked']:
    for panel in ['all','pureAB','pureAll']:
        rows = [r for r in decisions if r['schedule']==schedule and r['panel']==panel]
        groups = {'total':rows}
        for field in ('actual','b','hidden'):
            for value in sorted({r[field] for r in rows}):
                groups[field+'='+value] = [r for r in rows if r[field]==value]
                if field=='b':
                    groups['drop='+value] = [r for r in rows if r[field]!=value]
        for a,b,n in sorted({(r['a'],r['b'],r['hidden']) for r in rows}):
            groups['/'.join([a,b,n])] = [r for r in rows if (r['a'],r['b'],r['hidden'])==(a,b,n)]
        for scope,pool in groups.items():
            for method,rule in [(m,r) for r in ('forced','budget','same') for m in ('raw','center')]:
                g = [r for r in pool if r['method']==method]
                chosen = [r for r in g if r[rule]]
                k = len(chosen)
                hits = sum(r['actual']==r['label'] for r in chosen)
                nblock = len({r['query_block'] for r in g})
                touched = len({r['query_block'] for r in chosen})
                counts = Counter(r['ref_block'] for r in chosen)
                summary.append(dict(schedule=schedule,panel=panel,scope=scope,method=method,rule=rule,
                                    n=len(g),issued=k,hits=hits,errors=k-hits,abstain=len(g)-k,
                                    missing=sum(r['missing'] for r in g),false_absent=sum(r['missing'] for r in chosen),
                                    precision=hits/k if k else '',coverage=k/len(g) if g else '',
                                    blocks=nblock,touched=touched,references=len(counts),largest=max(counts.values(),default=0),
                                    top_clip=max(Counter(r['candidate'] for r in chosen).values(),default=0)))
write('summary',summary)
