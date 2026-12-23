"""Exploratory repertoire controls after scoring unseen pairs."""
from collections import defaultdict
import csv
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import id_pulseshape_score as base


def disjoint(folder,clips):
    sys.path.insert(0,str(Path(__file__).parent/'s07-join-audit'))
    from common import read_pcm
    samples = [read_pcm(str(folder/f'{i}.wav'))[0][:,0].astype(np.int64) for i in clips]
    index = defaultdict(list)
    width = 1102
    for i,x in enumerate(samples):
        for j in range(0,len(x)-width+1,width):
            b = x[j:j+width]
            if np.ptp(b):
                index[b@b].append((i,b))
    keys = np.array(sorted(index))
    keep = np.ones(len(clips),bool)
    for i,x in enumerate(samples):
        c = np.r_[0,np.cumsum(x*x)]
        energy = c[width:]-c[:-width]
        pos = np.searchsorted(keys,energy)
        for k in np.flatnonzero(np.r_[keys,-1][pos]==energy):
            for j,b in index[energy[k]]:
                if i!=j and np.array_equal(x[k:k+width],b):
                    keep[i] = keep[j] = False
    return keep


def evaluate(ids,a,b,kind):
    candidates = np.isin(y,ids)
    train = ~candidates & (days!=a)&(days!=b)
    mask = candidates if kind=='all' else candidates&(types=='1+1+3')
    if kind=='disjoint':
        mask &= independent
        train &= independent
    if kind=='prior':
        train &= days < b
    gallery = np.flatnonzero(mask&(days==a))
    test = np.flatnonzero(mask&(days==b))
    sizes = [sum(y[group]==k) for group in (gallery,test) for k in ids]
    if min(sizes)==0:
        return
    repertoire = np.stack([(types[test,None]==types[gallery[y[gallery]==k]]).mean(1)
                           for k in ids],axis=1)
    results = [repertoire]
    for features in models:
        p = base.verify(features,train,test,gallery)
        if p is None:
            return
        results.append(p)
    accuracy = []
    for p in results:
        per = []
        for j,k in enumerate(ids):
            r,w = p[y[test]==k].T[[j,1-j]]
            per.append((r>w).mean()+.5*(r==w).mean())
        accuracy.append(np.mean(per))
    print(kind,*ids,a,b,*sizes,*np.round(accuracy,6))
    return np.array(accuracy)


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
    assert [rows[links[i]]['IDN'] for i in clips] == list(y)
    types = np.array([rows[links[i]]['CodaType'] for i in clips])
    independent = disjoint(Path(sys.argv[2]).parents[1]/'S07',clips)
    print('retained',independent.sum(),'of',len(y))
    models = [pairs[:,:,:k] for k in (9,40,43)] + [pairs[:,:,39:40],pairs[:,:,9:40]]
    print('type left right earlier later counts(4) repertoire rhythm original waveform peak profile')
    for kind in ('all','1+1+3','disjoint','prior'):
        groups = defaultdict(list)
        for ids in combinations(np.unique(y),2):
            dates = sorted(set(days[y==ids[0]]) & set(days[y==ids[1]]))
            for a,b in combinations(dates,2):
                result = evaluate(ids,a,b,kind)
                if result is not None:
                    groups[ids].append(result)
        if not groups:
            print(kind,'no support')
            continue
        print(kind,'pairs',len(groups),'folds',sum(map(len,groups.values())),
              'mean',*np.round(np.mean([np.mean(g,axis=0) for g in groups.values()],axis=0),6))
