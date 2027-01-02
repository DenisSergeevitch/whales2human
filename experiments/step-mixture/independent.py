"""Allow several changes per call, preserving each unnormalized marginal."""
import csv
import json
import sys
from itertools import product
from pathlib import Path
from runpy import run_path

import numpy as np

core = run_path(str(Path(__file__).with_name("fit.py")))


def build():
    parts = np.array(list(product(range(3),repeat=3)))
    mass = np.array([4/9,4/9,1/9])[parts].prod(axis=1)
    base = core['structure'](2)[0][0]
    basis = np.tile(base,(27,1,1,1))
    basis[:,4:] *= 1.5*parts[:,:,None,None]
    assert abs(mass.sum()-1)<1e-12
    return basis, np.log(mass)


core["DESIGNS"].append(build())


def moments(z):
    ref = core["covariance"](2,z)[0]
    t = np.exp(z[3:])
    for model in (3,4):
        c = core["covariance"](model,z)
        w = np.exp(core["DESIGNS"][model][1])
        np.testing.assert_allclose(np.average(c,axis=0,weights=w),ref)
        var = np.diagonal(c,axis1=1,axis2=2)
        fourth = var[:,:,None]*var[:,None,:]+2*c*c
        result = np.average(fourth,axis=0,weights=w)-np.outer(ref.diagonal(),ref.diagonal())
        expected = 2*ref**2
        expected += 3*np.diag(t*t)  # normal fourth moment, times the variance of conditional variance
        if model==3:
            expected -= .5*(np.outer(t,t)-np.diag(t*t))
        np.testing.assert_allclose(result,expected,atol=1e-8,rtol=1e-8)


def main(pac, dom, out):
    core['check']()
    tables = {}
    with (out/"extra-pairs.tsv").open("w") as stream:
        writer = csv.writer(stream,delimiter="\t",lineterminator="\n")
        for key,path in zip(("S02","S01"),(pac,dom)):
            data = core["cells"](path,key)
            for panel in ("random","order"):
                tables[key,panel] = core["sample"](data,key,panel,writer)
    assert (out/"extra-pairs.tsv").read_bytes() == (out/"pairs.tsv").read_bytes()
    dest = out/"extra.jsonl"
    done = dest.read_text().splitlines() if dest.exists() else []
    lines = (out/"fits.jsonl").read_text().splitlines()
    with dest.open("a") as stream:
        for i,line in enumerate(lines):
            main_fit = json.loads(line)
            if i < len(done):
                assert json.loads(done[i])["reference"]==main_fit["theta"][3]
                continue
            train,test,panel,d = (main_fit[k] for k in ("train","test","panel","held"))
            target = tables[test,panel]
            batch = [v for u,v in tables[train,panel].items() if u!=d]
            weights = np.concatenate([np.full(len(v),1/len(v)) for v in batch])/len(batch)
            z,failed = core["fit"](4,np.concatenate(batch),weights)
            ref = main_fit["theta"][3]
            if d is None:
                moments(ref)
                moments(z)
            scores = {u:[core["density"](4,th,target[u]).mean() for th in (ref,z)]
                      for u in main_fit["scores"]}
            stream.write(json.dumps(dict(reference=ref,theta=z,scores=scores,failed=failed),
                                    allow_nan=False)+"\n")
            stream.flush()
            print(i+1,len(lines),train,test,d,flush=True)


if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],Path(sys.argv[3]))
