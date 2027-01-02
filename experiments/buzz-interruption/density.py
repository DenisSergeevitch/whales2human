"""Exploratory challenges fixed after the first run."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from records import load, decisions, DIR, M
from score import gains, fit, display, weights, solve


def rotate(data):
    rng = np.random.default_rng(5745)
    keys = np.column_stack((data[:,0],data[:,1]//1800000)).astype("i8")
    groups, labels = np.unique(keys,axis=0,return_inverse=True)
    z = np.zeros((len(data),2000),bool)
    varying = 0
    for i in range(len(groups)):
        idx = np.flatnonzero(labels==i)
        n = len(idx)
        moves = rng.integers(n,size=2000)
        v = data[idx,-3]
        varying += int(np.ptp(v)>0)
        z[idx] = v[(np.arange(n)[:,None]-moves)%n]
        assert (z[idx].sum(axis=0)==v.sum()).all()
    return z,len(groups),varying


def history(data,tags,change):
    out = data.copy()
    keep = np.ones(len(out),bool)
    for i,(name,_) in enumerate(DIR):
        rows = np.flatnonzero(data[:,0]==i)
        q = data[rows,1].astype("i8")-20000
        tag = tags[name]
        if change=="union":
            out[rows,11:14] = np.column_stack([tag.any.seconds(q-M,q)/60,
                tag.any.seconds(q-2*M,q-M)/60, tag.any.seconds(q-5*M,q-2*M)/180])
        else:
            keep[rows] = tag.inside(q-6*M,q,"base")
            out[rows[keep[rows]],11:16] = np.column_stack(tag.history(q[keep[rows]]-M))
    out[:,16] = abs(out[:,7]-out[:,14])
    out[:,17] = out[:,4]*out[:,11]
    return out[keep],data[keep]


def artificial(data, seconds, marks):
    # All artificial responses have the same design and folds.
    d = data[:,0].astype(int)
    x = data[:,3:-3]
    f = data[:,3:-2]
    targets = np.tile(data[:,2,None], (1,len(marks)))
    where = data[:,-3]==1
    targets[where] = np.maximum(0,targets[where]-seconds*marks.T)
    neg = np.zeros(len(marks),int)
    diff = []
    for g in np.unique(d//2):
        test = d//2==g
        w = weights(d[test])
        loss = []
        for design in (x,f):
            beta = solve(design[~test],targets[~test])[1]
            pred = (design[test]@beta).clip(0,120)
            loss.append(w@((pred-targets[test])**2))
        neg += beta[-1]<0
        diff.append(loss[0]-loss[1])
    return np.mean(diff,axis=0),neg


if __name__ == "__main__":
    tags = load(sys.argv[1])
    data = decisions(tags)
    z,n,v = rotate(data)
    scores = gains(data,z)
    cutoff = np.sort(scores)[1899]
    real = gains(data,data[:,[-3]])[0]
    print("groups",n,"varying",v,"rate %.6f changed %.6f"%(z.mean(),(z!=data[:,[-3]]).mean()))
    print("rotation: median %+.6f cutoff %+.6f real %+.6f at least real %d/2000"%
          (np.median(scores),cutoff,real,sum(scores>=real)))
    print("mode groups n recent neg H C F H-F C-F old-F future-F old-both")
    both,_ = history(data,tags,"union")
    old,matched = history(data,tags,"earlier")
    display("A union",fit(both))
    display("A earlier",fit(old))
    display("matched",fit(matched))
    marks = np.random.default_rng(5746).random((1000,int(data[:,-3].sum())))<.2
    print("seconds 6negative gain>0 both both>cutoff rank50 median rank950")
    for seconds in (5,10,20):
        dif,neg = artificial(data,seconds,marks)
        good = (dif>0)&(neg>=6)
        print(seconds,sum(neg>=6),sum(dif>0),sum(good),sum(good&(dif>cutoff)),
              "%+.6f %+.6f %+.6f"%(np.sort(dif)[49],np.median(dif),np.sort(dif)[949]))
