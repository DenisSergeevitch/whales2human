"""Cross training and evaluation pairings, including the full pair census."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

census = run_path(str(Path(__file__).with_name("census.py")))
base = census["base"]


def parameters(out,src):
    fits = {}
    for line in (out/"fits.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["held"] is None and r["train"]==src:
            fits[r["panel"]] = r["theta"]
    fits["census"] = [json.loads((out/f"{src}-census-{m}.json").read_text())["theta"]
                      for m in range(4)]
    return fits


def evaluate(x,theta):
    return np.stack([census["fast"](m,z,x) for m,z in zip((0,1,2,3,2),theta+[theta[3]])],axis=1)


def grid(records, params, src, test, writer):
    seeds = {p:np.random.default_rng(352325) for p in ("random","order")}
    by_unit = defaultdict(list)
    for d,n,i,j,x in records:
        by_unit[d].append((n,i,j,x))
    matrices = defaultdict(list)
    for d,cells in sorted(by_unit.items()):
        totals = defaultdict(lambda:np.zeros(5))
        den = defaultdict(float)
        for n,i,j,x in cells:
            sel = {"census":slice(None)}
            loc = np.full((n,n),-1)
            loc[i,j] = loc[j,i] = np.arange(len(i))
            for panel,rng in seeds.items():
                ix = rng.permutation(n) if panel=="random" else np.arange(n)
                use = loc[ix[:2*(n//2):2],ix[1::2]]
                sel[panel] = use[use>=0]
            for train,theta in params.items():
                values = evaluate(x,theta)
                if train=="census":
                    mat = np.full((n,n),np.nan)
                    mat[i,j] = mat[j,i] = values[:,3]-values[:,2]
                    matrices[d].append(mat)
                for panel,indices in sel.items():
                    w = 1/(n-(n%2==0)) if panel=="census" else 1.
                    totals[train,panel] += values[indices].sum(axis=0)*w
                    den[train,panel] += w*len(values[indices])
        for (train,panel),v in totals.items():
            writer.writerow([src,test,train,panel,d,*(v/den[train,panel])])
    return matrices


def randomization(matrices):
    rng = np.random.default_rng(352322)
    results = []
    empty = 0
    for _ in range(9999):
        daily = []
        for cells in matrices.values():
            score = count = 0
            for mat in cells:
                n = len(mat)
                ix = rng.permutation(n)
                v = mat[ix[:2*(n//2):2],ix[1::2]]
                valid = v[~np.isnan(v)]
                score += valid.sum()
                count += len(valid)
            if count:
                daily.append(score/count)
            else:
                empty += 1
        results.append(np.mean(daily))
    return np.asarray(results),empty


def main(pac,dom,out):
    with (out/"census.tsv").open("w") as f:
        writer = csv.writer(f,delimiter="\t",lineterminator="\n")
        for src,tgt,path in (("S02","S01",dom),("S01","S02",pac)):
            records = census["design"](base["cells"](path,tgt),tgt)
            matrices = grid(records,parameters(out,src),src,tgt,writer)
            f.flush()
            a,empty = randomization(matrices)
            np.savetxt(out/f"{tgt}-random.txt",a)
            print("target",tgt,"empty units",empty,"central 95%",np.quantile(a,[.025,.975]))


if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],Path(sys.argv[3]))
