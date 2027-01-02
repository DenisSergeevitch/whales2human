"""Label-informed feasibility bounds, never used to choose a classifier."""
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from adapt import data, np


def gap(scores):
    n = scores.shape[1]
    k = (3*n+3)//4
    m = n//20
    order = np.sort(scores,axis=1)
    upper = order[:,-k,0].min()
    lower = order[:,-m-1,1:].max()
    # Directly verify the most restrictive echo cutoff on all conditions.
    counts = (scores>=upper).sum(axis=1)
    assert counts[:,0].min()>=k
    assert (counts[:,1:].max()<=m)==(upper>lower)
    return upper-lower


def main(directory,manifest):
    panels = data(directory,manifest,shapes=['A','B'])
    keys = sorted(panels['fixed',15])
    ids = sorted({c for k in keys for c in k})
    targets = [(s,d) for s in ('A','B') for d in (15,10)]
    raw = np.array([[panels[t][k] for k in keys] for t in targets])
    with (HERE/'adapt-bound.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['method','panel','comparisons','feasible','min_gap','max_gap'])
        for name,offset in [('absolute',0),('adaptive',1)]:
            v = raw[:,:,1:]-offset*raw[:,:,:1]
            for i,(shape,db) in enumerate(targets):
                g = gap(v[i:i+1])
                out.writerow([name,shape+str(db),1,int(g>0),g,g])
            g = gap(v)
            out.writerow([name,'joint',1,int(g>0),g,g])
            omitted = [gap(v[:,[c not in k for k in keys]]) for c in ids]
            out.writerow([name,'omit',len(ids),sum(g>0 for g in omitted),min(omitted),max(omitted)])


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
