"""Verify the crossed comparison by counting sets by their winning reference."""
from fractions import Fraction
from math import comb, prod
import sys
import pandas as pd
import numpy as np


def data(area):
    dom = area == "DOM"
    x = pd.read_csv(sys.argv[1 if dom else 2], keep_default_na=False)
    x.columns = x.columns.str.lower()
    x = x.iloc[:4930].copy() if dom else x[x["loc"] == area].copy()
    x.date = pd.to_datetime(x.date, format="%d/%m/%Y" if dom else "%m/%d/%Y")
    for i, r in x[x.nclicks.isin([5, 6])].iterrows():
        g = [round(float(r["ici"+str(k)])*1e9) for k in range(1, int(r.nclicks))]
        if min(g) > 0:
            yield i+2, r.date, g


def norm(g):
    return [Fraction(v, sum(g)) for v in g]


def count(a, b):
    # If reference i wins on side A, require no earlier winner on A
    # (breaking same-side ties by row number) and every B distance greater.
    ways = 0
    for i, x in enumerate(a):
        if x >= b[i]:
            continue
        possible = np.count_nonzero((a > x) & (b > x))
        possible += np.count_nonzero((a[i+1:] == x) & (b[i+1:] > x))
        ways += comb(possible, 9)
    return ways


def check(g, refs):
    left, right = norm(g[:-1]), norm(g[1:])
    def distances(v):
        return [sum(abs(a-b) for a,b in zip(v,h)) for h in refs]
    x, y = distances(left), distances(right)
    order = {v:i for i,v in enumerate(sorted(set(x+y)))}
    a, b = (np.array([order[v] for v in side]) for side in (x,y))
    far = sum(min(l, r) > Fraction(1, 10) for l, r in zip(x, y))
    close = 1-prod(max(0, far-i)/(len(refs)-i) for i in range(10))
    return close, 0.5+(count(a,b)-count(b,a))/(2*comb(len(a),10))


cases, support = {}, []
for row in open(sys.argv[3]):
    if row.startswith("case "):
        _, area, source, day, line, value = row.split()
        cases[area, source, day, int(line)] = float(value)
parsed = {a:list(data(a)) for a in ["DOM","HEL","BAL"]}
for source, calls in parsed.items():
    bank = [norm(x) for _,d,x in calls if len(x)==4 and d.year<=2005]
    for area, rows in parsed.items():
        for i, d, g in rows:
            if len(g)==5 and d.year>2005:
                close, actual = check(g, bank)
                support.append((area, source, d, i, close, actual))
                expected = cases.pop((area, source, d.date().isoformat(), i))
                assert abs(actual-expected)<1e-12
    print("verified", source)
assert not cases

df = pd.DataFrame(support,columns=['area','src','d','i','close','actual'])
df = df[(df.area!='BAL') & (df.src!='BAL')].copy()
print(df.groupby(['area','src','d']).close.mean().groupby(level=[0,1]).mean())
keep = df.groupby(['area','i']).close.transform('min') >= .5
print(df[keep].groupby(['area','src']).agg({'i':'size','d':'nunique'}))
print(df[keep].groupby(['area','src','d']).actual.mean().groupby(level=[0,1]).mean())
