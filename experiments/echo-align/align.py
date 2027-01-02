"""Fit on the first two clicks, align the held filtered predictions."""
import csv
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'recheck-shared-echo-path'))
import score as parent
import numpy as np

MANIFEST = '1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
METHODS = ('aligned','relaxed','shared','wrong')


def evaluate(case):
    if case is None:
        return None
    direct,echo,replacement = case
    weights = parent.fit(direct,echo)
    if weights is None:
        return None
    predictions = {i:parent.filter_window(direct[i],weights) for i in [2,3]}
    def window(i,y):
        return [parent.local_scores(predictions[i],y)[1],
                parent.local_scores(direct[i],y)[1],
                parent.similarity(predictions[i],y),
                parent.local_scores(predictions[5-i],y)[1]]
    scores = np.array([[window(i,obs[i]) for i in [2,3]]
                       for obs in (echo,replacement)],dtype=float)
    return scores.mean(axis=1) if np.isfinite(scores).all() else None


def summarize(panel,scenes,fixed,methods=METHODS):
    keys = sorted(scenes)
    ids = sorted({component for pair in keys for component in pair})
    valid = [k for k in keys if scenes[k] is not None]
    scores = np.array([scenes[k] for k in valid])
    cuts = []
    sizes = []
    for key in valid:
        pool = np.array([s[0] for k,s in fixed.items() if s is not None and set(k).isdisjoint(key)])
        sizes.append(len(pool))
        cuts.append(np.sort(pool,axis=0)[-((4*len(pool)+4)//5)])
    delta = scores[:,0]-scores[:,1]
    wins = delta>parent.TIE
    ties = abs(delta)<=parent.TIE
    credit = wins+0.5*ties
    omitted = np.array([credit[[c not in k for k in valid]].mean(axis=0) for c in ids])
    for j,method in enumerate(methods):
        gaps = omitted[:,0]-omitted[:,j]
        yield dict(panel=panel,method=method,total=len(keys),valid=len(valid),
                   wins=wins[:,j].sum(),ties=ties[:,j].sum(),losses=(delta[:,j]<-parent.TIE).sum(),
                   echo_calls=(scores[:,0,j]>=np.array(cuts)[:,j]).sum(),
                   false_calls=(scores[:,1,j]>=np.array(cuts)[:,j]).sum(),
                   min_pool=min(sizes),max_pool=max(sizes),components=len(ids),
                   omit_min=omitted[:,j].min(),omit_max=omitted[:,j].max(),
                   advantage_min=gaps.min(),advantage_max=gaps.max())


def main(directory,manifest):
    if hashlib.sha256(manifest.read_bytes()).hexdigest()!=MANIFEST:
        raise ValueError('Wrong S07 manifest')
    donors,_,_ = parent.inventory(directory,manifest)
    panels = {'fixed':{},'drift':{}}
    for panel,a,b,case in parent.paired_scenes(donors):
        panels[panel][a,b] = evaluate(case)
    assert panels['fixed'].keys()==panels['drift'].keys()
    rows = [r for panel,scenes in panels.items() for r in summarize(panel,scenes,panels['fixed'])]
    with (HERE/'align.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
