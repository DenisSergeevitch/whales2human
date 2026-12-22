"""Held-date filter sensitivity, with frozen anchors and unmodified enrollment."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_cepstrum import cepstrum
conditions = ('original','gain','plus','minus','echo')


def excluded(g,ids):
    shared = set()
    for i in ids:
        x,w = g['audio'][i],g['w']
        s = np.r_[0,np.cumsum(x*x)]
        energy = s[w:]-s[:-w]
        pos = np.searchsorted(g['keys'],energy)
        for k in np.flatnonzero(np.r_[g['keys'],-1][pos]==energy):
            for j,h in g['blocks'][energy[k]]:
                if j in ids and i!=j and np.array_equal(x[k:k+w],g['audio'][j][h:h+w]):
                    shared.update([i,j])
    return shared


def filtered(p,i):
    x = p['g']['audio'][i].astype(float)
    slots = np.array(list(p['peaks'](i)))[:,None]+np.arange(-88,353)
    assert slots.min()>=44 and slots.max()<len(x)
    a = x[slots]
    change = x[slots-1]/3
    return a,.5*a,a+change,a-change,a+.5*x[slots-44]


def features(p,i):
    for v in filtered(p,i):
        for fn in (p['curve'],lambda row:cepstrum(row)[p['lags']]):
            yield np.maximum.reduceat(np.mean([fn(row) for row in v],axis=0),p['starts'])


def evaluate(keep,title):
    for k,name in enumerate(('autocorrelation','cepstrum')):
        cells = []
        for day in sorted(set(days)):
            train = keep & (days!=day)
            test = keep & (days==day)
            w = np.zeros(len(y))
            for t in set(days[train]):
                for label in sorted(set(y)):
                    cell = train & (days==t) & (y==label)
                    w[cell] = train.sum()/(4*cell.sum())
            z = np.c_[rhythm,bank[:,0,k]]
            scale = StandardScaler().fit(z[train])
            model = LogisticRegression(solver='liblinear',C=1,max_iter=500,random_state=1)
            model.fit(scale.transform(z[train]),y[train],sample_weight=w[train])
            for i in np.flatnonzero(test):
                matrix = np.c_[np.tile(rhythm[i],(5,1)),bank[i,:,k]]
                predictions = model.predict(scale.transform(matrix))
                writer.writerow([title,name,day,ids[i],y[i],*predictions])
                result[i] = predictions==y[i]
            for label in sorted(set(y)):
                ok = result[test & (y==label)]
                cells.append(ok)
                print(title,name,day,label,len(ok),'hits',*ok.sum(0),'flips',*(ok!=ok[:,:1]).sum(0))
        all_ok = np.vstack(cells)
        balanced = np.mean([c.mean(0) for c in cells],axis=0)
        print(title,name,'balanced',*np.round(balanced,6))
        print(title,name,'hits',*all_ok.sum(0),'gains',*(all_ok & ~all_ok[:,:1]).sum(0),
              'losses',*(~all_ok & all_ok[:,:1]).sum(0))
        assert np.array_equal(all_ok[:,0],all_ok[:,1])


sys.argv = [str(here/'id_pair.py'),sys.argv[1],str(here/'id_waveform.py'),str(here/'id_pulse.py')]
with redirect_stdout(io.StringIO()):
    data = runpy.run_path(sys.argv[0])
p,g = data['p'],data['g']
mask = data['same'] & data['keep'] & np.isin(data['y'],['5560','5561'])
common = set.intersection(*(set(data['days'][mask & (data['y']==k)]) for k in ('5560','5561')))
mask &= np.isin(data['days'],list(common))
ids = np.array(g['idx'])[mask]
days,y,rhythm = [data[k][mask] for k in ('days','y','r')]
bank = np.array([list(features(p,i)) for i in ids]).reshape(len(ids),5,2,30)
assert np.allclose(bank[:,0,0],p['profile'][mask])
single = ~np.isin(ids,list(excluded(g,set(ids))))
assert len(ids)==50 and single.sum()==26
with (here/'id-coloration-anchors.csv').open('w',newline='') as f:
    export = csv.writer(f,lineterminator='\n')
    export.writerow(['clip','day','label','single','anchors','rhythm'])
    for j,i in enumerate(ids):
        export.writerow([i,days[j],y[j],int(single[j]),' '.join(map(str,p['peaks'](i))),
                         ' '.join(map(str,rhythm[j]))])
result = np.zeros((len(ids),5),dtype=bool)
print(*conditions)
with (here/'id-coloration-decisions.csv').open('w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['panel','model','day','clip','label',*conditions])
    evaluate(np.ones(len(ids),bool),'all')
    evaluate(single,'no_shared')
