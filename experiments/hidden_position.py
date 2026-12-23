"""Try to locate one simulated omission in a seven-click prefix."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
}
KEYS = [f"hide-{kind}-{diff}-{loss}" for kind in ("share", "log")
        for diff in ("step", "bend", "skip") for loss in ("abs", "sq", "max")
        if (diff,loss)!=("skip","max")] + ["hide-relative"]


def read(key, path):
    """As in T-983. Line numbers count from one with the CSV header."""
    fmt, digest = FILES[key]
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path.name)
    tally, omitted, data = Counter(), set(), []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for i, row in enumerate(csv.DictReader(source), 2):
            tally["total"] += 1
            try:
                stamp = row["Date"].replace("-", "/") if key=="S01" else row["date"]
                day = datetime.strptime(stamp.strip(), fmt).date().isoformat()
            except ValueError:
                tally["invalid"] += 1
                continue
            if key=="S02" and row["loc"].strip() in ("", "GAL"):
                omitted.add(day)
            if int(row["nClicks" if key=="S01" else "nclicks"])<7:
                tally["short"] += 1
                continue
            try:
                g = [float(row[f"ICI{j}"]) for j in range(1,7)]
                if not all(x>0 and np.isfinite(x) for x in g):
                    raise ValueError
            except ValueError:
                tally["bad"] += 1
                continue
            data.append((day,i,g))
    counts = Counter(d for d,_,_ in data)
    keep = [row for row in data if counts[row[0]]>=2]
    tally["singleton"] = len(data)-len(keep)
    print("audit",key,dict(tally))
    d, i, g = zip(*keep)
    return np.array(d), np.array(i), np.array(g), omitted


def erase(g, j):
    return np.c_[g[:,:j], g[:,j]+g[:,j+1], g[:,j+2:]]


def roughness(v):
    """Rows of six reconstructed shares, each summing to one."""
    res = []
    for x in (v,np.log(v)):
        for change in (np.diff(x),np.diff(x,n=2)):
            res.extend([abs(change).sum(1),(change**2).sum(1),abs(change).max(1)])
        skip = x[:,2:]-x[:,:-2]
        res.extend([abs(skip).sum(1),(skip**2).sum(1)])
    res.append((abs(np.diff(v))/(v[:,1:]+v[:,:-1])).sum(1))
    return np.array(res).T


def choose(visible):
    """Return probability assigned to each position with uniform tie breaking."""
    v = visible/visible.sum(1,keepdims=True)
    scores = []
    for j in range(5):
        half = v[:,j]*.5
        candidate = np.c_[v[:,:j], half, half, v[:,j+1:]]
        scores.append(np.c_[-v[:,j],roughness(candidate)])
    cost = np.stack(scores,axis=1)
    best = cost.min(1,keepdims=True)
    picks = abs(cost-best)<=np.maximum(1e-14,1e-12*abs(best))
    return picks/picks.sum(1,keepdims=True)


def score(g):
    return np.stack([choose(erase(g,j))[:,j,:] for j in range(5)],axis=1)


def summarize(key, d, i, correct):
    days = sorted(set(d))
    assert len(d)>=30 and len(days)>=5
    values = np.stack([correct[d==day].mean(0) for day in days])
    position = values.mean(0)
    mean = position.mean(0)
    gains = values[:,:,1:]-values[:,:,:1]
    paired = gains.mean(1)
    full = paired.mean(0)
    omit = (paired.sum(0)-paired)/(len(days)-1)
    central = gains[:,1:4].mean((0,1))
    rng = np.random.default_rng(4751)
    draws = rng.integers(len(days),size=(19999,len(days)))
    boot = np.vstack([paired[batch].mean(1) for batch in np.array_split(draws,40)])
    lower = np.quantile(boot,.05/34,axis=0)
    print("baseline",key,len(d),len(days),round(mean[0],9),*np.round(position[:,0],9))
    for j,name in enumerate(KEYS):
        print("test",key,name,*np.round([mean[j+1],full[j],lower[j],omit[:,j].min(),
              omit[:,j].max(),central[j],*gains[:,:,j].mean(0)],9))
        delta = correct[:,:,j+1]-correct[:,:,0]
        if delta.min()<0:
            row,slot = np.unravel_index(delta.argmin(),delta.shape)
            print("miss",key,name,int(i[row]),int(slot+2),*correct[row,slot,[0,j+1]])
    return full, lower, omit.min(0), central


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", type=Path, nargs=2, metavar=("S01","S02"))
    return parser.parse_args().paths


def main(paths):
    results = {}
    for key, path in zip(FILES,paths):
        d,i,g,omit = read(key,path)
        scores = score(g)
        results[key] = summarize(key,d,i,scores)
        if key=="S02":
            keep = np.array([x not in omit for x in d])
            results["noGAL"] = summarize("noGAL",d[keep],i[keep],scores[keep])
    tests = np.stack([results["S01"],results["S02"]])
    for j,name in enumerate(KEYS):
        if np.min(tests[:,0,j])<=0:
            verdict = "fail"
        elif np.min(tests[:,:,j])>0 and results["noGAL"][0][j]>0:
            verdict = "support"
        else:
            verdict = "open"
        print("verdict",name,verdict)


if __name__=="__main__":
    main(arguments())
