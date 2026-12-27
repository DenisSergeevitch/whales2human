"""Type-matched two-date assignments with disjoint test components."""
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
    with (here/f'id-pcmswaptype-{key}.csv').open('w') as f:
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


original = read(Path(sys.argv[3]),'bf1e02a5e78edfdcaa6a6b2eee29cfb15667d04ca69d0fbfbe85ef2ada4e8af5')
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
kind = np.array([r['type'] for r in features])
count = np.array([len(samples[c]) for c in clip])
valid_type = np.array([bool(t) and 'NOISE' not in t for t in kind])
type_score = ((kind[:,None]==kind)&valid_type[:,None]&valid_type).astype(int)
count_score = (count[:,None]==count).astype(int)
duration_score = -abs(duration[:,None]-duration)
methods = ['logit','duration','type','count']


def evaluate(row,left,right,panel,model_scores):
    z = dict(**row,panel=panel)
    out = dict(quartets=0,components=0,mass=0,counts='',types='')
    for tag in ('ai','aj','bi','bj'):
        out[tag+'_clips'] = out[tag+'_blocks'] = 0
    for name in methods:
        out[name] = out[name+'_ties'] = ''
    if left is not None and right is not None:
        (i,j),w,_ = left
        (k,l),v,_ = right
        x1,x2 = np.indices((len(i),len(k)))
        ids = np.stack([i[x1],j[x1],k[x2],l[x2]],axis=2).reshape(-1,4)
        weight = (w[:,None]*v).ravel()
        mask = np.ones(len(ids),bool)
        if panel!='all':
            mask &= np.ptp(count[ids],axis=1)==0
        if panel=='type':
            mask &= (kind[ids]==kind[ids[:,0],None]).all(axis=1)&valid_type[ids[:,0]]
        ids,weight = ids[mask],weight[mask]
        if len(ids):
            out.update(quartets=len(ids),components=len(np.unique(block[ids],axis=0)),mass=weight.sum(),
                       counts=' '.join(map(str,np.unique(count[ids]))),types=' '.join(np.unique(kind[ids])))
            for tag,cols in zip(('ai','aj','bi','bj'),ids.T):
                out[tag+'_clips'] = len(set(cols))
                out[tag+'_blocks'] = len(set(block[cols]))
            if model_scores is not None:
                weight /= weight.sum()
                i,j,k,l = ids.T
                for name,s in zip(methods,[model_scores,duration_score,type_score,count_score]):
                    delta = (s[i,k]+s[j,l])-(s[i,l]+s[j,k])
                    out[name+'_ties'] = weight[abs(delta)<=1e-10].sum()
                    out[name] = weight[delta>1e-10].sum()+out[name+'_ties']/2
                if panel=='type':
                    assert np.isclose(out['count_ties'],1) and np.isclose(out['type_ties'],1)
                if panel=='all':
                    assert all(abs(out[t]-float(row[t]))<1e-12 for t in ('logit','duration','logit_ties','duration_ties'))
    z.update(out)
    z['supported'] = int(bool(out['quartets']) and model_scores is not None)
    return z


def macro(rows,field,by):
    groups = defaultdict(list)
    for r in rows:
        groups[r[by]].append(r[field])
    return np.mean([np.mean(g) for g in groups.values()])


cells,summary,models = [],[],{}
for row in original:
    a,b,mode = [row[t] for t in ('a','b','mode')]
    key = a,b,mode
    if key not in models and int(row['fit']):
        train = day<a if mode=='past' else ~np.isin(day,[a,b])
        model,mu,sd = fit(train,x)
        ix,jx = [np.flatnonzero(day==d) for d in (a,b)]
        raw = abs(x[ix,None]-x[jx]).reshape(-1,40)
        values = model.decision_function((raw-mu)/sd).reshape(len(ix),len(jx))
        score = np.zeros_like(duration_score,dtype=float)
        score[np.ix_(ix,jx)] = values
        models[key] = score
    u,v = row['pair'].split('/')
    left,right = [draws(d,u,v,int(row['pure'])) for d in (a,b)]
    for panel in ('all','count','type'):
        cells.append(evaluate(row,left,right,panel,models.get(key)))
write('cells',cells)
from itertools import product
for mode,pure,panel in product(('past','other'),('0','1'),('all','count','type')):
    pool = [r for r in cells if (r['mode'],r['pure'],r['panel'])==(mode,pure,panel) and r['supported']]
    scopes = {'all':pool}
    for d in sorted({r[f] for r in pool for f in ('a','b')}):
        scopes['date='+d] = [r for r in pool if d not in (r['a'],r['b'])]
    for p in sorted({r['pair'] for r in pool}):
        scopes['pair='+p] = [r for r in pool if p!=r['pair']]
    for drop,rows in scopes.items():
        for by in ('pair','dates'):
            z = dict(mode=mode,pure=pure,panel=panel,drop=drop,weight=by,cells=len(rows),
                     dates=len({r['dates'] for r in rows}),pairs=len({r['pair'] for r in rows}))
            for metric in methods:
                z[metric] = macro(rows,metric,by) if rows else ''
            summary.append(z)
write('summary',summary)

# Independent enumeration for strict chronological contrasts.
for r in cells:
    if r['panel']!='type' or r['mode']!='past' or not int(r['fit']):
        continue
    a,b = r['a'],r['b']
    matrix = models[a,b,'past']
    pools = [np.flatnonzero((day==d)&(y==n)&valid_type&(~mixed if int(r['pure']) else True))
             for d in (a,b) for n in r['pair'].split('/')]
    votes = []
    for i,j,k,l in product(*pools):
        if block[i]==block[j] or block[k]==block[l]:
            continue
        if len({(kind[t],count[t]) for t in (i,j,k,l)})!=1:
            continue
        gap = (matrix[i,k]-matrix[i,l])-(matrix[j,k]-matrix[j,l])
        votes.append(.5 if abs(gap)<=1e-10 else float(gap>0))
    assert len(votes)==r['quartets']
    if votes:
        # All eligible same-count and type draws here have equal weight.
        assert abs(sum(votes)/len(votes)-r['logit'])<1e-12
    print(a,b,r['pair'],r['pure'],len(votes),sum(votes))
