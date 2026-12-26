"""Type-matched two-date assignments with disjoint test components."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import sys
import numpy as np

here = Path(__file__).resolve().parent
from itertools import combinations, product


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in features])
day,y = (np.array([r[f] for r in features]) for f in ('day','label'))
block = clip.copy()
for r in read(Path(sys.argv[1])/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = [block[clip==int(r[f])].item() for f in ('a','b')]
    block[(block==a)|(block==b)] = min(a,b)
reference = read(Path(sys.argv[2]),'7572b080382eb70487b757779412ccb14f4f30ccf8b972122f4ef07fef328ea1')
profiles = np.array([[float(r[f'x{i}']) for i in range(9,39)] for r in features])
def write(key,rows):
    with (here/f'id-pcmfreesplit-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


anchors = read(Path(sys.argv[1])/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
samples = {c:[] for c in clip}
for r in anchors:
    samples[int(r['clip'])].append(int(r['local']))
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


kind = np.array([r['type'] for r in features])
count = np.array([len(samples[c]) for c in clip])
valid_type = np.array([bool(t) and 'NOISE' not in t for t in kind])
def macro(rows,field,by):
    groups = defaultdict(list)
    for r in rows:
        groups[r[by]].append(r[field])
    return np.mean([np.mean(g) for g in groups.values()])


sys.path.insert(0,str(here))
from id_joint import recordings
audio = recordings(Path(sys.argv[1]))
checks = Path(sys.argv[3])
marks = read(checks/'id-pcmfreebackground-marks.csv','884fdcf7124c67f1a150266719d654ad6b841830abf67ee1e21fd711b398a7d1')
earlier = read(checks/'id-pcmfreebackground-cells.csv','851df304ace3d56296b901b715a129d7151321bfdcd3c438b9f1eabe1a0389a2')
paired = defaultdict(list)
for r in marks:
    if int(r['paired']):
        paired[int(r['clip'])].append(int(r['mark']))
bins = np.arange(441)*10000//44100
starts = np.flatnonzero(np.diff(bins[89:221],prepend=-1))


def similarities(source):
    arrays = defaultdict(list)
    allowed = []
    for c in clip:
        t = sorted(source[c])
        good = len(t)>=4 and min(np.diff(t))>=441
        allowed.append(good)
        if not good:
            for k in ('whole','odd','even'):
                arrays[k].append(np.zeros(30))
            continue
        curves = []
        for mark in t:
            s = audio[c][mark-88:mark+353]
            assert len(s)==441
            v = s-s.mean()
            ac = np.correlate(v,v,'full')[440:]
            curves.append(abs(ac[89:221])/ac[0] if ac[0] else np.zeros(132))
        for k,sub in [('whole',curves),('odd',curves[::2]),('even',curves[1::2])]:
            assert len(sub)>=2
            arrays[k].append(np.maximum.reduceat(np.mean(sub,axis=0),starts))
    allowed = np.array(allowed)
    if source is samples:
        np.testing.assert_allclose(np.array(arrays['whole'])[allowed],profiles[allowed],rtol=0,atol=1e-12)
    out = {}
    for k,arr in arrays.items():
        z = arr-np.mean(arr,axis=1,keepdims=True)
        norm = np.linalg.norm(z,axis=1,keepdims=True)
        z /= np.where(norm==0,1,norm)
        out[k] = z@z.T
    return allowed,out


def stats(ids,w,matrices):
    i,j,k,l = ids.T
    def contrast(m):
        return m[i,k]+m[j,l]-m[i,l]-m[j,k]
    def sign(v):
        return np.where(abs(v)<=1e-10,0,np.sign(v))
    full = contrast(matrices['whole'])
    a,b = [sign(contrast(matrices[t])) for t in ('odd','even')]
    result = dict(whole=w@((1+sign(full))/2))
    for name,v in [('odd',a),('even',b)]:
        result[name+'_win'] = w[v>0].sum()
        result[name+'_loss'] = w[v<0].sum()
        result[name+'_tie'] = w[v==0].sum()
    hits = w[(a==1)&(b==1)].sum()
    errors = w[(a==-1)&(b==-1)].sum()
    issue = hits+errors
    expect = sum(result['odd_'+t]*result['even_'+t] for t in ('win','loss'))
    # A second calculation using the two sign moments.
    assert abs(issue-((w@abs(a*b))+(w@(a*b)))/2)<1e-12
    assert abs(expect-((w@abs(a))*(w@abs(b))+(w@a)*(w@b))/2)<1e-12
    volume = np.zeros_like(w)
    if issue:
        order = np.argsort(-abs(full))
        cutoff = abs(full[order[min(len(w)-1,np.searchsorted(np.cumsum(w[order]),issue))]])
        volume[abs(full)>cutoff] = 1
        same = abs(full)==cutoff
        volume[same] = np.clip((issue-w@volume)/w[same].sum(),0,1)
    assert abs(w@volume-issue)<1e-12
    control = (w*volume)@((1+sign(full))/2)
    result.update(issue=issue,expected=expect,excess=issue-expect,hits=hits,errors=errors,
                  abstain=max(0,1-issue),matched_hits=control)
    return result


def rates(r):
    for k in ('hits','matched_hits'):
        r[k+'_precision'] = r[k]/r['issue'] if r['issue'] else ''


cells,summary = [],[]
for panel,source in [('all',samples),('paired',paired)]:
    available,matrices = similarities(source)
    refs = [r for r in reference if r['panel']=='type'] if panel=='all' else [r for r in earlier if r['complete']=='0']
    for ref in refs:
        if not int(ref['supported']):
            continue
        a,b,pure = ref['a'],ref['b'],int(ref['pure'])
        u,v = ref['pair'].split('/')
        ((i,j),w,_),((k,l),t,_) = [draws(d,u,v,pure) for d in (a,b)]
        x1,x2 = np.indices((len(i),len(k)))
        ids = np.stack([i[x1],j[x1],k[x2],l[x2]],axis=2).reshape(-1,4)
        weight = (w[:,None]*t).ravel()
        mask = available[ids].all(axis=1)&(np.ptp(count[ids],axis=1)==0)
        mask &= valid_type[ids[:,0]]&(kind[ids]==kind[ids[:,0],None]).all(axis=1)
        ids,weight = ids[mask],weight[mask]
        assert len(ids)==int(ref['quartets'])
        metrics = stats(ids,weight/weight.sum(),matrices)
        if pure:
            assert np.allclose(weight,weight[0])
            wins = Counter()
            for a1,a2,b1,b2 in ids:
                def vote(m):
                    v = (m[a1,b1]-m[a2,b1])-(m[a1,b2]-m[a2,b2])
                    return 0 if abs(v)<=1e-10 else int(np.sign(v))
                wins[vote(matrices['odd']),vote(matrices['even'])] += 1
            assert abs(wins[1,1]/len(ids)-metrics['hits'])<1e-12
            assert abs(wins[-1,-1]/len(ids)-metrics['errors'])<1e-12
            print(panel,a,b,sorted(wins.items()))
        assert abs(metrics['whole']-float(ref['cosine']))<1e-12
        r = dict(panel=panel,pure=pure,a=a,b=b,dates=ref['dates'],pair=ref['pair'],n=len(ids),**metrics)
        rates(r)
        cells.append(r)
write('cells',cells)
for panel,pure in product(('all','paired'),(0,1)):
    pool = [r for r in cells if r['panel']==panel and r['pure']==pure]
    scopes = {'all':pool}
    for d in sorted({r[f] for r in pool for f in ('a','b')}):
        scopes['date='+d] = [r for r in pool if d not in (r['a'],r['b'])]
    for p in sorted({r['pair'] for r in pool}):
        scopes['pair='+p] = [r for r in pool if p!=r['pair']]
    for drop,rows in scopes.items():
        for by in ('pair','dates'):
            z = dict(panel=panel,pure=pure,drop=drop,weight=by,cells=len(rows))
            if rows:
                z.update({name:macro(rows,name,by) for name in metrics})
                rates(z)
            summary.append(z)
write('summary',summary)
