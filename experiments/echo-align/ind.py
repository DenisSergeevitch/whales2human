"""Independent aligned echo scoring, with original matched scenes."""
import csv
from hashlib import sha256
import os
from pathlib import Path
from runpy import run_path
import sys

for env in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[env] = "1"

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
METHODS = ("aligned","relaxed","signed","reversed")
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"


def align(prediction, observed):
    # All shifts in descending order. Shape (121,2,960).
    shifts = sliding_window_view(np.pad(prediction,((60,60),(0,0))),960,axis=0)
    energy = np.einsum("ijk,ijk->ij",shifts,shifts)
    denom = np.sqrt(energy * np.sum(observed**2,axis=0))
    dots = np.abs(np.einsum("ijk,kj->ij", shifts, observed))
    values = np.divide(dots,denom,where=denom>0,out=np.zeros_like(dots))
    return values.max(axis=0).mean()


def score(scene):
    if scene is None:
        return None
    direct,echo,other = scene
    assert np.array_equal(echo[:2],other[:2])
    # Each row contains present through 24 preceding samples at step six.
    design = sliding_window_view(np.pad(direct,((0,0),(24,0),(0,0))),25,axis=1)[...,::-6]
    pred = np.empty_like(direct[2:])
    for ch in range(2):
        X = design[:2,:,ch,:].reshape(-1,5)
        penalty = 0.001*np.sum(X**2)/5
        if penalty<=0:
            return None
        A = np.vstack([X,np.eye(5)*np.sqrt(penalty)])
        b = np.r_[echo[:2,:,ch].ravel(),np.zeros(5)]
        weights = np.linalg.lstsq(A,b,rcond=None)[0]
        pred[:,:,ch] = design[2:,:,ch,:] @ weights
    scores = np.empty((2,2,4))
    for world, candidates in enumerate((echo,other)):
        for t,y in enumerate(candidates[2:]):
            norm = np.linalg.norm(pred[t])*np.linalg.norm(y)
            if norm<=0:
                return None
            scores[world,t] = (align(pred[t],y),align(direct[2+t],y),
                               np.vdot(pred[t],y)/norm,align(pred[1-t],y))
    return scores.mean(axis=1)


def panels(directory,manifest):
    if sha256(manifest.read_bytes()).hexdigest()!=MANIFEST:
        raise ValueError("Unexpected stereo manifest")
    m = run_path(str(HERE.parent/"recheck-shared-echo-path/score.py"))
    donors,clips,_ = m["inventory"](directory,manifest)
    print("clips, components, donors",len(clips),len({c[1] for c in clips}),len(donors))
    data = {"fixed":{},"drift":{}}
    for panel,a,b,scene in m["paired_scenes"](donors):
        data[panel][a,b] = score(scene)
    keys = sorted(data["fixed"])
    assert keys==sorted(data["drift"])
    cut = []
    sizes = []
    for key in keys:
        train = [v[0] for k,v in data["fixed"].items() if set(k).isdisjoint(key) and v is not None]
        sizes.append(len(train))
        rank = len(train)//5
        cut.append(np.partition(np.array(train),rank,axis=0)[rank])
    print("calibration size range",min(sizes),max(sizes))
    for name,panel in data.items():
        valid = np.array([panel[k] is not None for k in keys])
        values = np.array([panel[k] if panel[k] is not None else np.full((2,4),np.nan)
                           for k in keys])
        delta = values[:,0]-values[:,1]
        wins = delta>1e-10
        ties = np.abs(delta)<=1e-10
        credit = wins+0.5*ties
        hits = values[:,0]>=cut
        false = values[:,1]>=cut
        keep = np.array([[d not in k for k in keys] for d in donors],int)
        omitted = keep@credit
        for j,method in enumerate(METHODS):
            row = dict(panel=name,method=method,pairs=len(keys),valid=sum(valid),
                       wins=sum(wins[:,j]),ties=sum(ties[:,j]),hits=sum(hits[:,j]),
                       false=sum(false[:,j]),omissions=len(keep))
            for field,arr in (("n",keep.sum(axis=1)),("credit",omitted[:,j]),
                              ("gain",omitted[:,0]-omitted[:,j]),("hits",keep@hits[:,j]),
                              ("false",keep@false[:,j])):
                row[field+"_min"] = min(arr)
                row[field+"_max"] = max(arr)
            yield row


if __name__=="__main__":
    rows = list(panels(*map(Path,sys.argv[1:])))
    with (HERE/"ind.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
