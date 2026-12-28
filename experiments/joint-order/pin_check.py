"""Independent exhaustive checks of both pinning rules, including deletions."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product,permutations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pins import SCALE, ends, local


@lru_cache(None)
def complete(word):
    if not word:
        return [(0,Q(0))]
    rows = []
    for added in product((None,0,1), repeat=len(word)-1):
        u = [word[0]]
        for x,b in zip(added,word[1:]):
            if x is not None:
                u.append(x)
            u.append(b)
        n,k = len(u),sum(u)
        change = sum(i!=j for i,j in zip(u,u[1:]))
        rows.append((n-len(word),change-Q(2*k*(n-k),n)))
    return rows


def check(t,old,d):
    n = len(t)
    modes = ('both','listed','corrected','either pin')
    score = {(mode,e,m):Q(100) for mode in modes for e in range(n+1)
             for m in range(n)}
    choices = {}
    trials = 0
    for k in range(n+1):
        for order in permutations(range(n),k):
            for y in product((0,1),repeat=k):
                cost = n-k+sum(x!=old[j] for j,x in zip(order,y))
                for mode in modes:
                    lower = [t[j] if ((mode in ('listed','either pin') and old[j]) or
                                      (mode in ('corrected','either pin') and x))
                             else t[j]-d for j,x in zip(order,y)]
                    if any(lower[i]>=t[order[j]] for j in range(k) for i in range(j)):
                        continue
                    if k==n:
                        choices[mode,y] = min(cost,choices.get((mode,y),n+1))
                    for m,val in complete(y):
                        trials += 1
                        score[mode,cost,m] = min(score[mode,cost,m],val)
    for y in product((0,1),repeat=n):
        assert len({choices[mode,y] for mode in modes[1:]})==1
    checked = 0
    for mode in modes:
        test = 'corrected' if mode=='either pin' else mode
        answer = local(old,ends(t,d),test,n)
        for e in range(n+1):
            for m in range(n):
                exact = min(score[mode,i,j] for i in range(e+1) for j in range(m+1))
                assert int(answer[:e+1,:m+1].min()) == (exact*SCALE)//1
                checked += 1
    return trials,checked,2**n


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    totals = [0,0,0]
    for n in range(1,5):
        for times in ((0,1,2,3),(0,1,4,5),(0,3,4,9)):
            for delay in (0,2,4):
                for word in product((0,1),repeat=n):
                    out = check(times[:n],word,delay)
                    totals = [a+b for a,b in zip(totals,out)]
    print('valid assignments with insertion choices',totals[0])
    print('budget comparisons',totals[1])
    print('minimum flip costs for target words, three pin rules agree',totals[2])
