"""All-pair training and evaluation. See pairing.md. Keep output outside the checkout."""
import csv
import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np

base = run_path(str(Path(__file__).with_name("fit.py")))
I, J = np.triu_indices(3)


def forms(u):
    return np.ascontiguousarray(u[:,I]*u[:,J]*(1+(I!=J)))


def fast(mode,z,x,w=None):
    # Fold u' inv(Sigma) u into a dot product of six monomials.
    c = base["covariance"](mode,z)
    mats,logw = base["DESIGNS"][mode]
    sign, logdet = np.linalg.slogdet(c)
    assert (sign>0).all()
    inv = np.linalg.inv(c)
    coef = np.exp(logw-.5*logdet)
    factor = inv[:,I,J]
    if w is None:
        q = factor@x.T
        return np.log(coef @ (1/(q*np.sqrt(q))))
    total = 0.
    g = np.zeros_like(c)
    for lo in range(0,len(x),50000):
        y, wt = x[lo:lo+50000], w[lo:lo+50000]
        q = factor@y.T
        r = coef[:,None]/(q*np.sqrt(q))
        density = r.sum(axis=0)
        total -= wt @ np.log(density)
        post = r*(wt/density)
        outer = np.zeros_like(c)
        values = (post/q) @ y / (1+(I!=J))
        outer[:,I,J] = outer[:,J,I] = values
        g += 1.5 * (inv @ outer @ inv) - .5 * post.sum(axis=1)[:,None,None]*inv
    grad = np.einsum("cij,cpij->p",g,mats[:,1:])*np.exp(z)
    return total+1e-5*(z@z), -grad+2e-5*z


def test():
    rng = np.random.default_rng(352325)
    u = rng.normal(size=(53,3))
    u /= np.linalg.norm(u,axis=1)[:,None]
    w = rng.random(len(u))
    w /= w.sum()
    for m in range(4):
        z = rng.normal(size=base["DESIGNS"][m][0].shape[1]-1)
        a, g = fast(m,z,forms(u),w)
        b, h = base["density"](m,z,u,w)
        np.testing.assert_allclose(a,b,atol=1e-11)
        np.testing.assert_allclose(g,h,atol=1e-11)
        np.testing.assert_allclose(fast(m,z,forms(u)),base["density"](m,z,u),atol=1e-11)


def design(groups,archive):
    records = []
    for (stamp,_,_),rows in sorted(groups.items()):
        n = len(rows)
        if n < 10:
            continue
        d = "2015-03-31" if archive=="S01" and stamp=="2015-04-01" else stamp
        v = np.asarray([r[1] for r in rows])
        i,j = np.triu_indices(n,1)
        y = np.diff(v[i]-v[j],axis=1)/np.sqrt(2)
        size = np.linalg.norm(y,axis=1)
        keep = size>1e-12
        records.append((d,n,i[keep],j[keep],forms(y[keep]/size[keep,None])))
    return records


def array(records):
    mass = defaultdict(float)
    for d,n,_,_,x in records:
        mass[d] += len(x)/(n-(n%2==0))
    w = [np.full(len(x),1/(n-(n%2==0))/mass[d]/len(mass)) for d,n,_,_,x in records]
    return np.concatenate([r[-1] for r in records]),np.concatenate(w)


def train(groups, archive, out):
    test()
    records = design(groups,archive)
    x,w = array(records)
    print(archive,"used pairs",len(x),"total weight",w.sum(),flush=True)
    assert abs(w.sum()-1) < 1e-10
    with (out/(archive+"-mass.tsv")).open("w") as f:
        for d,n,i,j,u in records:
            print(d,n,n*(n-1)//2,len(i),sep="\t",file=f)
    for m in range(4):
        dest = out/f"{archive}-census-{m}.json"
        if not dest.exists():
            theta,failed = base["fit"](m,x,w,objective=fast)
            dest.write_text(json.dumps(dict(theta=theta,failed=failed)))
        print(archive,"model",m,"completed",flush=True)


if __name__=="__main__":
    _, key, csvpath, output = sys.argv
    train(base["cells"](csvpath,key),key,Path(output))
