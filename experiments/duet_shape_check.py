"""T-951. Shared reader, independent triple selection, distances and fits."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from math import fsum, log, sqrt
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import duet_shape as main


def predictions(rows,k,screen):
    X = np.array([r[5] if screen else r[5]+r[6] for r in rows],float)
    y = np.array([r[8] for r in rows])
    C = np.array([r[7] for r in rows])
    days = np.array([r[0] for r in rows])
    losses = []
    for day in sorted(set(days)):
        tr = days!=day
        te = list(np.where(~tr)[0])
        def fit(data):
            x = np.c_[np.ones(len(y)),data]
            sd = data[tr].std(0)
            reg = np.diag(np.r_[0,sqrt(10)*np.where(sd<1e-12,1,sd)])
            q,r = np.linalg.qr(np.vstack([x[tr],reg]))
            return x,np.linalg.solve(r,q[:tr.sum()].T@y[tr])
        base,beta = fit(X)
        col = [fit(np.c_[X,z]) for z in C.T]
        x,b = col[0]
        result = []
        for pos,j in enumerate(te):
            def cost(pred):
                if screen:
                    return abs(pred-y[j])
                if k=="nearest":
                    return abs(min(0,pred)-y[j])
                return abs(max(-1,min(1,pred))-y[j])
            donors = [te[pos-len(te)//2]] if screen else [i for i in te if i!=j]
            displaced = [cost(np.r_[x[j,:-1],x[i,-1]]@b) for i in donors]
            shifted = [cost(alt[j]@gamma) for alt,gamma in col[1:]]
            result.append([cost(base[j]@beta),cost(x[j]@b),cost(median(y[tr])),
                           np.mean(displaced),np.mean(shifted)])
        losses.append(np.mean(result,axis=0))
    return np.asarray(losses)


def recount(root):
    hz,v = main.spectra(root)
    for day,tag,seq in main.sessions(root):
        for j in range(2,len(seq)):
            b = seq[j]
            a = seq[j-1]
            i = a["codaNUM2018"]
            if (not a["usable"] or not b["usable"] or not b["role"] or not a["own"]
                    or i not in v or not a["code"] or a["dist"]<=20000 or len(a["g"])!=4
                    or not 500000<=b["start"]-a["end"]<=100000000):
                continue
            earlier = [c for c in seq[:j-1] if c["usable"] and c["role"]==b["role"]
                       and 500000<=a["start"]-c["end"]<=600000000]
            if not earlier:
                continue
            p = max(earlier,key=lambda c:c["end"])
            u = complex(*p["g"][:2])
            w = complex(*b["g"][:2])
            g = [complex(*a["g"][i:i+2]) for i in range(3)]
            dist = lambda x: -min(abs(c-x) for c in g)/sum(a["g"])
            phi = (w-u)/(g[0]-u) if u!=g[0] else 0.
            angle = phi.real/abs(phi) if phi else 0.
            v1 = [list(z/fsum(row) for z in row) for row in v[i].tolist()]
            strength = [max(r) for r in v1]
            texture = [fsum(abs(t-z) for t,z in zip(r,r[1:])) for r in v1]
            peak,rough = [],[]
            for shift in range(5):
                peak.append((5*strength[4-shift]-fsum(strength))/4)
                rough.append(abs(texture[-shift]-texture[1-shift])-
                             abs(texture[3-shift]-texture[4-shift]))
            o = [u]+g
            squares = [(abs(i-j)/sum(a["g"]))**2 for h,i in enumerate(o) for j in o[h+1:]]
            roles = {c["role"] for c in seq[:j-1] if c["role"] and c["role"]!=b["role"]}
            controls = squares+[b["role"]>2,log(b["role"]),log(1+len(roles))]
            ids = (p["row"],a["row"],b["row"])
            yield "nearest",ids,dist(w),dist(u),peak,controls
            yield "bearing",ids,angle,0.,rough,controls


def run(root):
    back = defaultdict(dict)
    for k,ids,y,prior,c,u in recount(root):
        assert ids not in back[k]
        back[k][ids] = [y,prior,*c,*u]
    n = 0
    for k,rows in main.panels(root).items():
        assert len(rows)==len(back[k])
        for r in rows:
            actual = [r[8],r[5][-1],*r[7],*r[6]]
            np.testing.assert_allclose(actual,back[k][r[3]],atol=1e-10,rtol=0)
        for original in (True,False):
            seq = [r for r in rows if not original or r[4]==2]
            for disjoint in (False,True):
                sample = []
                used = set()
                for r in sorted(seq,key=lambda r:(*r[:3],r[3][1])):
                    if not disjoint or not used.intersection(r[3]):
                        used.update(r[3])
                        sample.append(r)
                dates = Counter(r[0] for r in sample)
                keep = [r for r in sample if dates[r[0]]>1]
                assert keep==main.restrict(seq,disjoint)
                for screen in ([False,True] if original and not disjoint else [False]):
                    with redirect_stdout(StringIO()):
                        costs = main.score(k,keep,screen,True)[2]
                    alt = predictions(keep,k,screen)
                    np.testing.assert_allclose(costs,alt,atol=1e-9,rtol=0)
                    print(k,original,disjoint,screen,len(keep),alt.size,np.max(abs(alt-costs)))
                    n+=alt.size
    print("total losses",n)


if __name__=="__main__":
    run(Path(sys.argv[1]))
