"""Post hoc transfer sensitivity to the random matching in training only."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

here = Path(__file__).parent
c = run_path(str(here/"census.py"))
core = c["base"]
check = run_path(str(here/"check.py"))


def sample(groups,key,seed):
    rng = np.random.default_rng(seed)
    parts = defaultdict(list)
    for (stamp,_,_),rows in sorted(groups.items()):
        n = len(rows)
        if n < 10:
            continue
        d = "2015-03-31" if key=="S01" and stamp=="2015-04-01" else stamp
        ix = np.arange(n) if seed is None else rng.permutation(n)
        x = np.asarray([r[1] for r in rows])
        v = np.diff(x[ix[:2*(n//2):2]]-x[ix[1::2]],axis=1)/np.sqrt(2)
        norm = np.linalg.norm(v,axis=1)
        use = norm>1e-12
        parts[d].append(v[use]/norm[use,None])
    return {d:np.concatenate(v) for d,v in sorted(parts.items())}


def evaluate(theta,records,audit):
    mass = defaultdict(float)
    total = defaultdict(float)
    for date,n,_,_,x in records:
        score = c["fast"](3,theta[1],x)-c["fast"](2,theta[0],x)
        if audit:
            # The signed unit vector is recoverable from its outer product
            # up to a common sign. Use the largest diagonal as pivot.
            a = np.empty((len(x),3,3))
            i,j = c["I"],c["J"]
            a[:,i,j] = a[:,j,i] = x/(1+(i!=j))
            k = a.diagonal(axis1=1,axis2=2).argmax(axis=1)
            u = a[np.arange(len(x)),k,:]
            u /= np.linalg.norm(u,axis=1)[:,None]
            def other(mode,z):
                return np.log(np.mean([check["density"](m,u)
                                       for m in check["components"](mode,z)],axis=0))
            np.testing.assert_allclose(score,other(3,theta[1])-other(2,theta[0]),
                                       rtol=0,atol=1e-8)
        scale = n-(n%2==0)
        mass[date] += len(x)/scale
        total[date] += score.sum()/scale
    return {d:v/mass[d] for d,v in total.items()}


def main(pac,dom,out,src):
    paths = dict(S02=pac,S01=dom)
    tgt, = set(paths)-{src}
    groups = core["cells"](paths[src],src)
    records = c["design"](core["cells"](paths[tgt],tgt),tgt)
    ref = defaultdict(dict)
    with (out/"census.tsv").open() as f:
        for a,b,train,test,d,*v in csv.reader(f,delimiter="\t"):
            if a==src and test=="census":
                ref[train][d] = float(v[3])-float(v[2])
    for panel,seed in (("random",352325),("order",None)):
        model, = (r for r in map(json.loads,(out/"fits.jsonl").read_text().splitlines())
                  if r["train"]==src and r["held"] is None and r["panel"]==panel)
        result = evaluate(model["theta"][2:4],records,True)
        assert result.keys()==ref[panel].keys()
        assert max(abs(v-ref[panel][d]) for d,v in result.items())<1e-9
        class Discard:
            def writerow(self,row):
                pass
        expected = core["sample"](groups,src,panel,Discard())
        got = sample(groups,src,seed)
        assert expected.keys()==got.keys()
        for d,v in expected.items():
            np.testing.assert_allclose(v,got[d],rtol=0,atol=1e-13)
    dest = out/(src+"-refit.jsonl")
    done = list(map(json.loads,dest.read_text().splitlines())) if dest.exists() else []
    assert [r["i"] for r in done]==list(range(len(done)))
    with dest.open("a") as f:
        for i in range(len(done),499):
            batch = list(sample(groups,src,[352327,i]).values())
            assert len(batch)==len(expected) and all(map(len,batch))
            x = c["forms"](np.concatenate(batch))
            w = np.concatenate([np.full(len(u),1/len(u)) for u in batch])/len(batch)
            theta,fail = zip(*(core["fit"](m,x,w,objective=c["fast"]) for m in (2,3)))
            scores = evaluate(theta,records,i in (0,249,498))
            record = dict(i=i,theta=theta,fail=fail,scores=scores)
            f.write(json.dumps(record,allow_nan=False)+"\n")
            f.flush()
            done.append(record)
            if i%25==0:
                print(src,i+1,flush=True)
    v = np.array([np.mean(list(r["scores"].values())) for r in done])
    boundary = np.mean(list(ref["order"].values()))
    print(src,"above zero",sum(v>0),"percentiles",np.quantile(v,[.025,.5,.975]),
          "order",boundary,"as high",sum(v>=boundary),"failed starts",sum(sum(r["fail"]) for r in done))


if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],Path(sys.argv[3]),sys.argv[4])
