"""Exact error ranges on maximum disjoint endpoint sets. Standard library."""
import csv
from bisect import bisect_right
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SCALE = 10**10
PINS = {s.split()[1]:s.split()[0] for s in (HERE/"inputs.sha256").read_text().splitlines()}


def read(name):
    key = "experiments/six-in-mixtures/"+name+".csv"
    raw = (HERE.parents[1]/key).read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!=PINS[key]:
        raise ValueError(key)
    return list(csv.DictReader(raw.decode().splitlines()))


def inputs():
    train = [r for r in read("counts") if r["mode"]=="main"]
    c = mean(F(int(r["intact"]),int(r["histories"])) for r in train)
    flat = (sum(int(r["kept"]) for r in train)/sum(int(r["used"]) for r in train))**6
    held,forecasts,rows = read("held"),read("forecasts"),read("outcomes")
    assert len(train)==36 and len(rows)==1073 and len(held)==len(forecasts)==18
    assert len({r["week"] for r in held})==18
    clips = []
    for i,(h,f) in enumerate(zip(held,forecasts)):
        assert h["recording"]==f["recording"] and int(h["pair"])==i//2+1
        clip = []
        lines = []
        for r in rows:
            if int(r["clip"])!=i+1:
                continue
            j,p,d,y = int(r["j"]),F(r["P"]),int(r["D"]),int(r["intact"])
            assert 5<=j<int(h["marks"]) and (not clip or j>clip[-1][0])
            assert 0<=p<=1 and (p*SCALE).denominator==1 and d in (0,1) and y in (0,1)
            clip.append((j,int(p*SCALE),d,y))
            lines.append(f"{j},{float(c):.10f},{float(p):.10f},{d:.10f},{flat:.10f}\n")
        assert sha256("".join(lines).encode()).hexdigest()==f["predictions_sha256"]
        assert len(clip)==int(h["histories"])==int(f["histories"])
        clips.append(clip)
    assert sum(map(len,clips))==len(rows)
    return c,clips


def bounds(rows,c):
    # For each prefix store size, multiplicity and extremes at each intact count.
    ends = [r[0] for r in rows]
    dp = [(0,1,{0:(0,0,0,0)})]
    for i,(j,p,d,y) in enumerate(rows):
        size,count,old = dp[bisect_right(ends,j-6,0,i)]
        skip,n,other = dp[-1]
        new = {}
        if size+1>=skip:
            err = (p-y*SCALE)**2
            diff = (d-y)**2*SCALE**2-err
            for k,(lo,hi,a,b) in old.items():
                new[k+y] = (lo+err,hi+err,a+diff,b+diff)
        else:
            count = 0
        if skip>=size+1:
            count += n
            for k,t in other.items():
                u = new.get(k,t)
                new[k] = tuple(op(x,z) for op,x,z in zip((min,max,min,max),u,t))
        dp.append((max(skip,size+1),count,new))
    m,ways,states = dp[-1]
    result = []
    for k,(lo,hi,a,b) in states.items():
        rate = F(k,m)
        constant = c*c+rate*(1-2*c)
        oracle = rate*(1-rate)
        low,high = F(lo,m*SCALE**2),F(hi,m*SCALE**2)
        result.append((constant-high,constant-low,F(a,m*SCALE**2),
                       F(b,m*SCALE**2),oracle-high,oracle-low))
    return m,ways,tuple(op(col) for op,col in zip((min,max)*3,zip(*result)))


def average(rows):
    return tuple(map(mean,zip(*rows)))


def show(label,row):
    print(label,*(f"{float(x):.7f}" for x in row))


if __name__=="__main__":
    c,clips = inputs()
    answers = [bounds(r,c) for r in clips]
    print("disjoint histories",sum(a[0] for a in answers))
    full = []
    for i,(m,ways,limits) in enumerate(answers):
        r = clips[i]
        q = mean(F(y) for j,p,d,y in r)
        loss = mean((F(p,SCALE)-y)**2 for j,p,d,y in r)
        full.append((loss,c*c+q*(1-2*c)-loss,
                     mean(F((d-y)**2) for j,p,d,y in r)-loss,q*(1-q)-loss))
        show(f"clip {i+1} size {m} choices {ways}",limits)
    show("all rows P error then C,D,oracle savings",average(full))
    pairs = [average([a[2] for a in answers[i:i+2]]) for i in range(0,18,2)]
    for i,row in enumerate(pairs):
        show(f"pair {i+1}",row)
    show("mean",average(pairs))
    for i in range(9):
        show(f"omit {i+1}",average(pairs[:i]+pairs[i+1:]))
