"""An order-free test on four log intervals. Keep row-level records private."""
import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np


DIGEST = {
    "S02":"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01":"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pairs":"61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
PROJECTION = np.array([[1,-2,1,0],[0,1,-2,1]])
OFFSETS = np.array([[0,1],[1,2],[2,1],[1,0]])
assert not np.any(np.diag(OFFSETS@PROJECTION))
CHOICES = np.asarray(list(product((0,1),repeat=4)))
FREQ = np.stack([(CHOICES[CHOICES.sum(1)%2==parity]-.5)@OFFSETS for parity in [0,1]])
MASK = np.arange(256)
SHIFT = [MASK[(MASK & (1<<j))==0] for j in range(8)]


def distinct_product(phases):
    """Last dimensions are n calls by 8 frequency slots. Leading axes batch cells."""
    n = phases.shape[-2]
    if n<8 or phases.shape[-1]!=8:
        raise ValueError("need at least 8 rows and exactly 8 factors")
    coeff = np.zeros((*phases.shape[:-2],256),dtype=complex)
    coeff[...,0] = 1
    for row in np.moveaxis(phases,-2,0):
        # Start from a snapshot. Each row may fill at most one still-unfilled slot.
        old = coeff.copy()
        for j,unused in enumerate(SHIFT):
            coeff[...,unused+(1<<j)] += old[...,unused]*row[...,j,None]
    return coeff[...,255]/float(math.perm(n,8))


def evaluate(log_gaps,h):
    x = np.asarray(log_gaps,dtype=float)
    if x.shape[-1]!=4 or not np.isfinite(x).all():
        raise ValueError("finite log intervals of exactly four positions required")
    u = x @ PROJECTION.T
    phases = np.exp(1j*h*(u[...,None,:,:]@FREQ.transpose(0,2,1)))
    estimates = np.stack([distinct_product(phases),phases.mean(-2).prod(-1)],axis=-1)
    if np.max(abs(estimates.imag))>1e-10 or np.max(abs(estimates))>1+1e-10:
        raise ArithmeticError("conjugate slot or magnitude check failed")
    return estimates[...,0,:].real-estimates[...,1,:].real


def read(path,source):
    if sha256(Path(path).read_bytes()).hexdigest()!=DIGEST[source]:
        raise ValueError("unrecognized file for "+source)
    with open(path,encoding="utf-8-sig",newline="") as f:
        for line,r in enumerate(csv.DictReader(f),2):
            yield line,r


def groups(path,src):
    ignore = {int(r[k]) for _,r in read("tools/coda-pairs.csv","pairs")
              if r["table"]=="DominicaCodas" for k in ("line","other_line")}
    labels,fmt = ((["date","grpvar","coda_type","nclicks"],"%Y-%m-%d") if src=="S02"
                  else (["Date","Unit","CodaType","nClicks"],"%d-%m-%Y"))
    cells = defaultdict(list)
    for line,r in read(path,src):
        if src=="S01" and line in ignore:
            continue
        day,group,kind,n = (r[k].strip() for k in labels)
        if any(s.upper() in ("","NA","#N/A","NAN","NONE") for s in (group,kind)):
            continue
        try:
            stamp = datetime.strptime(day.replace("/","-"),fmt).date().isoformat()
            if float(n)!=5:
                continue
            x = [math.log(float(r["ICI"+k])) for k in "1234"]
        except ValueError:
            continue
        if all(map(math.isfinite,x)):
            cells[stamp,group,kind].append((line,x))
            cells[stamp,group,None].append((line,x))
    return {k:v for k,v in cells.items() if len(v)>=10}


def aggregate(records):
    dates = defaultdict(list)
    for r in records:
        dates[r["date"]].append([r["score"],r["plugin"]])
    units = defaultdict(list)
    for d,v in dates.items():
        u = "2015-03-31" if d=="2015-04-01" and records[0]["archive"]=="S01" else d
        units[u].append(np.mean(v,axis=0))
    keys = sorted(units)
    x,y = np.array([np.mean(units[d],axis=0) for d in keys]).T
    years = np.array([int(u[:4]) for u in keys])
    if len(x)<10 or len(set(years))<2:
        raise ValueError("too little date coverage")
    rng = np.random.default_rng(352331)
    values = x[rng.integers(len(x),size=(10000,len(x)))].mean(1)
    low,high = np.quantile(values,[.025,.975])
    omit = (x.sum()-x)/(len(x)-1)
    drop = [x[years!=year].mean() for year in np.unique(years)]
    verdict = (1 if min(low,min(omit),min(drop))>0
               else -1 if max(high,max(omit),max(drop))<0 else 0)
    result = [len(records),sum(len(r["lines"]) for r in records),len(dates),len(keys),
              int(sum(x>0)),x.mean(),y.mean(),low,high,min(omit),max(omit),min(drop),max(drop)]
    return result,verdict


def run(pac,dom,output):
    verdicts = []
    print("archive h pooled cells calls dates units positive score plugin lo hi "
          "drop_unit_lo drop_unit_hi drop_year_lo drop_year_hi")
    for src,path in (("S02",pac),("S01",dom)):
        table = groups(path,src)
        for h,pooled in [(1.,False),(.5,False),(2.,False),(1.,True)]:
            records = []
            for key in sorted(k for k in table if (k[2] is None)==pooled):
                ids,values = zip(*table[key])
                a,b = evaluate(values,h)
                day,group,kind = key
                record = dict(archive=src,h=h,pooled=pooled,date=day,group=group,
                              type=kind,lines=ids,score=float(a),plugin=float(b))
                if output:
                    print(json.dumps(record,allow_nan=False),file=output)
                records.append(record)
            totals,verdict = aggregate(records)
            print(src,h,int(pooled),*totals[:5],*(f"{v:.12g}" for v in totals[5:]),flush=True)
            if h==1 and not pooled:
                verdicts.append(verdict)
    print("Shared primary departure",verdicts in ([1,1],[-1,-1]))


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pacific")
    p.add_argument("dominica")
    p.add_argument("--cells",type=argparse.FileType("x",encoding="utf-8"))
    args = p.parse_args()
    run(args.pacific,args.dominica,args.cells)
