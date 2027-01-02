"""T-2215. Exact oracle bounds for fixed chronological winners."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
root = Path(sys.argv[1])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


reference = read(root/'id-priorcut-decisions.csv','09bb3e2cdcbcc030005ef34778e85d649f0a5f25f9cbaea162f28ccd744c7783')
edges = read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))
# #2141 weighted verifier with raw maxima exposed for historical calibration.
def predict(train,q):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    i,j = i[keep],j[keep]
    same = a[i]==a[j]
    # One unit per cross-date component pair within its label cell.
    # A component has exactly one date, so every endpoint product is complete.
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] for k in endpoints])
    mass = 1./(size[i]*size[j])
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(z)+np.maximum(code[i],code[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert len(set(same))==2
    for s in (True,False):
        w[same==s] *= len(z)/(2*w[same==s].sum())
    d = abs(z[i]-z[j])
    mu = np.average(d,axis=0,weights=w)
    sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
    sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    delta = abs(x[q,None,:]-z).reshape(-1,z.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),len(z))
    names = np.unique(a)
    scores = []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
    ranked = np.array(scores).T
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return np.where(top>second,top,0),names[ranked.argmax(1)],top-second


def score():
    folds = defaultdict(list)
    for r in reference:
        folds[r['date'],r['omit']].append(r)
    for (date,omit),rows in sorted(folds.items()):
        q = np.array([pos[int(r['clip'])] for r in rows])
        assert set(q)==set(np.flatnonzero(day==date))
        past = day<date
        train = past & ~np.isin(block,block[past & (y==omit)])
        assert omit not in y[train]
        top,winner,gap = predict(train,q)
        n = int((top>=.8).sum())
        choices = {}
        for key,score in [('raw',top),('margin',gap)]:
            order = sorted(np.flatnonzero(gap>0),key=lambda j:(-score[j],clip[q[j]]))
            if len(order)<n:
                raise ValueError('Insufficient unique winners')
            if 0<n<len(order) and score[order[n-1]]==score[order[n]]:
                print('tie',date,omit,key)
            choices[key] = set(order[:n])
        for j,r in enumerate(rows):
            assert y[q[j]]==r['actual'] and int(r['block'])==block[q[j]]
            status = 'known' if y[q[j]] in y[train] else ('hidden' if y[q[j]]==omit else 'natural')
            assert status==r['status']
            assert abs(float(r['score'])-top[j])<1e-12
            out = {k:winner[j] if j in ix else '' for k,ix in choices.items()}
            assert out['raw']==r['fixed']
            yield dict(date=date,omit=omit,clip=r['clip'],label=r['actual'],
                       status=status,supported=int(r['supported']),top=float(top[j]),gap=float(gap[j]),
                       winner=str(winner[j]) if gap[j]>0 else '',**out)


def bits(rows,predicate):
    return sum(1<<i for i,r in enumerate(rows) if predicate(r))


def objective(good,absent,wrong):
    return good,-(absent+wrong),-absent


def allowed(good,absent,wrong,cap,strict):
    return absent<=cap and wrong<=(0 if strict else good//9)


def upper_sets(rows,good,absent,wrong,cap,strict):
    # Process descending top then descending gap, grouping exact ties.
    # A rejected point blocks all later points with a gap <= its own.
    # For equal (largest rejected gap, error totals) retain most hits.
    groups = defaultdict(int)
    for i,r in enumerate(rows):
        if r['winner']:
            groups[r['top'],r['gap']] |= 1<<i
    states = {(float('-inf'),0,0):(0,0)}
    max_wrong = 0 if strict else good.bit_count()//9
    for (_,g),mask in sorted(groups.items(),reverse=True):
        h,f,w = ((mask&k).bit_count() for k in (good,absent,wrong))
        new = {}
        for (blocked,a,b),(n,chosen) in states.items():
            # When the group contains no errors, accepting dominates rejecting.
            if g<=blocked or f+w:
                key = (max(blocked,g),a,b)
                if key not in new or n>new[key][0]:
                    new[key] = (n,chosen)
            if g>blocked and a+f<=cap and b+w<=max_wrong:
                key = (blocked,a+f,b+w)
                if key not in new or n+h>new[key][0]:
                    new[key] = (n+h,chosen|mask)
        states = new
    return max((objective(n,a,b),mask) for (_,a,b),(n,mask) in states.items()
               if allowed(n,a,b,cap,strict))[1]


def cutoffs(rows,key):
    groups = defaultdict(int)
    for i,r in enumerate(rows):
        if r['winner']:
            groups[r[key]] |= 1<<i
    masks = [0]
    for v in sorted(groups,reverse=True):
        masks.append(masks[-1]|groups[v])
    return masks


def solve(rows,strict):
    good = bits(rows,lambda r:r['winner'] and r['winner']==r['label'])
    wrong = bits(rows,lambda r:r['winner'] and r['status']=='known' and r['winner']!=r['label'])
    absent = bits(rows,lambda r:r['status']!='known')
    cap = 0 if strict else absent.bit_count()//10
    def best(options):
        best_key,result = (0,0,0),0
        for mask in options:
            f = (absent&mask).bit_count()
            if f>cap:
                continue
            h = (good&mask).bit_count()
            w = (wrong&mask).bit_count()
            if allowed(h,f,w,cap,strict) and objective(h,f,w)>best_key:
                best_key,result = objective(h,f,w),mask
        return result
    top,gap = (cutoffs(rows,k) for k in ('top','gap'))
    result = dict(score=best(top),margin=best(gap),rectangle=best(a&b for a in top for b in gap),
                  monotone=upper_sets(rows,good,absent,wrong,cap,strict))
    scores = [(m&good).bit_count() for m in result.values()]
    assert max(scores[:2])<=scores[2]<=scores[3]
    if strict:
        bad = [r for i,r in enumerate(rows) if (wrong|absent)&(1<<i) and r['winner']]
        exact = bits(rows,lambda r:r['winner']==r['label'] and
                     not any(e['top']>=r['top'] and e['gap']>=r['gap'] for e in bad))
        assert exact==result['monotone']
    return result


def audit(rows,schedule):
    bad = [r for r in rows if r['winner'] and r['winner']!=r['label']]
    good = [r for r in rows if r['winner']==r['label']]
    def dominates(e,h):
        return e['top']>=h['top'] and e['gap']>=h['gap']
    frontier = [r for r in bad if not any(dominates(e,r) and not dominates(r,e) for e in bad)]
    for e in frontier:
        errors.append(dict(schedule=schedule,**e,blocked=sum(dominates(e,h) for h in good)))
    for d in sorted({r['date'] for r in rows}):
        daygood = [r for r in good if r['date']==d]
        print('date',schedule,d,'hits',len(daygood),'blocked',
              sum(any(dominates(e,h) for e in frontier) for h in daygood),
              'maximal_errors',sum(e['date']==d for e in frontier))


def analyze(rows,schedule,omit):
    sub = [r for r in rows if r['date']!=omit]
    for strict in (True,False):
        for method,mask in solve(sub,strict).items():
            chosen = [r for i,r in enumerate(sub) if mask&(1<<i)]
            assert all(r['winner'] for r in chosen)
            if method=='monotone':
                assert all(mask&(1<<j) for r in chosen for j,v in enumerate(sub)
                           if v['winner'] and v['top']>=r['top'] and v['gap']>=r['gap'])
            known = sum(r['status']=='known' for r in sub)
            h = sum(r['winner']==r['label'] for r in chosen)
            out = dict(schedule=schedule,drop=omit,zero=int(strict),method=method,known=known,hits=h,
                       wrong=sum(r['status']=='known' and r['winner']!=r['label'] for r in chosen),
                       coverage=round(h/known,6),passes=int(4*h>=known))
            for status in ('hidden','natural'):
                out[status] = sum(r['status']==status for r in sub)
                out['issued_'+status] = sum(r['status']==status for r in chosen)
            summary.append(out)
            if omit=='none':
                print('bound',schedule,int(strict),method,h,known,out['wrong'],out['issued_hidden'],
                      out['issued_natural'])
                for i,r in enumerate(sub):
                    witnesses[schedule,i][f'{method}_{int(strict)}'] = int(bool(mask&(1<<i)))


def write(key,records):
    with (here/f'id-frontier-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


if __name__=='__main__':
    data = list(score())
    old = read(root/'id-cohortnorm-forward.csv','902dff05155d9d0c945e874ad78899c8eaf33c537af630331b08bd76ca237e33')
    assert len(data)==len(old)==449
    for a,b in zip(data,old):
        for k,v in b.items():
            if k in ['gap','top']:
                assert abs(a[k]-float(v))<1e-12
                a[k] = float(v)
            else:
                assert str(a[k])==v
    errors,summary,witnesses = [],[],{}
    for panel in ('natural','masked','supported'):
        sample = [r for r in data if (r['omit']=='none')==(panel=='natural') and
                  (panel!='supported' or r['supported'])]
        print(panel,'ties',sum(not r['winner'] for r in sample))
        for i,r in enumerate(sample):
            witnesses[panel,i] = dict(schedule=panel,**r)
        audit(sample,panel)
        for omit in ['none']+sorted(set(r['date'] for r in sample)):
            analyze(sample,panel,omit)
    write('bounds',summary)
    write('errors',errors)
    write('witnesses',list(witnesses.values()))
