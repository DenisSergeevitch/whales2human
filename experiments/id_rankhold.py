"""Abstain on a change of rank under training deletions."""
import csv
from hashlib import sha256
from itertools import accumulate,combinations
from pathlib import Path
import runpy
import sys
import tempfile

HERE = Path(__file__).resolve().parent
parent = HERE/'paired-profiles'
views = runpy.run_path(str(parent/'views.py'))
models = runpy.run_path(str(parent/'models.py'))


def boundary(x):
    # x is sorted. Absolute deviation from the median equals
    # the upper half sum minus the lower half sum, ignoring a middle item.
    prefix = list(accumulate(x,initial=0))
    def cost(i,j):
        h = (j-i)//2
        return prefix[j]-prefix[j-h]-prefix[i+h]+prefix[i]
    def mid(i,j):
        return (x[(i+j)//2]+x[(i+j-1)//2])/2
    n = len(x)
    best = min(((cost(0,k)+cost(k,n),k) for k in range(3,n-2) if x[k-1]<x[k]),
               default=None)
    if best is None:
        return None
    k = best[1]
    return (mid(0,k)+mid(k,n))/2


def score(bout,parity=None):
    scored = []
    for index,(row,test,original,n) in enumerate(models['evaluate'](bout,parity=parity)[1]):
        prior = [r.values(parity) for r in bout if r.values(parity) is not None
                 and models['earlier'](r.end,row.start)]
        assert len(prior)==n
        rec = dict(index=index,q=row.q)
        for side,key in enumerate('ab'):
            x = sorted(v[side] for v in prior)
            cut = boundary(x)
            rank = int(test[side]>cut)
            margin = abs(test[side]-cut)
            _,ranks,margins = models['predict'](original[side],test[side])
            assert (rank,margin)==(ranks[0]-1,margins[0])
            rec[key] = rank
            rec[key+'margin'] = margin
            stable = True
            for k in (1,2):
                for omit in combinations(range(n),k):
                    threshold = boundary([v for j,v in enumerate(x) if j not in omit])
                    if threshold is None or int(test[side]>threshold)!=rank:
                        stable = False
                rec[key+str(k)] = stable
        scored.append(rec)
    return scored


def records(root,parity=None):
    root = Path(root).resolve()
    result = []
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d/'S19A').symlink_to(root/'S19A',target_is_directory=True)
        (d/'pairs.csv').symlink_to(root/'coda-pairs-62225543.csv')
        for _,bout in views['prepare'](d):
            result.append(score(bout,parity))
    assert list(map(len,result))==[22,21 if parity is None else 18]
    return result


def summarize(bouts):
    for b,rows in enumerate(bouts,1):
        for k in range(3):
            for keys in ('a','b','ab'):
                chosen = [r for r in rows if not k or all(r[s+str(k)] for s in keys)]
                order = sorted(rows,key=lambda r:-min(r[s+'margin'] for s in keys))
                for label,sample in [('stable',chosen),('margin',order[:len(chosen)])]:
                    agree = sum(r['a']==r['b'] for r in sample)
                    withheld = sum(r['a']==r['b'] for r in rows)-agree
                    yield (b,k,keys,label,len(rows),len(sample),sum(r['a'] for r in sample),
                           sum(r['b'] for r in sample),len(sample)-agree,withheld)


if __name__ == '__main__':
    bouts = records(sys.argv[1])
    payload = ''.join(','.join(map(str,[b]+[int(r[k]) for k in
                      ('index','a','b','a1','b1','a2','b2')]))+'\n'
                      for b,rows in enumerate(bouts,1) for r in rows)
    print(sha256(payload.encode()).hexdigest())
    with (HERE/'id-rankhold.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('bout deletions gate rule total retained high_a high_b errors withheld_agreements'.split())
        out.writerows(summarize(bouts))
    with (HERE/'id-ranksplit.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('parity bout deletions gate rule total retained high_a high_b errors withheld_agreements'.split())
        for parity in (0,1):
            out.writerows((parity,*row) for row in summarize(records(sys.argv[1],parity)))
