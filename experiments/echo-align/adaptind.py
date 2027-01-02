"""Independent seeded drift simulation and cross-click calibration."""
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
import os
for k in ("VECLIB_MAXIMUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[k] = "1"
prior = run_path(str(HERE/"ind.py"))
np,align = prior["np"],prior["align"]
SHAPES = [(0,6,12,18,24),(0,4,13,19,32),(0,3,9,21,29),(0,8,11,23,31)]


def predict(direct, early):
    # Build channel Gram matrices per early click and add for the joint fit.
    padded = np.pad(direct,((0,0),(32,0),(0,0)))
    design = np.stack([padded[:,32-j:992-j,:] for j in range(33)],axis=-1)
    predicted = np.empty_like(direct)
    for c in range(2):
        X = design[:,:,c,:]
        gram = X[:2].transpose(0,2,1) @ X[:2]
        rhs = X[:2].transpose(0,2,1) @ early[:,:,c,None]
        for rows,g,b in (([0],gram[1],rhs[1]),([1],gram[0],rhs[0]),
                         ([2,3],gram.sum(0),rhs.sum(0))):
            ridge = .001*g.diagonal().mean()
            if ridge<=0:
                raise ArithmeticError
            L = np.linalg.cholesky(g+ridge*np.eye(33))
            weights = np.linalg.solve(L.T,np.linalg.solve(L,b))
            predicted[rows,:,c] = (X[rows]@weights)[:,:,0]
    return predicted[2:],quality(predicted[:2],early)


def quality(x,y):
    return sum(align(u,v) for u,v in zip(x,y))/2


def unit(x):
    norm = np.sqrt((x*x).sum(axis=(-1,-2),keepdims=True))
    if (norm<=0).any():
        raise ArithmeticError
    return x/norm


def simulate(a,b,noise,taps):
    i,x = a
    j,y = b
    taps_by_channel = np.zeros((2,33))
    w = .4*np.array([[.55,0,-.8,.2,0],[-.45,.75,0,-.25,.1]])
    taps_by_channel[:,taps] = w[::-1] if (i+j)%2 else w

    def path(source,k):
        result = np.zeros_like(source)
        for c,h in enumerate(taps_by_channel):
            d = max(0,k-1)*(12 if c==0 else 6)
            result[d:,c] = np.convolve(source[:,c],h)[:960-d]
        if k==3:
            result[:,0] *= -1
        return result

    direct = x + noise[:,0]*10**(-25/20)
    echo = np.stack([path(source,k) for k,source in enumerate(x)])
    power = np.linalg.norm(echo,axis=(1,2),keepdims=True)
    early = unit(echo[:2]+noise[:2,1]*power[:2]*10**(-15/20))*power[:2]
    predictions,base = predict(direct,early)
    late = np.stack([echo[2:], [path(y[k],k) for k in (2,3)],
                     [path(x[5-k],k) for k in (2,3)]])
    for db in (15,10):
        observed = unit(unit(late)+noise[2:,1]*10**(-db/20))*power[2:]
        values = np.array([quality(predictions,z) for z in observed])
        yield db,np.stack((values,values-base))


def replay(directory,manifest):
    if sha256(manifest.read_bytes()).hexdigest()!=prior["MANIFEST"]:
        raise ValueError("Unexpected stereo manifest")
    m = run_path(str(HERE.parent/"recheck-shared-echo-path/score.py"))
    donors,_,_ = m["inventory"](directory,manifest)
    original = {}
    for panel,a,b,scene in m["paired_scenes"](donors):
        if panel=="fixed":
            direct,echo,_ = scene
            pred,base = predict(direct,echo[:2])
            raw = quality(pred,echo[2:])
            original[a,b] = raw,raw-base
    keys = sorted(original)
    assert len(keys)==200
    rng = np.random.Generator(np.random.PCG64(712771))
    results = {(t,d):[] for t in SHAPES for d in (15,10)}
    for a,b in keys:
        pool = [v for k,v in original.items() if a not in k and b not in k]
        assert len(pool)==193
        cuts = np.sort(pool,axis=0)[38,:,None]
        noise = unit(rng.standard_normal((4,2,960,2)))
        for taps in SHAPES:
            try:
                scores = dict(simulate(donors[a],donors[b],noise,taps))
            except ArithmeticError:
                scores = {}
            for db in (15,10):
                values = scores.get(db)
                valid = values is not None and np.isfinite(values).all()
                results[taps,db].append((valid,values>=cuts if valid else np.zeros((2,3),bool)))
    omit = np.array([[c not in k for k in keys] for c in donors],int)
    assert np.all(omit.sum(axis=1)==196) and len(omit)==100
    for (shape,db),items in results.items():
        valid, decisions = zip(*items)
        for j,kind in enumerate(("echo","replacement","swap")):
            raw,adj = np.array(decisions)[:,:,j].T.astype(int)
            delta = adj-raw
            held = omit@delta
            yield dict(taps="-".join(map(str,shape)),db=db,kind=kind,total=len(items),
                       valid=sum(valid),raw=sum(raw),adaptive=sum(adj),added=sum(delta>0),
                       removed=sum(delta<0),omit_min=min(held),omit_max=max(held))


if __name__=="__main__":
    rows = list(replay(*map(Path,sys.argv[1:])))
    with (HERE/"adaptind.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
