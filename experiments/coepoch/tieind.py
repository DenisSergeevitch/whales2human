"""Independent, integer-only synthetic drift replay."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from random import Random

US = 2000000
MS = US*1000
TOL = 5*MS
SLOPES = (-825,-350,175,725)


def arms(i):
    rng = Random(73190+i)
    steps = [rng.randint(550000,1150000) for _ in range(120)]
    a = [t*US for t in accumulate(steps)]
    half = (a[-1]+1000000*US)//2
    slope,lag = SLOPES[i%4],(-317,183,409)[i%3]
    b = [t+lag*MS+slope*((t-half)//1000000) for t in a]
    noisy = [t+rng.randint(-2500,2500)*US for t in b]
    gaps = steps[1:]
    rng.shuffle(gaps)
    foil = [t*US for t in accumulate([steps[0]]+gaps)]
    for name,y in (("exact",b),("jitter",noisy),("thin",noisy),("foil",foil)):
        split = foil if name=="foil" else a
        halves = []
        for early in (True,False):
            xh = [t-half for t in a if (t<half)==early]
            yh = [t-half for j,t in enumerate(y) if (split[j]<half)==early
                  and (name!="thin" or j%4)]
            halves.append((xh,yh))
        yield name,slope,lag,half,halves


def project(x,s):
    return [t+(t//1000000)*s for t in x]


def match(x,y,lag):
    count = residual = pos = 0
    for t in x:
        target = t+lag*MS
        pos = bisect_left(y,target-TOL,pos)
        if pos<len(y) and y[pos]<=target+TOL:
            count += 1
            residual += abs(y[pos]-target)
            pos += 1
    return count,residual


def search(x,y):
    # With >10 ms spacing no endpoint has two feasible matches at any lag.
    assert all(v-u>2*TOL for u,v in zip(y,y[1:]))
    best, contenders = -1,[]
    for s in range(-1000,1001,25):
        z = project(x,s)
        assert all(v-u>2*TOL for u,v in zip(z,z[1:]))
        change = Counter({-1000:0,1001:0})
        for t in z:
            for v in y[bisect_left(y,t-1005*MS):bisect_right(y,t+1005*MS)]:
                lo = max(-1000,-((t-v+TOL)//MS))
                hi = min(1000,(v-t+TOL)//MS)
                change[lo] += 1
                change[hi+1] -= 1
        active,prior = 0,-1000
        for stop in sorted(change):
            if stop>prior and active>=best:
                if active>best:
                    best,contenders = active,[]
                contenders.extend((s,k) for k in range(prior,stop))
            prior = stop
            active += change[stop]
        assert active==0
    options = []
    for s,k in contenders:
        hits,error = match(project(x,s),y,k)
        assert hits==best
        options.append((error,abs(s),s,abs(k),k))
    return best, min(options,key=lambda o:o[1:]), min(options)


def replay():
    for i in range(24):
        for arm,slope,lag,half,(train,held) in arms(i):
            hits,old,new = search(*train)
            a,b = held
            rotations = [sorted((t+k*(half//20))%half for t in b) for k in range(1,20)]
            for method,(_,_,s,_,k) in (("old",old),("new",new)):
                z = project(a,s)
                h = match(z,b,k)[0]
                control = max(match(z,y,k)[0] for y in rotations)
                flag = 2*hits>=min(map(len,train)) and 2*h>=min(map(len,held)) and h>control
                err = (k-lag)*MS
                correct = flag and arm!="foil" and max(abs(err),abs(err+(s-slope)*(half//1000000)))<=TOL
                yield i,arm,method,hits,s,k,h,control,int(flag),int(correct)


if __name__=="__main__":
    rows = sorted(replay())
    blob = "".join(",".join(map(str,row))+"\n" for row in rows)
    print(len(rows),sha256(blob.encode("ascii")).hexdigest())
    with Path(__file__).with_name("tieind.csv").open("w",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow("slope arm method trials train_hits held_hits flags correct".split())
        for s in ("all",*SLOPES):
            for arm in ("exact","jitter","thin","foil"):
                for method in ("old","new"):
                    panel = [r for r in rows if r[1:3]==(arm,method)
                             and s in ("all",SLOPES[r[0]%4])]
                    writer.writerow([s,arm,method,len(panel),*(sum(r[k] for r in panel) for k in (3,6,8,9))])
