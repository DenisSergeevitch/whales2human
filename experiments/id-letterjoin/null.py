"""One-sided paired alarm diagnostics, with equal date weights."""
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from math import isfinite, lcm
from pathlib import Path
import runpy
import sys
import numpy as np


def alarm(a, b):
    majority = sorted(a[:3])[1]
    return int(majority not in b[3:5])


def contrasts(rows):
    groups = defaultdict(list)
    for date, key, text, gaps in rows:
        if len(text) >= 5 and all(isfinite(x) and x >= .015 for x in gaps[:4]):
            groups[date, len(text)].append((sum(gaps[:2]), key, text))
    dates = defaultdict(list)
    intact = swapped = 0
    for (date, _), group in sorted(groups.items()):
        group.sort()
        j = 0
        while j+1 < len(group):
            x, _, a = group[j]
            y, _, b = group[j+1]
            j += 1
            if y > 1.10*x:
                continue
            j += 1
            old = alarm(a,a) + alarm(b,b)
            new = alarm(a,b) + alarm(b,a)
            dates[date].append(new-old)
            intact += old
            swapped += new
    print('intact swapped', intact, swapped)
    per_date, per_pair = [], []
    for _, values in sorted(dates.items()):
        scale = Fraction(1, 2*len(values)*len(dates))
        per_date.append(sum(values)*scale)
        per_pair.extend(x*scale for x in values)
    assert sum(per_date) == sum(per_pair)
    return per_date, per_pair


def sums(weights):
    result = [0]
    for w in weights:
        result = [s+d for s in result for d in (-w,w)]
    return sorted(result)


def compare(label, values):
    active = [x for x in values if x]
    n = len(active)
    print(label, 'positive negative zero',sum(x>0 for x in active),
          sum(x<0 for x in active), len(values)-n)
    if n <= 36:
        den = lcm(*(x.denominator for x in active))
        weights = [int(x*den) for x in active]
        a, b = sums(weights[:n//2]), sums(weights[n//2:])
        target = sum(weights)
        count = sum(len(b)-bisect_left(b,target-t) for t in a)
        print('exact',count,2**n,count/2**n)
    else:
        rng = np.random.default_rng(3570)
        weights = np.array(active,dtype=float)
        count = 0
        for start in range(0,99999,1000):
            signs = 2*rng.integers(2,size=(min(1000,99999-start),n))-1
            count += np.count_nonzero((signs*weights).sum(1) >= float(sum(active))-1e-12)
        print('simulation',count,99999,(1+count)/100000)


if __name__ == '__main__':
    source = Path(__file__).resolve().parents[1]/'spectrum-export/audit.py'
    for ocean, rows in zip(('Dominica','Galapagos'),runpy.run_path(str(source))['data'](Path(sys.argv[1]))):
        print(ocean)
        dates, pairs = contrasts(rows)
        print('dates pairs mean',len(dates),len(pairs),float(sum(dates)))
        compare('dates',dates)
        compare('pairs',pairs)
