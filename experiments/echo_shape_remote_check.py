"""T-991. Alternative peak, duplicate and error calculations for the remote transfer."""
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import echo_shape_remote as core


def detect(x):
    # Only one possible strict winner in the 193-sample search window.
    prefix = np.r_[0,np.cumsum(np.diff(x.astype(np.int64))**2)]
    def energy(i):
        return int(prefix[i+10]-prefix[i-11])
    k = max(range(1216,1409),key=energy)
    e = energy(k)
    if any(energy(i)>=e for i in range(k-192,k+193) if i!=k):
        return None
    floor = median(energy(k+s*96) for s in range(-12,13) if abs(s)>=5)
    if e<4*floor:
        return None
    bins = [(int(prefix[k+96*(i+1)-1]-prefix[k+96*i-1]),-i) for i in range(3,20)]
    a,b = sorted(bins,reverse=True)[:2]
    if not a[0]:
        return None
    vals = x[k+287:k+1920]
    return k-1312,abs(a[1]-b[1]),bool(min(vals)==-32768 or max(vals)==32767)


def select(rows,prior,strict):
    counts = Counter()
    units = []
    used = set()
    for j,t in rows.items():
        u = t[:5]
        if len(u)<5 or any(a>=b for a,b in pairwise(t[:8])):
            counts['short']+=1
        elif u in used:
            counts['repeat']+=1
        else:
            units.append((j,u))
            used.add(u)
    result,library = {},[]
    for j,u in units:
        g = tuple(b-a for a,b in pairwise(rows[j]))
        if any(len(v)==len(g) and all(abs(a-b)<=1 for a,b in zip(g,v)) for v in prior):
            counts['file']+=1
            continue
        library.append(g)
        # A repeated opening is normally treated as the same row.
        others = [v for i,v in rows.items() if i!=j and
                  (strict or v[:5]!=u or any(a>=b for a,b in pairwise(v[:8])))]
        if any(abs(p-q)<=2 for p in u for seq in others for q in seq):
            counts['rival']+=1
        else:
            result[j]=u
    prior.extend(library)
    return result,counts


def run(roots,ipi,loader=core.load):
    check = core.extract(roots,ipi,loader,detect,select)
    # Recompute all row losses and weights without array operations.
    stats = defaultdict(list)
    for (rule,d,f),items in sorted(check.items()):
        if len(items)<2:
            continue
        rows = [r[2] for r in sorted(items)]
        losses = []
        for i,x in enumerate(rows):
            pred = (median(x[:4]),x[3],mean(x[:4]),median(rows[i-1][:4]),1)
            losses.append([abs(q-x[4]) for q in pred])
        assert np.array_equal(core.measure(items),losses)
        stats[rule,d].append(list(map(mean,zip(*losses))))
    for rule in ('all','clean','strict'):
        by_date = [list(map(mean,zip(*v))) for (key,d),v in stats.items()
                   if key==rule and d.startswith('2023')]
        if by_date:
            print('independent',rule,core.brief(map(mean,zip(*by_date))))
    return check


if __name__=='__main__':
    run(list(map(Path,sys.argv[2:])),Path(sys.argv[1]))
