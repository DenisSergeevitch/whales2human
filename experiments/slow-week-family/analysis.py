import json
from fractions import Fraction as F
from itertools import product
from math import sqrt
from statistics import mean

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("slow-angular-paired-response/result.json",
    "0bbb3b33bf7345f4d4c8a8d5b33fa92a313f743d388e037a9560449691eb967c")

doc = json.loads(''.join(rows))
weeks = doc["runs"]["primary"]["test"]["weekly"]


def integer(x):
    assert abs(12*x-round(12*x)) < 1e-8
    return round(12*x)


def rank(xs, adjust):
    cols = [[integer(r["effect"][i])-adjust*integer(r["lead"][i]) for r in xs]
            for i in range(len(doc["names"]))]
    denom = [sum(x*x for x in col) for col in cols]
    valid = [i for i,d in enumerate(denom) if d]

    def stats(signs):
        sums = [sum(v*s for v,s in zip(col,signs)) for col in cols]
        z = [sums[i]/sqrt(denom[i]) for i in valid]
        # z -> z |z| is monotone. Compare ranks as exact fractions.
        exact = max(F(sums[i]*abs(sums[i]),denom[i]) for i in valid)
        return max(z),mean(z),exact,doc["names"][valid[z.index(max(z))]]

    observed = stats([1]*len(xs))
    ref = [stats(seq) for seq in product([-1,1], repeat=len(xs))]
    tails = [sum(x[i] >= observed[i]-1e-10 for x in ref) for i in (0,1)]
    assert tails[0] == sum(x[2]>=observed[2] for x in ref)
    return (observed[3],round(observed[0],6),round(observed[1],6),
            *tails,len(ref),round(tails[0]/len(ref),6))


print("pairs",sum(r["n"] for r in weeks),"weeks",len(weeks))
print("omit strongest Zmax Zmean max_tail mean_tail total pmax")
for adjust in [0,1]:
    print("subtract lead",adjust)
    print("none",*rank(weeks,adjust))
    for w in weeks:
        print(w["week"],*rank([v for v in weeks if v!=w],adjust))
