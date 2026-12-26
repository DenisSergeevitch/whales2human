"""T-2267. Predict complete worksheet time recovery at a variable count."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit

here = Path(__file__).parent.resolve()
models = ('prior','M','MD','k','Mk','MDk')


def read(table):
    if sha256(table.read_bytes()).hexdigest()!='abbb160399c14906fe60c82d6bcd2fc6fc23a709527e87fde03051799bd38f57':
        raise ValueError(table)
    with table.open() as f:
        for r in csv.DictReader(f):
            h = np.fromstring(r['heights'],sep=' ')
            assert np.all(h[:-1]>=h[1:]) and len(h)<=13
            g = np.zeros(12)
            nz = np.flatnonzero(h[1:]>0)
            g[nz] = np.log(h[nz]/h[nz+1])
            k = int(g.argmax()+1)
            runner,m = sorted(g)[-2:]
            full = int(r['gap_full'])
            assert k==int(r['gap']) and full in (0,1)
            assert full<=int(r['gap_exact'])==int(k==int(r['count']))
            yield dict(panel=r['panel'],file=r['file'],day=r['day'],second=int(r['second']),
                       predicted=k,maximum=m,margin=m-runner,full=full,short=int(r['short']))


def write(key,rows):
    with (here/f'id-countambiguity-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def fit(rows):
    x = np.array([[r['maximum'],r['margin']] for r in rows])
    counts = np.eye(12)[[r['predicted']-1 for r in rows]]
    y = np.array([r['full'] for r in rows])
    for panel in ('Remote','S04'):
        train = np.array([r['panel']!=panel for r in rows])
        mu,sd = x[train].mean(0),x[train].std(0)
        z = (x-mu)/np.where(sd==0,1,sd)
        for key in models:
            n = int('M' in key)+int('D' in key)
            flags = counts if 'k' in key else counts[:,:0]
            design = np.column_stack((np.ones(len(rows)),z[:,:n],flags))
            a = design[train]
            b = np.zeros(a.shape[1])
            penalty = np.eye(len(b))
            penalty[0,0] = 0
            for _ in range(50):
                p = expit(a@b)
                grad = a.T@(p-y[train])+penalty@b
                if max(abs(grad))<1e-10:
                    break
                h = a.T@((p*(1-p))[:,None]*a)+penalty
                b -= np.linalg.solve(h,grad)
            assert max(abs(grad))<1e-10
            if 'D' in key:
                print(panel,'test',key,'training slopes M D',b[1],b[2])
            for i in np.flatnonzero(~train):
                rows[i][key] = y[train].mean() if key=='prior' else expit(design[i]@b)


def groups(rows,key):
    by = defaultdict(list)
    for r in rows:
        by[r[key]].append(r)
    return sorted(by.items())


def score(rows,weight):
    parts = [rows] if weight=='seconds' else [v for k,v in groups(rows,weight)]
    return {m:np.mean([np.mean([(r[m]-r['full'])**2 for r in part]) for part in parts]) for m in models}


def summaries(rows):
    for panel,batch in groups(rows,'panel'):
        subsets = {'all':batch,'exclude_one':[r for r in batch if r['predicted']>1]}
        for k,part in groups(batch,'predicted'):
            subsets[f'k_{k}'] = part
        for day,part in groups(batch,'day'):
            subsets['day_'+day] = part
            subsets['drop_'+day] = [r for r in batch if r['day']!=day]
        for name,part in subsets.items():
            weights = ('seconds','file','predicted') if name in ('all','exclude_one') else ('seconds',)
            for weight in weights:
                out = dict(panel=panel,subset=name,weight=weight,n=len(part),small=int(len(part)<100),
                           full=sum(r['full'] for r in part),short=sum(r['short'] for r in part),
                           ties=sum(r['margin']==0 for r in part),**score(part,weight))
                if name in ('all','exclude_one'):
                    print(*out.values())
                yield out


data = list(read(Path(sys.argv[1])))
assert len(data)==2657
fit(data)
print('panel subset weight n small full short ties',*models)
write('decisions',data)
write('summary',list(summaries(data)))
