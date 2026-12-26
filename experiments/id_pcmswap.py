"""Anonymous two-date assignments with disjoint test components."""
import csv
from collections import Counter, defaultdict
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
    with (here/f'id-pcmswap-{key}.csv').open('w') as f:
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


anchors = read(Path(sys.argv[1])/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
samples = {c:[] for c in clip}
for r in anchors:
    samples[int(r['clip'])].append(int(r['local']))
duration = np.array([max(samples[c])-min(samples[c]) for c in clip])
mixed = np.array([len(set(y[block==b]))>1 for b in block])
assert all(len(set(day[block==b]))==1 for b in set(block))


def draws(d,u,v,pure):
    keep = (day==d)&(~mixed if pure else True)
    pairs = [(i,j) for i in np.flatnonzero(keep&(y==u))
             for j in np.flatnonzero(keep&(y==v)) if block[i]!=block[j]]
    counts = Counter((block[i],block[j]) for i,j in pairs)
    if not pairs:
        return None
    w = np.array([1/(len(counts)*counts[block[i],block[j]]) for i,j in pairs])
    assert np.isclose(w.sum(),1)
    return np.array(pairs).T,w,len(counts)


def compare(score,left,right):
    (i,j),w,_ = left
    (k,l),v,_ = right
    delta = score[np.ix_(i,k)]+score[np.ix_(j,l)]-score[np.ix_(i,l)]-score[np.ix_(j,k)]
    # Independently cancel every row and column offset before recomputing.
    centered = score-score.mean(axis=0)-score.mean(axis=1)[:,None]
    check = (centered[i]-centered[j])[:,k]-(centered[i]-centered[j])[:,l]
    np.testing.assert_allclose(delta,check,rtol=0,atol=1e-10)
    weight = w[:,None]*v
    ties = weight[abs(delta)<=1e-10].sum()
    return weight[delta>1e-10].sum()+ties/2,ties


def recheck(matrix,a,b,u,v,pure):
    # Enumerate nested component and clip sets without pair weights.
    def pool(d,n):
        groups = defaultdict(list)
        for i in np.flatnonzero((day==d)&(y==n)):
            if not pure or not mixed[i]:
                groups[block[i]].append(i)
        return groups
    groups = [pool(d,n) for d in (a,b) for n in (u,v)]
    from itertools import product
    votes = []
    for blocks4 in product(*groups):
        if blocks4[0]==blocks4[1] or blocks4[2]==blocks4[3]:
            continue
        draws4 = []
        for i,j,k,l in product(*(g[t] for g,t in zip(groups,blocks4))):
            gap = (matrix[i,k]-matrix[j,k])-(matrix[i,l]-matrix[j,l])
            draws4.append(.5 if abs(gap)<=1e-10 else float(gap>0))
        votes.append(sum(draws4)/len(draws4))
    return sum(votes)/len(votes)


def macro(rows,field,by):
    groups = defaultdict(list)
    for r in rows:
        groups[r[by]].append(r[field])
    return np.mean([np.mean(g) for g in groups.values()])


cells,summary = [],[]
dates = sorted(set(day))
baseline = -abs(duration[:,None]-duration)
for a,b in combinations(dates,2):
    names = sorted(set(y[day==a])&set(y[day==b]))
    if len(names)<2:
        continue
    for mode in ('past','other'):
        train = day<a if mode=='past' else ~np.isin(day,[a,b])
        i,j = np.triu_indices(sum(train),1)
        same = (y[train][i]==y[train][j])[day[train][i]!=day[train][j]]
        supported = len(set(same))==2
        if supported:
            assert set(block[train]).isdisjoint(block[np.isin(day,[a,b])])
            model,mu,sd = fit(train,x)
            ix,jx = [np.flatnonzero(day==d) for d in (a,b)]
            raw = abs(x[ix,None]-x[jx]).reshape(-1,40)
            values = model.decision_function((raw-mu)/sd).reshape(len(ix),len(jx))
            score = np.zeros_like(baseline,dtype=float)
            score[np.ix_(ix,jx)] = values
        for u,v in combinations(names,2):
            for pure in (0,1):
                left,right = [draws(d,u,v,pure) for d in (a,b)]
                valid = supported and left is not None and right is not None
                r = dict(a=a,b=b,dates=a+'/'+b,pair=u+'/'+v,mode=mode,pure=pure,
                         train=sum(train),fit=int(supported),supported=int(valid))
                for tag,group in [('a',left),('b',right)]:
                    r[tag+'_draws'] = len(group[1]) if group else 0
                    r[tag+'_blockpairs'] = group[2] if group else 0
                if valid:
                    r['logit'],r['logit_ties'] = compare(score,left,right)
                    r['duration'],r['duration_ties'] = compare(baseline,left,right)
                    if mode=='past':
                        for metric,matrix in [('logit',score),('duration',baseline)]:
                            assert abs(recheck(matrix,a,b,u,v,pure)-r[metric])<1e-12
                else:
                    r.update(logit='',logit_ties='',duration='',duration_ties='')
                cells.append(r)
write('cells',cells)
for mode in ('past','other'):
    for pure in (0,1):
        pool = [r for r in cells if r['mode']==mode and r['pure']==pure and r['supported']]
        scopes = {'all':pool}
        for d in sorted({r[f] for r in pool for f in ('a','b')}):
            scopes['date='+d] = [r for r in pool if d not in (r['a'],r['b'])]
        for p in sorted({r['pair'] for r in pool}):
            scopes['pair='+p] = [r for r in pool if p!=r['pair']]
        for drop,rows in scopes.items():
            for by in ('pair','dates'):
                z = dict(mode=mode,pure=pure,drop=drop,weight=by,cells=len(rows),
                         dates=len({r['dates'] for r in rows}),pairs=len({r['pair'] for r in rows}))
                for metric in ('logit','duration'):
                    z[metric] = macro(rows,metric,by) if rows else ''
                z['gain'] = z['logit']-z['duration'] if rows else ''
                summary.append(z)
write('summary',summary)
