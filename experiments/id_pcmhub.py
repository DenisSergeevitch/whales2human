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
    with (here/f'id-pcmhub-{key}.csv').open('w') as f:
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


prior = read(Path(sys.argv[3]),'fbfd9f267dcc11aadad313860450734c1542fce145a2d0d3b64a1613dc317f7a')
old = {(r['target'],r['a'],r['b'],int(r['clip'])):r for r in prior if r['method']=='primary'}
mixed = np.array([len(set(y[block==b]))>1 for b in block])
dates = sorted(set(day))
folds = [('none',a,b) for a,b in combinations(dates,2)]
for n in sorted(set(y)):
    seen = sorted(set(day[y==n]))
    folds.extend((n,a,b) for a,b in zip(seen[1:],seen[2:]))


def score(train,refs,q):
    model,mu,sd = fit(train,x)
    def matrix(indices):
        raw = abs(x[q,None]-x[indices]).reshape(-1,40)
        return model.predict_proba((raw-mu)/sd)[:,1].reshape(len(q),-1)
    s = matrix(refs)
    h = matrix(train).max(axis=1)
    best = s.argmax(axis=1)
    top = s.max(axis=1)
    f = (top>=.8)&(top>h)&((s==top[:,None]).sum(axis=1)==1)
    reverse = s.max(axis=0)
    mutual = f & (top==reverse[best]) & ((s==reverse).sum(axis=0)[best]==1)
    rank = sorted(np.flatnonzero(f),key=lambda j:(-top[j],clip[q[j]]))
    k = int(mutual.sum())
    selected = np.isin(np.arange(len(q)),rank[:k])
    tie = int(0<k<len(rank) and top[rank[k-1]]==top[rank[k]])
    assert len(set(best[mutual]))==k==sum(selected)
    rows = []
    for i,j in enumerate(q):
        r = refs[best[i]]
        rows.append(dict(clip=clip[j],actual=y[j],query_block=block[j],missing=int(y[j] not in y[refs]),
                         candidate=clip[r],label=y[r],ref_block=block[r],score=top[i],prior=h[i],
                         reverse=reverse[best[i]],reverse_ties=int(sum(s[:,best[i]]==reverse[best[i]])),
                         forward=int(f[i]),mutual=int(mutual[i]),matched=int(selected[i])))
    return rows,tie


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
        valid = len(set(same))==2 and len(refs)>0 and len(q)>0
        data,tie = score(train,refs,q) if valid else ([],0)
        support.append(dict(**key,train=sum(train),refs=len(refs),queries=len(q),supported=int(valid),
                            issued=sum(r['mutual'] for r in data),cutoff_tie=tie))
        for r in data:
            if panel=='all' and (hidden!='none' or (a,b)==('2005-02-01','2005-02-02')):
                ref = old.pop(('5130' if hidden=='none' else hidden,a,b,r['clip']))
                assert abs(float(ref['maximum'])-r['score'])<1e-12
                assert ref['reference']==(str(r['candidate']) if r['forward'] else '')
            decisions.append(dict(**key,**r))
assert not old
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
        for scope,g in groups.items():
            for method in ('forward','mutual','matched'):
                chosen = [r for r in g if r[method]]
                k = len(chosen)
                hits = sum(r['actual']==r['label'] for r in chosen)
                nblock = len({r['query_block'] for r in g})
                touched = len({r['query_block'] for r in chosen})
                counts = Counter(r['ref_block'] for r in chosen)
                summary.append(dict(schedule=schedule,panel=panel,scope=scope,method=method,
                                    n=len(g),issued=k,hits=hits,errors=k-hits,abstain=len(g)-k,
                                    missing=sum(r['missing'] for r in g),false_absent=sum(r['missing'] for r in chosen),
                                    precision=hits/k if k else '',coverage=k/len(g) if g else '',
                                    blocks=nblock,touched=touched,block_coverage=touched/nblock if nblock else '',
                                    references=len(counts),largest=max(counts.values(),default=0)))
write('summary',summary)
