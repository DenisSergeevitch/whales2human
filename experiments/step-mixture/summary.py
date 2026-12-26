"""Aggregate by held unit, including fixed-model transfer under crossed pairings."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

names = ["noise","ramp","distributed","step","matched","independent-fixed","independent-fit"]


def summary(units):
    dates = sorted(units)
    years = np.array([int(d[:4]) for d in dates])
    x = np.array([units[d] for d in dates])
    assert len(set(years))>=2 and len(x)>=10 and np.isfinite(x).all()
    y = x[:,[3]]-x
    # Draw unit indices once. All contrasts share these resamples.
    idx = np.random.default_rng(352301).integers(len(x),size=(10000,len(x)))
    drop = np.stack([y[years!=yr].mean(0) for yr in sorted(set(years))])
    for j in range(y.shape[1]):
        if j==3:
            continue
        a = y[:,j]
        lo,hi = np.quantile(a[idx].mean(axis=1),[.025,.975])
        yield [names[j],len(x),int((a>0).sum()),a.mean(),lo,hi,drop[:,j].min(),drop[:,j].max()]


def collect(out):
    scores = defaultdict(dict)
    failures = np.zeros(5,dtype=int)
    main = map(json.loads,(out/"fits.jsonl").read_text().splitlines())
    extra = map(json.loads,(out/"extra.jsonl").read_text().splitlines())
    for f,g in zip(main,extra,strict=True):
        assert g["reference"]==f["theta"][3]
        failures += f["failed"]+[g["failed"]]
        key = (f["train"],f["test"],f["panel"],f["panel"])
        for d,v in f["scores"].items():
            assert d not in scores[key]
            scores[key][d] = v+g["scores"][d]
    assert len(scores)==6
    census = defaultdict(dict)
    with (out/"census.tsv").open() as stream:
        for a,b,t,u,d,*v in csv.reader(stream,delimiter="\t"):
            key = a,b,t,u
            assert d not in census[key]
            census[key][d] = list(map(float,v))
    assert len(census)==18
    for key,units in census.items():
        if key in scores:
            assert units.keys()==scores[key].keys()
            for d,v in units.items():
                np.testing.assert_allclose(v,scores[key][d][:5],rtol=0,atol=1e-9)
        else:
            scores[key] = units
    print("Failed starts, primary then independent",failures)
    print("Failed census starts",sum(json.loads(p.read_text())["failed"]
                                      for p in out.glob("S0?-census-?.json")))
    return scores


def main(out):
    score = collect(out)
    with (out/"contrasts.tsv").open("w") as f:
        writer = csv.writer(f,delimiter="\t",lineterminator="\n")
        writer.writerow("source target train test rival units positive mean low high minYear maxYear".split())
        criteria = defaultdict(list)
        for key,units in sorted(score.items()):
            for row in summary(units):
                writer.writerow([*key,*row])
                src,tgt,train,test = key
                if train==test=="random":
                    criteria[row[0]].append(row[3]>0 and row[6]>0 and (src!=tgt or row[4]>0))
        for name in ("distributed","matched","independent-fit","independent-fixed"):
            assert len(criteria[name])==4
            print("Primary pairings against",name,criteria[name])
    for src,tgt in (("S01","S02"),("S02","S01")):
        v = np.loadtxt(out/f"{tgt}-random.txt")
        assert v.shape==(9999,) and np.isfinite(v).all()
        print(tgt,"target 95%",np.quantile(v,[.025,.975]))
        for panel in ("order","random","census"):
            value = np.mean([x[3]-x[2] for x in score[src,tgt,"census",panel].values()])
            print(panel,value,"at least as large",int((v>=value).sum()))


if __name__=="__main__":
    main(Path(sys.argv[1]))
