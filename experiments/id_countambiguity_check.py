"""Recount exact seconds with scalar logs and independently fit with BFGS."""
import csv
from hashlib import sha256
from math import log
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

here = Path(__file__).parent.resolve()
source = Path(sys.argv[1])
if sha256(source.read_bytes()).hexdigest()!='abbb160399c14906fe60c82d6bcd2fc6fc23a709527e87fde03051799bd38f57':
    raise ValueError(source)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def worksheet_times(root):
    """Optional independent reconstruction of the #2262 target, kept in memory."""
    import xlrd
    from collections import defaultdict
    marks = defaultdict(list)
    for name in ('paired-opening','inputs','may-audio'):
        for line in (here/(name+'.sha256')).read_text().splitlines():
            if not line.strip():
                continue
            digest,rel = line.split(maxsplit=1)
            if not rel.startswith(('Remote/','S04/')) or not rel.endswith('.xls'):
                continue
            path = root/rel
            if sha256(path.read_bytes()).hexdigest()!=digest:
                raise ValueError(path)
            panel = rel.split('/')[0]
            fs = 96000 if panel=='Remote' else 60000
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            first,col = (0,0) if panel=='Remote' else (1,4)
            rows = {tuple(round(v*fs) for v in sheet.row_values(i)[col:]
                          if isinstance(v,(int,float))) for i in range(first,sheet.nrows)}
            for row in rows:
                for t in row:
                    second,offset = divmod(t,fs)
                    marks[panel,path.stem,second].append(offset)
    return marks


marks = worksheet_times(Path(sys.argv[2])) if len(sys.argv)>2 else None
data = read(here/'id-countambiguity-decisions.csv')
summaries = read(here/'id-countambiguity-summary.csv')
x = []
labels = []
for r,t in zip(data,read(source),strict=True):
    assert all(r[k]==t[k] for k in ('panel','file','day','second'))
    h = list(map(float,t['heights'].split()))
    assert len(h)==13 and min(h)>0
    delta = [log(a)-log(b) for a,b in zip(h,h[1:])]
    m = max(delta)
    k = delta.index(m)+1
    delta.remove(m)
    margin = m-max(delta)
    assert k==int(r['predicted']) and abs(m-float(r['maximum']))<1e-10
    assert abs(margin-float(r['margin']))<1e-10
    full = int(t['gap_full'])
    assert full==int(r['full']) and k==int(t['gap'])
    if marks is not None:
        picks = sorted(map(int,t['picks'].split()[:k]))
        tol = 120 if t['panel']=='S04' else 192
        truth = sorted(marks[t['panel'],t['file'],int(t['second'])])
        assert len(truth)==int(t['count'])
        assert full==int(len(truth)==k and max(abs(a-b) for a,b in zip(picks,truth))<=tol)
    x.append([m,margin]+[int(k==j) for j in range(1,13)])
    labels.append(full)

for panel in ('Remote','S04'):
    test = np.array([r['panel']==panel for r in data])
    train = ~test
    a = np.array(x)
    a[:,:2] = (a[:,:2]-a[train,:2].mean(0))/a[train,:2].std(0)
    y = np.array(labels)
    for name in ('prior','M','MD','k','Mk','MDk'):
        if name=='prior':
            p = np.full(test.sum(),y[train].mean())
        else:
            ids = [i for i,k in enumerate('MD'+'k'*12) if k in name]
            z = np.column_stack((np.ones(len(data)),a[:,ids]))
            fit = z[train]
            def obj(b):
                v = fit@b
                return (np.logaddexp(0,v)-y[train]*v).sum()+b[1:]@b[1:]/2,fit.T@(expit(v)-y[train])+np.r_[0,b[1:]]
            result = minimize(obj,np.zeros(z.shape[1]),method='BFGS',jac=True,tol=1e-10)
            assert max(abs(result.jac))<1e-5
            p = expit(z[test]@result.x)
        assert np.max(abs(p-np.array([float(r[name]) for r in data if r['panel']==panel])))<1e-7
        errors = (y[test]-p)**2
        for s in summaries:
            if s['panel']!=panel:
                continue
            sub = s['subset']
            groups = {}
            for r,err in zip([r for r in data if r['panel']==panel],errors):
                if (sub=='all' or (sub=='exclude_one' and r['predicted']!='1') or sub=='day_'+r['day']
                    or sub=='k_'+r['predicted'] or (sub.startswith('drop_') and sub!='drop_'+r['day'])):
                    groups.setdefault(r.get(s['weight'],'overall'),[]).append(err)
            assert sum(map(len,groups.values()))==int(s['n'])
            assert abs(sum(sum(v)/len(v) for v in groups.values())/len(groups)-float(s[name]))<1e-7
print('Verified all gap choices, probabilities and Brier totals.')
if marks is not None:
    print('Reconstructed all full-time flags from worksheets.')
