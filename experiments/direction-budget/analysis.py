from collections import Counter
from fractions import Fraction as F
from itertools import accumulate

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("paired-bend/result.txt",
    "ca9cb7ecece1fe875459d6e734bff4cf0e2210d2770500158108c910f50cedaf")

cases = []
for row in rows:
    if row.startswith("case "):
        _, day, key, _, _, travel, _, _, toward, away, recent = row.split()
        cases.append((day, int(key), *map(F, (travel, toward, away, recent))))
assert len(cases) == 57


def budget(sample, shift=0):
    # Units are metres of equal-date mean absolute error.
    counts = Counter(row[0] for row in sample)
    target = start = pooled_best = F(0)
    gains = []
    for day in counts:
        td = rd = F(0)
        for date, key, t, p, q, r in sample:
            if day != date:
                continue
            scale = counts[day] * len(counts)
            td += (t+shift)/scale
            rd += (r-shift)/scale
            gains.append((max(F(0), t-min(p,q))/scale, key))
        target += rd
        start += td
        pooled_best += min(td, rd)
    # Minimize loss at each budget by a second method.
    dp = [start] * (len(sample)+1)
    for g, _ in gains:
        dp = [dp[0]] + [min(y, x-g) for x,y in zip(dp, dp[1:])]
    ranked = sorted(gains, key=lambda x: (-x[0],x[1]))
    frontier = [start-v for v in accumulate([F(0)] + [x[0] for x in ranked])]
    assert frontier == dp

    def first(price):
        return next((i for i, loss in enumerate(dp) if loss < price), '-')

    if not shift:
        print('n travel recent best-day-rule attainable kRecent kDay best line')
        print(len(sample), *(round(float(x),6) for x in
                            [start,target,pooled_best,dp[-1]]),
              first(target), first(pooled_best), ranked[0][1])
        print("mean error at budget", [(i,round(float(dp[i]),6))
              for i in sorted({0,1,2,3,5,10,20,len(sample)}) if i < len(dp)])
    return first(target)


for label, sample in [('all',cases)] + [
        (kind+day, [x for x in cases if (x[0] == day) == (kind == 'only ')])
        for day in sorted({x[0] for x in cases}) for kind in ['only ','omit ']]:
    print(label)
    k = budget(sample)
    print("kRecent favourable, printed, adverse", budget(sample,-F(1,2000000)),
          k, budget(sample,F(1,2000000)))
