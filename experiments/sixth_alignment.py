"""T-886. All 24 within-call arrangements of timing relative to a five-letter prefix."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sixth_code as code
import sixth_transfer as transfer


ORDERS = list(permutations(range(4)))


def panels(g, folder):
    gal = code.read(g, "minority")
    dom = []
    for line, day, name, s, gaps in transfer.join(folder):
        if (v := code.features(s,gaps,"minority")) is not None:
            dom.append((line,day,s[:5],float(s[:5].count(s[5])<3),*v))
    sizes = Counter(row[1] for row in dom)
    dom = [r for r in dom if sizes[r[1]]>=2]
    if (len(gal),len(dom)) != (91,12):
        raise ValueError("Earlier eligibility changed")
    return gal, dom


def cues(word, x):
    rare = "i" if word.count("a")>=3 else "a"
    at = [i for i,c in enumerate(word[1:]) if c==rare]
    z = [sum(x[perm[i]] for i in at)/len(at) for perm in ORDERS]
    # Independent construction by assigning each gap a binary weight.
    check = []
    for perm in ORDERS:
        weights = [word[1+perm.index(j)]==rare for j in range(4)]
        check.append(np.average(x[:4],weights=weights))
    np.testing.assert_allclose(z,check,atol=1e-13,rtol=0)
    return z


def forecast(x,y,train,test):
    primary = code.fit(x,y,train)[0](x[test])
    # Original-unit solver with a free intercept and scaled slope penalties.
    sd = np.std(x[train],axis=0)
    sd[sd<1e-12] = 1
    design = np.c_[np.ones(len(x)),x]
    penalty = np.diag(np.r_[0,sd])*np.sqrt(10)
    fit = np.linalg.lstsq(np.vstack((design[train],penalty)),
                          np.r_[y[train],np.zeros(len(sd)+1)],rcond=None)[0]
    check = np.clip(design[test]@fit,0,1)
    np.testing.assert_allclose(primary,check,atol=1e-10,rtol=0)
    return primary


def study(g,folder):
    gal,dom = panels(g,folder)
    rows = gal+dom
    day = np.array([r[1] for r in rows])
    y = np.array([r[3] for r in rows])
    x = np.array([r[5] for r in rows],float)
    z = np.array([cues(r[2],r[5]) for r in rows])
    np.testing.assert_allclose(z[:,0],[r[6][0] for r in rows],atol=1e-12)
    first = np.arange(len(rows))<len(gal)
    for label, sample in (("S03",first),("Dominica",~first)):
        scores,miss = [],[]
        print(label, sum(sample),len(set(day[sample])),sum(y[sample]))
        for d in sorted(set(day[sample])):
            train = first & (day!=d)
            test = sample & (day==d)
            base = forecast(x,y,train,test)
            p = np.array([forecast(np.c_[x,v],y,train,test) for v in z.T])
            loss = (np.vstack((p,base,p[1:].mean(axis=0)))-y[test])**2
            scores.append(loss.mean(axis=1))
            print(d,sum(test),*np.round(scores[-1][[0,-2,-1]],8))
            for j,i in enumerate(np.where(test)[0]):
                miss.append((loss[0,j]-loss[-1,j],rows[i][0],d,y[i],loss[0,j],loss[-1,j]))
        arr = np.array(scores)
        means = arr.mean(axis=0)
        print("identity history ensemble",*np.round(means[[0,-2,-1]],9))
        print("orders at least as good",sum(means[:24]<=means[0]+1e-12))
        for order,value in zip(ORDERS,means[:24],strict=True):
            print("".join(str(k+1) for k in order),round(value,9))
        gain = arr[:,-2:]-arr[:,0,None]
        boots = np.random.default_rng(40886).integers(0,len(arr),size=(9999,len(arr)))
        omit = (gain.sum(0)-gain)/(len(arr)-1)
        for j,rival in enumerate(("history","ensemble")):
            v = gain[:,j]
            print(rival, *np.round([v.mean(),*np.quantile(v[boots].mean(1),[.025,.975]),
                                     min(omit[:,j]),max(omit[:,j])],9),"wins",sum(v>1e-12))
        print("worst versus ensemble",*max(miss))


if __name__=="__main__":
    study(*map(Path,sys.argv[1:]))
