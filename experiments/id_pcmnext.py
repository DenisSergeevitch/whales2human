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
from id_runoffmask import clip,day,y,block,read,predict,pos


def write(key,rows):
    with (here/f'id-pcmnext-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from datetime import date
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


anchors = read(Path(sys.argv[1])/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
samples = {c:[] for c in clip}
for r in anchors:
    samples[int(r['clip'])].append(int(r['local']))
duration = np.array([max(samples[c])-min(samples[c]) for c in clip])
with (release/'id-pooledlag-features.csv').open() as f:
    kind = np.array([r['type'] for r in csv.DictReader(f)])
mixed = np.array([len(set(y[block==b]))>1 for b in block])
assert all(len(set(day[block==b]))==1 for b in set(block))


def choose(candidates,score,minimum=0,beat=-1):
    if not len(candidates):
        return None
    s = score[candidates]
    if s.max()<minimum or s.max()<=beat or sum(s==s.max())!=1:
        return None
    return candidates[s.argmax()]


def decisions(key,train,refs,queries):
    model,mu,sd = fit(train,x)
    eligible = train.copy()
    eligible[refs] = True
    raw = abs(x[queries,None]-x[eligible]).reshape(-1,40)
    scores = np.full((len(queries),len(x)),np.nan)
    scores[:,eligible] = model.predict_proba((raw-mu)/sd)[:,1].reshape(len(queries),-1)
    # Verify the fit by reproducing the #2221 aggregation on the earlier roster.
    names,expected = predict(train,queries)
    weights = size(train)
    for k,n in enumerate(names):
        daily = []
        for d in sorted(set(day[train&(y==n)])):
            match = (y[train]==n)&(day[train]==d)
            daily.append(np.average(scores[:,train][:,match],axis=1,weights=1/weights[match]))
        np.testing.assert_allclose(np.mean(daily,axis=0),expected[:,k],rtol=0,atol=1e-12)
    target = key['target']
    without = refs[~np.isin(block[refs],block[refs[y[refs]==target]])]
    for j,s in zip(queries,scores):
        pastmax = s[train].max()
        primary = choose(refs,s,.80,pastmax)
        near = min(refs,key=lambda i:(kind[i]!=kind[j],abs(duration[i]-duration[j]),clip[i]))
        picks = dict(forced=choose(refs,s),threshold=choose(refs,s,.80),primary=primary,
                     first=refs[clip[refs].argmin()],duration=near,
                     matched=near if primary is not None else None,
                     removed=choose(without,s,.80,pastmax))
        pools = {'removed':without}
        if key['mode']=='natural':
            for name,keep in [('skip196',clip!=196),('skip181',block!=181),('pure',~mixed)]:
                pools[name] = refs[keep[refs]]
                picks[name] = choose(pools[name],s,.80,pastmax)
        for method,i in picks.items():
            present = i is not None
            pool = pools.get(method,refs)
            yield dict(**key,method=method,clip=clip[j],actual=y[j],query_block=block[j],
                       mixed=int(mixed[j]),nref=len(pool),available=int(y[j] in y[pool]),
                       prior_max=pastmax,maximum=max(s[pool],default=''),reference=clip[i] if present else '',
                       label=y[i] if present else '',reference_block=block[i] if present else '',
                       reference_mixed=int(mixed[i]) if present else '',score=s[i] if present else '')


support,rows,summary = [],[],[]
for target in sorted(set(y)):
    dates = sorted(set(day[y==target]))
    for k,(a,b) in enumerate(zip(dates,dates[1:])):
        key = dict(target=target,mode='masked' if k else 'natural',a=a,b=b,
                   gap=(date.fromisoformat(b)-date.fromisoformat(a)).days)
        earlier = day<a
        train = earlier&~np.isin(block,block[earlier&(y==target)])
        refs,queries = np.flatnonzero(day==a),np.flatnonzero(day==b)
        i,j = np.triu_indices(sum(train),1)
        same = (y[train][i]==y[train][j])[day[train][i]!=day[train][j]]
        valid = len(set(same))==2 and len(set(y[train]))>=2
        support.append(dict(**key,prior=sum(earlier),train=sum(train),positive=sum(same),negative=sum(~same),
                            references=len(refs),target_refs=sum(y[refs]==target),queries=len(queries),
                            target_queries=sum(y[queries]==target),supported=int(valid)))
        if not valid:
            continue
        assert target not in y[train]
        batch = list(decisions(key,train,refs,queries))
        rows.extend(batch)
        for method in sorted({r['method'] for r in batch}):
            for scope in ('target','other'):
                g = [r for r in batch if r['method']==method and (r['actual']==target)==(scope=='target')]
                hits = sum(r['actual']==r['label'] for r in g)
                issued = [r for r in g if r['label']]
                summary.append(dict(**key,method=method,scope=scope,n=len(g),
                                    blocks=len({r['query_block'] for r in g}),mixed=sum(r['mixed'] for r in g),
                                    issue=len(issued),hits=hits,wrong=len(issued)-hits,withheld=len(g)-len(issued),
                                    missing=sum(not r['available'] for r in g),
                                    issue_missing=sum(not r['available'] for r in issued),
                                    false_target=sum(r['actual']!=target==r['label'] for r in issued),
                                    refs=len({r['reference_block'] for r in issued}),
                                    mixed_refs=sum(r['reference_mixed'] for r in issued)))
write('support',support)
write('decisions',rows)
write('summary',summary)
