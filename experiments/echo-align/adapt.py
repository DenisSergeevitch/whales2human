"""Subtract two cross-predictions of early reference echoes."""
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import dense
from dense import align, parent, np

SHAPES = {'six':(0,6,12,18,24),'unequal':(0,4,13,19,32),
          'A':(0,3,9,21,29),'B':(0,8,11,23,31)}


def fit(direct,echo):
    weights = []
    for c in range(2):
        x = np.vstack([dense.design(p[:,c]) for p in direct])
        gram = x.T@x
        weights.append(np.linalg.solve(gram+.001*np.trace(gram)/33*np.eye(33),
                                       x.T@echo[:,:,c].ravel()))
    return weights


def predict(x,weights):
    return np.column_stack([np.convolve(x[:,c],w)[:len(x)] for c,w in enumerate(weights)])


def reference(direct,echo):
    scores = []
    for j in (0,1):
        weights = fit(direct[[j]],echo[[j]])
        scores.append(parent.local_scores(predict(direct[1-j],weights),echo[1-j])[1])
    return np.mean(scores)


def path(source,taps,weights,i):
    out = sum(parent.shift(source,h)*w for h,w in zip(taps,weights.T))
    if i>=2:
        for c,h in enumerate((12,6)):
            out[:,c] = parent.shift(out[:,c],h*(i-1))
        if i==3:
            out[:,0] *= -1
    return out


def draw(left,right,noise,taps,early_db):
    ca,x = left
    cb,y = right
    weights = .4*np.array([[.55,0,-.8,.2,0],[-.45,.75,0,-.25,.1]])
    if (ca+cb)%2:
        weights = weights[::-1]
    direct = np.array([s+n[0]*10**(-25/20) for s,n in zip(x,noise)])
    first = [path(s,taps,weights,i) for i,s in enumerate(x)]
    norm = list(map(np.linalg.norm,first))
    def observe(z,i,db):
        return parent.normalize(z+noise[i][1]*norm[i]*10**(-db/20))*norm[i]
    early = np.array([observe(first[i],i,early_db) for i in (0,1)])
    candidates = {}
    for i in (2,3):
        others = [parent.normalize(path(s,taps,weights,i))*norm[i] for s in (y[i],x[5-i])]
        for db in (15,10):
            candidates[db,i] = [observe(s,i,db) for s in (first[i],*others)]
    return direct,early,candidates


def late(direct,early,candidates):
    ref = reference(direct,early)
    w = fit(direct[:2],early)
    pred = {i:predict(direct[i],w) for i in (2,3)}
    for db in (15,10):
        scores = [[parent.local_scores(pred[i],z)[1] for z in candidates[db,i]] for i in (2,3)]
        yield db,np.r_[ref,np.mean(scores,axis=0)]


def data(directory,manifest,early_db=15,shapes=None):
    if align.hashlib.sha256(manifest.read_bytes()).hexdigest()!=align.MANIFEST:
        raise ValueError('manifest')
    donors,_,_ = parent.inventory(directory,manifest)
    fixed = {}
    for panel,a,b,case in parent.paired_scenes(donors):
        if panel=='fixed':
            direct,echo,_ = case
            fixed[a,b] = np.array([reference(direct,echo),*dense.evaluate(case),np.nan])
    out = {('fixed',15):fixed}
    rng = np.random.default_rng(712771)
    for a,b in sorted(fixed):
        noise = [[parent.normalize(rng.standard_normal((960,2))) for _ in range(2)] for _ in range(4)]
        for shape in shapes or SHAPES:
            for db,row in late(*draw(donors[a],donors[b],noise,SHAPES[shape],early_db)):
                assert np.isfinite(row).all()
                out.setdefault((shape,db),{})[a,b] = row
    return out


def decisions(panels):
    fixed = panels['fixed',15]
    keys = sorted(fixed)
    cuts = []
    for k in keys:
        scores = np.array([[v[1],v[1]-v[0]] for pair,v in fixed.items() if set(k).isdisjoint(pair)])
        assert len(scores)==193
        cuts.append(np.sort(scores,axis=0)[-155])
    for (shape,db),panel in panels.items():
        if shape=='fixed':
            continue
        v = np.array([panel[k] for k in keys])
        for j,label in enumerate(('echo','other','swap'),1):
            absolute = v[:,j]>=np.array(cuts)[:,0]
            adjusted = v[:,j]-v[:,0]>=np.array(cuts)[:,1]
            difference = adjusted.astype(int)-absolute.astype(int)
            omitted = [difference[[c not in k for k in keys]].sum() for c in sorted(set(sum(keys,())))]
            yield dict(shape=shape,db=db,candidate=label,n=len(keys),absolute=absolute.sum(),
                       adaptive=adjusted.sum(),gains=(difference>0).sum(),losses=(difference<0).sum(),
                       omit_min=min(omitted),omit_max=max(omitted))


if __name__ == '__main__':
    rows = list(decisions(data(*map(Path,sys.argv[1:]))))
    with (HERE/'adapt.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
