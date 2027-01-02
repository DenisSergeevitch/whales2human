"""Compare within-morning troughs to peaks with two snippets per period."""
import csv
from collections import defaultdict
from datetime import date
from itertools import combinations, product
from math import comb
from pathlib import Path
import numpy as np

folder = Path(__file__).resolve().parents[1]/"twilight"/"pieces"
sites = {
    "S3": (["dep01_s3","dep02_s3"],299,[.055,.029,.064]),
    "S9": (["dep02_s9_2"],187,[.107,.055,.126]),
    "S6": ([f"s6-near/dep0{k}_s6" for k in range(1,5)],655,[.091,.051,.070])
}
periods = [(-2.1,-1.5),(-.6,-.45,-.3,-.15),(.75,1.35)]
offsets = set(sum(periods,()))
choices = list(combinations(range(4),2))


def read(paths):
    data = defaultdict(dict)
    for path in paths:
        with (folder/(path+".csv")).open() as f:
            for r in csv.DictReader(f):
                t = float(r["offset_h"])
                key = (path,date.fromisoformat(r["date"]))
                assert t in offsets and t not in data[key]
                n = float(r["sperm"])
                data[key][t] = (n>=3, n>4*float(r["sec"]), float(r["high"])>=10)
    return data


def score(b, m, a):
    x, y = sum(b), sum(a)
    z = [m[i]+m[j] for i,j in choices]
    tn = sum(t<min(x,y) for t in z)
    pk = sum(t>max(x,y) for t in z)
    delta = [int(t<min(x,y))-int(t>max(x,y)) for t in z]
    return tn, pk, delta


def crosscheck(b,m,a):
    # A separate count based on the number of selected positive snippets.
    k = sum(m)
    lo, hi = sorted([sum(b),sum(a)])
    probs = [comb(k,i)*comb(4-k,2-i) for i in range(3)]
    assert sum(probs)==6
    return sum(probs[:lo]), sum(probs[hi+1:])


def audit(data, feature):
    counts, delta, weeks = [], [], defaultdict(list)
    for key in sorted(data):
        r = data[key]
        if r.keys()!=offsets:
            continue
        b,m,a = [[int(r[t][feature]) for t in p] for p in periods]
        low, high, z = score(b,m,a)
        assert (low,high)==crosscheck(b,m,a)
        path,dt = key
        weeks[path,(dt-date(1970,1,1)).days//7].append(sum(z)/6)
        counts.append([sum(b)/2,sum(m)/4,sum(a)/2,low/6,high/6,low>0,low==6])
        delta.append(z)
    arr = np.asarray(counts)
    data_by_week = np.array([[sum(weeks[k]),len(weeks[k])] for k in sorted(weeks)])
    n = len(data_by_week)
    g = np.random.default_rng(2802)
    total, days = data_by_week[g.integers(0,n,(20000,n))].sum(axis=1).T
    d1,d2 = (data_by_week.sum(axis=0)-data_by_week).T
    print(["positive","crowded","high"][feature],len(arr),"complete",n,"blocks")
    print("before dawn after, trough peak",np.round(arr[:,:5].mean(axis=0),6))
    print("any and all six trough counts",*arr[:,5:].sum(axis=0).astype(int))
    print("net, interval, leave-block range",np.round([np.mean(delta),*np.percentile(total/days,[2.5,97.5]),
                                                      min(d1/d2),max(d1/d2)],6))
    print("six choices",np.round(np.mean(delta,axis=0),6))


if __name__=="__main__":
    for z in product((0,1), repeat=8):
        groups = z[:2], z[2:6], z[6:]
        assert score(*groups)[:2] == crosscheck(*groups)
        if list(z) in [sorted(z),sorted(z,reverse=True)]:
            assert sum(score(*groups)[2])==0
    datasets = {}
    for site,(paths,n,reference) in sites.items():
        data = datasets[site] = read(paths)
        old = [[np.mean([int(v[t][1]) for t in window if t in v]) for window in periods]
               for v in data.values() if all(any(t in v for t in window) for window in periods)]
        print("crowded replay",site,len(old),np.round(np.mean(old,axis=0),6))
        assert len(old)==n
        np.testing.assert_allclose(np.mean(old,axis=0),reference,rtol=0,atol=.001)
    for site,data in datasets.items():
        print(site)
        for feature in range(3):
            audit(data,feature)
