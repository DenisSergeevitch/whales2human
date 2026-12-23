"""One-lag two-choice and verification comparison."""
from collections import defaultdict
import csv
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import id_pulseshape_score as base
from id_pulseshape_type import disjoint


def evaluate(ids,a,b,kind):
    two = np.isin(y,ids)
    train = ~two & (days!=a)&(days!=b)
    mask = two if kind=='all' else two&(types=='1+1+3')
    if kind=='disjoint':
        mask &= good
        train &= good
    g = np.flatnonzero(mask&(days==a))
    t = np.flatnonzero(mask&(days==b))
    if any(not (y[r]==k).any() for r in (g,t) for k in ids):
        return
    prob = base.verify(pairs[:,:,39:40],train,t,g)
    if prob is None:
        return
    # Embed the distances from these two dates on a line up to
    # translation and reflection. Neither can change median distances.
    idx = np.r_[g,t]
    d = pairs[np.ix_(idx,idx,[39])][:,:,0]
    coord = d[d.max(1).argmax()]
    assert np.array_equal(abs(coord[:,None]-coord),d)
    centers = [np.median(coord[:len(g)][y[g]==k]) for k in ids]
    dist = abs(coord[len(g):,None]-centers)/44.1
    metrics = []
    for j,k in enumerate(ids):
        keep = y[t]==k
        row = []
        for matrix,cut in [(prob,.80),(-dist,-.10)]:
            true,false = matrix[keep].T[[j,1-j]]
            row += [(true>false).mean()+.5*(true==false).mean(),
                    (true>=cut).mean(),(false>=cut).mean()]
        metrics.append(row)
    result = np.mean(metrics,axis=0)
    print(kind,*ids,a,b,round(abs(centers[0]-centers[1])/44.1,5),*np.round(result,6))
    return result


if __name__ == '__main__':
    with np.load(sys.argv[1]) as z:
        pairs = z['pairs']
        base.y = y = z['labels']
        base.days = days = z['days']
        clips = z['clips']
    with (Path(__file__).parent/'s07-join-audit/clip-rows.csv').open() as f:
        links = {int(r['clip']):int(r['line']) for r in csv.DictReader(f)}
    with open(sys.argv[2],encoding='utf-8-sig') as f:
        rows = {i:r for i,r in enumerate(csv.DictReader(f),2)}
    types = np.array([rows[links[i]]['CodaType'] for i in clips])
    good = disjoint(Path(sys.argv[2]).parents[1]/'S07',clips)
    print('type ids dates separation_ms learned_accuracy true false median_accuracy true false')
    for kind in ('all','1+1+3','disjoint'):
        groups = defaultdict(list)
        for ids in combinations(np.unique(y),2):
            dates = sorted(set(days[y==ids[0]]) & set(days[y==ids[1]]))
            for a,b in combinations(dates,2):
                result = evaluate(ids,a,b,kind)
                if result is not None:
                    groups[ids].append(result)
        for ids,v in groups.items():
            print('pair',kind,*ids,*np.round(np.mean(v,axis=0),6))
        print('mean',kind,*np.round(np.mean([np.mean(g,axis=0) for g in groups.values()],axis=0),6))
