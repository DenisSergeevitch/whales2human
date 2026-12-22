"""Recount from timestamp-keyed raw rows and compare against the scorer's CLI output.

The scorer is run as a separate process, only after this program has finished its
independent selections and probability calculations. No scorer helper is imported.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import numpy as np
import rdata
from scipy.special import expit

DIGEST = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIR = ("241a 241b","244a 245a","255b 255c","259a 259b")
TICK = 60000

def select(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong pinned input")
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    depth = m.depth_first.to_numpy(dtype=float,na_value=np.nan)
    buzz = m.BUZZ_pres.to_numpy(dtype=float,na_value=np.nan)
    lookup = {}
    for i, (name,t) in enumerate(zip(m.ind,m.datetime)):
        rows = lookup.setdefault(str(name).split("_")[-1],{})
        key = round(float(t)*1000)
        if key in rows: raise ValueError("Duplicate timestamp for a tag")
        rows[key] = i
    result = {}
    for k,pair in enumerate(PAIR):
        names = pair.split()
        for b in names:
            a = next(n for n in names if n!=b)
            A,B = lookup[a],lookup[b]
            # One possible A start on each minute grid. Generate its phase relative
            # to B's timestamp explicitly, not by indexing into the sorted table.
            origin = min(A)
            for t, bi in sorted(B.items()):
                start = t-2*TICK-(t-2*TICK-origin)%TICK
                try:
                    aw = [A[start+i*TICK] for i in (-3,-2,-1,0,1)]
                    bw = [B[t+i*TICK] for i in (-3,-2,-1,0,1,2)]
                except KeyError:
                    continue
                if not all(raw["fitBool_baseline"][i] for i in aw+bw): continue
                if not np.isfinite(depth[aw+bw]).all(): continue
                if not all(buzz[i] in (0,1) for i in aw[:-1]+bw[:3]): continue
                if buzz[aw[2]]: continue
                L = (depth[aw[3]]+depth[aw[4]])/2
                d1,d2,d3 = depth[bw[1:4]]
                if L<100 or d3<100 or abs(d3-L)<50: continue
                if L>d3:
                    if not (d2-d3 >=10 and d1>d3): continue
                else:
                    if not (d3-d2 >=10 and d3>d1): continue
                # A pass must fall inside the closed interval around the frozen
                # layer with radius 10 m less than the decision-time separation.
                radius = abs(L-d3)-10
                label = int(L-radius <= depth[bw[-1]] <= L+radius)
                features = [d3,L,abs(d3-L),d3-d2,d3-d1,depth[aw[4]]-depth[aw[3]],
                            sum(buzz[bw[:3]]),sum(buzz[aw[:2]]),int(d3<L)]
                key = (a,aw[3]+1,b,bi+1)
                result[key] = (k,label,int(buzz[aw[3]]),features)
    return result

def probabilities(rows):
    # Newton/IRLS, not L-BFGS. Rounding tolerances checked against printed rows.
    keys = list(rows)
    g,y,e,x = zip(*rows.values())
    g,y,e,x = np.asarray(g),np.asarray(y),np.asarray(e),np.asarray(x)
    out = {}
    for k in sorted(set(g)):
        train,test = g!=k,g==k
        mean,var = np.mean(x[train],axis=0),np.var(x[train],axis=0)
        design = np.column_stack((np.ones(len(g)),(x-mean)/np.sqrt(np.where(var>0,var,1))))
        X = design[train]
        pen = np.diag([0]+[1]*(X.shape[1]-1))
        w = np.zeros(X.shape[1])
        for _ in range(100):
            p = expit(X@w)
            H = X.T@(X*(p*(1-p))[:,None])+pen
            delta = np.linalg.solve(H,X.T@(p-y[train])+pen@w)
            w -= delta
            if np.max(abs(delta))<1e-10: break
        else: raise RuntimeError("Independent Newton fit failed to converge")
        for idx in np.flatnonzero(test):
            v = design[idx]@w
            out[keys[idx]] = (expit(v),expit(v+np.log(1.5)*(e[idx]-e[train].mean())))
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    path=parser.parse_args().archive
    rows = select(path)
    probs = probabilities(rows)
    output = subprocess.check_output([sys.executable,"-IB",str(Path(__file__).with_name("buzz_turnback.py")),
                                      str(path),"--details"],text=True)
    found, err = set(), 0.0
    for line in output.splitlines():
        if line.startswith("CASE "):
            _,a,ar,b,br,lag,layer,now,later,e,y,p0,p1 = line.split()
            key = a,int(ar),b,int(br)
            if key in found or key not in rows: raise AssertionError(key)
            found.add(key)
            assert rows[key][1:3] == (int(y),int(e)),key
            err=max(err,abs(probs[key][0]-float(p0)),abs(probs[key][1]-float(p1)))
    assert found==set(rows)
    if err>=2e-6: raise AssertionError(f"Probabilities disagree by {err}")
    print(f"Independent timestamp/interval selection: {len(found)} distinct row pairs, all exposure/outcome flags agree.")
    print(f"Independent Newton vs scorer probabilities: max absolute difference {err:.3g}. Same data, not replication.")
if __name__=="__main__": main()
