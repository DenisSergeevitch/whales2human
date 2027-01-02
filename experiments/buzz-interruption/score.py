"""Leave one deployment block out. No donor information enters real fits."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from records import load, decisions, DIR, PAIRS, M, flag


def weights(d):
    dirs = np.unique(d)
    return sum((d==k)/np.sum(d==k) for k in dirs)/len(dirs)


def solve(x, y):
    penalty = np.eye(x.shape[1])*10
    penalty[0,0] = 0
    gram = x.T@x + penalty
    return gram, np.linalg.solve(gram,x.T@y)


def fit(data):
    rows = []
    d = data[:,0].astype(int)
    x, y = data[:,3:-3], data[:,2]
    r,o,l = data[:,-3:].T
    models = (x[:,:8], x, np.c_[x,r], np.c_[x,o], np.c_[x,l], np.c_[x,o,r])
    if len(set(d//2)) < 3:
        return None
    for g in np.unique(d//2):
        test = d//2==g
        w = weights(d[test])
        coef = [solve(z[~test],y[~test])[1] for z in models]
        errors = [(np.clip(z[test]@beta,0,120)-y[test])**2 for z,beta in zip(models,coef)]
        rows.append([g,test.sum(),r[test].sum(),coef[2][-1],*[w@e for e in errors]])
    return np.array(rows)


def display(mode, results, detail=False):
    if results is None:
        print(mode,"abstain")
        return
    if detail:
        for i,n,r,b,*loss in results:
            print(PAIRS[int(i)][0], int(n), int(r), f"{b:+.4f}", *[f"{a:.5f}" for a in loss],
                  f"{loss[1]-loss[2]:+.6f}")
    h,c,f,old,late,both = results[:,4:].mean(axis=0)
    print(f"{mode:9} {len(results):2} {int(results[:,1].sum()):4} {int(results[:,2].sum()):4}"
          f" {sum(results[:,3]<0):2} {h:.5f} {c:.5f} {f:.5f}"
          f" {h-f:+.5f} {c-f:+.6f} {old-f:+.5f} {late-f:+.5f} {old-both:+.5f}")


def donors(tags):
    paired = [a for a,b in DIR]
    disallowed = {a[:8] for a in paired} | {"sw19_248","sw19_250","sw19_253"}
    def separated(t):
        return all((t.lo>=tags[a].hi or t.hi<=tags[a].lo) and abs(t.lo-tags[a].lo)>43200000
                   for a in paired)
    return sorted(k for k,t in tags.items()
                  if k[:8] not in disallowed and len(t.buzz)>=50 and separated(t))


def place(tag, target, locked):
    if not locked:
        return tag.buzz-tag.lo+target.lo
    placed = []
    for (a,b),(c,d) in zip(tag.hunts,target.hunts):
        for start in tag.buzz[(tag.buzz>=a)&(tag.buzz<=b)]:
            placed.append(round(c+int(start-a)*(d-c)/(b-a)))
    return np.array(placed,dtype="i8")


def schedules(data,tags,names,draws,locked):
    z = np.zeros((len(data),len(draws)),bool)
    for k,(_,b) in enumerate(DIR):
        rows = data[:,0]==k
        q = data[rows,1].astype("i8")-20000
        options = [flag(place(tags[s],tags[b],locked),q-M,q) for s in names]
        z[rows] = np.asarray(options)[draws[:,k]].T
    return z


def gains(data,z):
    # Solve the block equations when one binary column is added.
    # Work in batches so memory does not scale with the number of fits.
    d = data[:,0].astype(int)
    y,x = data[:,2],data[:,3:-3]
    scores = []
    for g in np.unique(d//2):
        test = d//2==g
        X,T = x[~test],x[test]
        gram,beta = solve(X,y[~test])
        res = y[~test]-X@beta
        pred = T@beta
        w = weights(d[test])
        ref = w@((y[test]-pred.clip(0,120))**2)
        errors = []
        for j in range(0,z.shape[1],100):
            batch = z[:,j:j+100].astype(float)
            train = batch[~test]
            corr = X.T@train
            u = np.linalg.solve(gram,corr)
            slope = (res@train)/(10+train.sum(axis=0)-(corr*u).sum(axis=0))
            fit_y = pred[:,None]+(batch[test]-T@u)*slope
            errors.append(w@((y[test,None]-fit_y.clip(0,120))**2))
        scores.append(ref-np.concatenate(errors))
    return np.mean(scores,axis=0)


def challenge(data,tags,real):
    names = donors(tags)
    print("donors",len(names),*names)
    draws = np.random.default_rng(5740).integers(len(names),size=(2000,14))
    for locked in (False,True):
        z = schedules(data,tags,names,draws,locked)
        values = gains(data,z)
        print("hunts" if locked else "elapsed",f"positive={z.mean():.5f}",
              f"median={np.median(values):+.6f} cutoff={np.sort(values)[1899]:+.6f}",
              f">=real {sum(values>=real)}/2000 fraction={np.mean(values>=real):.4f}")


if __name__ == "__main__":
    tags = load(sys.argv[1])
    data = decisions(tags,verbose=True)
    results = fit(data)
    print("block n recent coefficient H C F old future both C-F")
    display("base",results,True)
    print("mode groups n recent neg H C F H-F C-F old-F future-F old-both")
    for mode in ("base","minus","plus","attach","omit","drop5","drop1","union","cut","plant"):
        display(mode,fit(decisions(tags,mode)))
    deleted = []
    for g,(a,b) in enumerate(PAIRS):
        other = fit(data[data[:,0].astype(int)//2!=g])
        display("-"+a,other)
        deleted.append(np.mean(other[:,5]-other[:,6]))
    print("deletion range",f"{min(deleted):+.6f} {max(deleted):+.6f}")
    real = np.mean(results[:,5]-results[:,6])
    assert abs(gains(data,data[:,[-3]])[0]-real)<1e-8
    print("real positive fraction",f"{data[:,-3].mean():.5f}")
    challenge(data,tags,real)
    challenge(data,load(sys.argv[1],True),real)
