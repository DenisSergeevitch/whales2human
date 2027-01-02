"""A weaker independent certificate using squared distances, with exact rationals."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from math import floor, isqrt
from pathlib import Path
from statistics import median, mean
import sys


def sqrt_bounds(x):
    scale = 10**15
    a = isqrt(floor(x*scale**2))
    return F(a, scale), F(a+1, scale)


def load(path):
    assert sha256(path.read_bytes()).hexdigest() == "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
    data = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if 7 <= n <= 10 and len(r["date"]) == 10:
                data[r["date"], r["loc"], r["coda_type"], r["clan_name"], n].append(
                    [1000*F(r[f"ICI{i}"]) for i in range(1,n)])
    for key, group in data.items():
        valid = [g for g in group if min(g)>0]
        ref = [median(col) for col in zip(*valid)]
        rows = [g for g in valid if all(abs(a/b-1)<=F(1,2) for a,b in zip(g,ref))]
        if len(rows)<8 or min(len(set(c)) for c in zip(*rows))==1:
            continue
        levels = list(map(mean,zip(*rows)))
        if max(levels)/min(levels)<F(13,10):
            yield key[0], rows


def choices(row):
    # Choose grid endpoints in [0,1] for floor(t+p) with phase shifted by 1/2.
    times = list(accumulate(row, initial=F(0)))
    edges = sorted({(-t)%1 for t in times}|{F(1)})
    for a,b in zip(edges,edges[1:]):
        z = [floor(t+(a+b)/2) for t in times]
        yield [v-u for u,v in zip(z,z[1:])]


def square_bounds(vv):
    # The squared norm after removal of the column mean.
    radius = max(abs(sum(map(min,vv))), abs(sum(map(max,vv))))
    lower = sum(min(v*v for v in row) for row in vv)-radius**2/len(vv)
    upper = sum(max(v*v for v in row) for row in vv)
    return lower, upper


def pairwise(rows):
    opts = [list(choices(row)) for row in rows]
    vectors = []
    for j, col in enumerate(zip(*rows)):
        midpoint = mean(col)
        divisor = sqrt_bounds(sum((v-midpoint)**2 for v in col))[1]
        vv = [[(r[j]-midpoint)/divisor for r in options] for options in opts]
        a,b = square_bounds(vv)
        assert a>0
        vectors.append((vv,sqrt_bounds(a)[0],sqrt_bounds(b)[1]))
    penalties = [[F(0)]*len(options) for options in opts]
    guard = F(0)
    # corr = 1 - (squared centered distance - squared difference of norms)
    #            / (twice the product of the norms). The two ones cancel.
    for lag in (1,5):
        m = len(vectors)-lag
        for j in range(m):
            x,lx,hx = vectors[j]
            y,ly,hy = vectors[j+lag]
            delta = [[a-b for a,b in zip(xx,yy)] for xx,yy in zip(x,y)]
            if lag == 1:
                factor = -1/(2*m*lx*ly)
            else:
                radius = max(abs(sum(map(min,delta))),abs(sum(map(max,delta))))
                guard += (radius**2/len(rows)+max(hx-ly,hy-lx)**2)/(2*m*lx*ly)
                factor = 1/(2*m*hx*hy)
            for row,vals in zip(penalties,delta):
                for i,v in enumerate(vals):
                    row[i] += factor*v**2
    return sum(map(min,penalties))-guard


def run(path):
    total, counts = defaultdict(F), defaultdict(int)
    groups=0
    for date, rows in load(path):
        total[date] += len(rows)*pairwise(rows)
        counts[date] += len(rows)
        groups+=1
    assert (groups,len(total),sum(counts.values())) == (75,32,1629)
    by_day = [v/counts[d] for d,v in total.items()]
    print("squared-distance lower bound",float(mean(by_day)))
    print("weakest deletion",float(min((sum(by_day)-v)/(len(by_day)-1) for v in by_day)))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
