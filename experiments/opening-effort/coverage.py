"""Support in the main model, independent of response laws and simulation code."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, nbinom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate


def deficit(profiles, pn, g, groups):
    # For each visit type retain probabilities of 0..9 marks. All increments
    # are nonnegative, so discarded counts >=10 cannot return below 10.
    empty = np.eye(10)[0]
    short, long = np.zeros((2,10))
    for x in profiles:
        runs = np.cumsum([np.roll(x, j) for j in range(4)], axis=0)
        part = [np.bincount(t)/len(x) for t in runs]
        full = empty
        for n, p in enumerate(pn[1:], 1):
            dist = np.convolve(full, part[(n-1)%4])[:10]
            if n % 4 == 0:
                full = dist
            bucket = long if n >= 10 else short
            bucket += dist*p/len(profiles)
    # Group status: empty, active with no long visit, at least one long visit.
    join = lambda a: a if g == 1 else np.convolve(a, a)[:10]
    zero = pn[0]*empty
    z, s, l = join(zero), join(zero+short), join(zero+short+long)
    # DP over independent groups. Absorb active at 12 and long at 5.
    dp = np.zeros((13, 6, 10))
    dp[0,0,0] = 1.
    for _ in range(groups):
        nxt = dp*z[0]
        for delta, prob in enumerate([s-z, l-s]):
            mass = np.zeros_like(dp)
            for i,p in enumerate(prob):
                mass[:,:,i:] += dp[:,:,:10-i]*p
            mass[11] += mass[12]
            if delta:
                mass[:,4] += mass[:,5]
            nxt[1:,delta:] += mass[:-1,:6-delta]
        dp = nxt
    return dp[-1,-1].sum()


def pilot(shape, g, loss, keep, h, groups):
    """Necessary conditions for 80% support. No cue or outcome assumptions."""
    # Equal independent probabilities of one or more visits with >=10 pairs.
    minimum = brentq(lambda q: binom.sf(4, groups, q)-.8, 0, 1)
    # Under the main count model also require >=12 contributing groups.
    k = np.arange(12, groups+1)
    def objective(rate):
        p = shape/(shape+rate*(h-.25)*keep)
        active = 1-(loss+(1-loss)*nbinom.pmf(0, shape, p))**g
        long = 1-(loss+(1-loss)*nbinom.cdf(9, shape, p))**g
        return binom.pmf(k, groups, active) @ binom.sf(4, k, long/active) - .8
    return minimum, brentq(objective, .1, 100)


def compute(root):
    data = validate.build(root/'S01/sperm-whale-dialogues.csv')
    rows = [data[k] for k in sorted(data, key=lambda k: (data[k].stamp, k[1]))]
    cues = [np.array([int(x.signal) for x in rows if x.tag == d]) for d in validate.DAYS]
    ns = np.array(list(map(len,cues)))
    shape = ns.mean()**2/(ns.var(ddof=1)-ns.mean())
    for r,(g,loss,keep) in enumerate([(1,.05,.85),(2,.20,.60)]):
        for h in (1,2,4):
            p = shape/(shape+4*(h-.25)*keep)
            # Neglected probability <= 384e-13 by union bound over visits.
            n = np.arange(int(nbinom.isf(1e-13,shape,p))+1)
            pn = (1-loss)*nbinom.pmf(n,shape,p)
            pn[0] += loss
            active, long = 1-pn[0]**g, 1-pn[:10].sum()**g
            for budget in (192,384):
                groups = budget//(g*h)
                k = np.arange(12,groups+1)
                upper = binom.pmf(k,groups,active) @ binom.sf(4,k,long/active)
                # Deficits are disjoint: five long visits imply >=50 pairs.
                a,b = [deficit([abs(x-u) for x in cues if len(x)],pn,g,groups) for u in (0,1)]
                minimum, rate = pilot(shape, g, loss, keep, h, groups)
                yield dict(regime=r,hours=budget,length=h,independent=groups,
                           active_mean=groups*active,long_mean=groups*long,count_pass=upper,
                           too_few_fast=a,too_few_late=b,support=upper-a-b,
                           long_group_fraction=long,necessary_group_probability=minimum,
                           necessary_rate=rate)


if __name__ == '__main__':
    rows = list(compute(Path(sys.argv[1])))
    with Path(sys.argv[2]).open('x', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
