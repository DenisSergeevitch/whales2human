"""Follow-up to #1544. Run original folds and perturb only the query."""
import csv
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import numpy as np
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_verifier import verify,features,counts
with redirect_stdout(io.StringIO()):
    import id_coloration as study

p = study.p
y,day,keep = p['y'],p['days'],p['keep']
x = features(p)
idx = p['g']['idx']
bank = np.array([list(study.features(p,i)) for i in idx]).reshape(len(idx),5,2,30)
def lag(v):
    return p['lags'][np.mean([p['curve'](row) for row in v],axis=0).argmax()]
peaks = np.array([[lag(v) for v in study.filtered(p,i)] for i in idx])
assert np.array_equal(peaks[:,0],x[:,-1]) and np.allclose(bank[:,0,0],x[:,9:39])
answers = []
for t in p['g']['score_days']:
    test = (day==t)&keep
    for hide in sorted(set(y[test])):
        train = (day!=t)&(y!=hide)
        models = []
        for k in (0,1):
            matrices = [np.c_[x[:,:9],bank[:,m,k],peaks[:,m]] for m in range(5)]
            query = np.vstack([v[test] for v in matrices])
            out,_ = verify(matrices[0][train],y[train],day[train],query)
            models.append(np.array(out,dtype=object).reshape(5,-1))
        joint = np.where(models[0]==models[1],models[0],None)
        for j,i in enumerate(np.flatnonzero(test)):
            a = joint[:,j].tolist()
            veto = a[0] if a[0]==a[2]==a[3] else None
            answers.append([t,hide,y[i],idx[i],*a,veto])
names = [*study.conditions,'veto']
with (here/'id-coloration-open.csv').open('w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['date','omitted','label','clip',*names])
    writer.writerows(answers)
rows = np.array(answers,dtype=object)
assert len(rows)==583 and np.array_equal(rows[:,4],rows[:,5])
print('method subset missing false known right wrong withheld changed')
for m,name in enumerate(names):
    for col in (None,0,2):
        for value in (['all'] if col is None else sorted(set(rows[:,col]))):
            group = rows if col is None else rows[rows[:,col]==value]
            summary = counts(group[:,[0,1,2,m+4]])
            print(name,value,*summary,sum(group[:,4]!=group[:,m+4]))
            if m==0 and col is None:
                assert summary==(190,7,393,123,2,268)
