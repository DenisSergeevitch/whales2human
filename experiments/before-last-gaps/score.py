"""Time growth before two final gaps, plus shared onset error budgets."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise, product
from math import exp, fsum, log
from pathlib import Path
from random import Random
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]/"buzz-ends-in-sound"/"second"
HASHES = {
    "last-clicks.csv":"d2b3e8e7aa62f0d73446f4322871b35256d34906901356372bd7ff49413bb8cf",
    "read.csv":"d134d1c4ac7c220dc20fb2308d53b897ae10fa30c90bcac412c6e1c4ef5e8b49",
    "again.csv":"251f8e239af2681c3cedbd11785a9d0920f7a29adec63574fe1786931cefb4e7",
    "series.csv":"4626ea2b807172c7448e1fa94f148b58f2531c85940e8e51f7844e32ce1f1481",
    "../series.csv":"35b6fe5192b18c61ad1dea47d2992fad635d236d6db772c35b4681992169295c",
    "../../whale-minutes/days.csv":"9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
}
LIMITS = (1200,2100,8000,12000)  # microseconds


def read(name):
    f = ROOT/name
    assert sha256(f.read_bytes()).hexdigest() == HASHES[name]
    with f.open(newline="") as src:
        return list(csv.DictReader(src))


def load():
    recorders = {"AMAR384":"BLE2018-384","AMAR705":"BLE2019-705",
                 "AMAR509":"SAV2018-509","AMAR679":"SAV2019-679"}
    series = {r["id"]:r["recording"] for name in ["../series.csv","series.csv"] for r in read(name)}
    kind = {(r["recorder"],r["day"]):r["kind"] for r in read("../../whale-minutes/days.csv")}
    flags, days = {}, {}
    new, old = read("read.csv"), read("again.csv")
    for r in new+old:
        i = r["id"]
        recorder,date = series[i].split(".")
        flags[i] = kind.get((recorders[recorder],date[:8]), "missing") or "unknown"
        days[i] = r["day"]
    events = defaultdict(dict)
    for r in read("last-clicks.csv"):
        label = r["planted"].split()[-1] if r["planted"] else "real"
        key = (r["id"],label,r["whose"])
        j = int(r["click"])
        assert j not in events[key]
        events[key][j] = int(Decimal(r["time_in_piece_s"])*1000000)
    stream = {}
    for key,t in events.items():
        marks = [t[j] for j in range(1-len(t),1)]
        assert len(marks)>=12 and all(x<y for x,y in pairwise(marks))
        stream[key] = marks
    print("Day flags across all candidate scenes", dict(Counter(flags.values())))
    for r in new+old:
        assert steady(stream[r["id"],"real","program"]) == int(r["steady"])
    def panel(rows,finished=True):
        return [r["id"] for r in rows if flags[r["id"]]!="other"
                and (not finished or int(r["finished"]))]
    return days,flags,panel(new),panel(old),panel(new,False),stream


def growth(t,shift=0,earlier=False):
    # A positive shift gives the largest W/V under one-sided latency.
    j = -6 if earlier else -3
    v, w = t[j-3]-t[j-6], t[j]-t[j-3]
    assert min(v,w)>abs(shift)
    return log((w+shift)/(v-shift))


def balanced(days, ids, fn):
    bins = defaultdict(list)
    for i in ids:
        bins[days[i]].append(fn(i))
    return {d:mean(vals) for d,vals in sorted(bins.items())}


def summarize(name, values):
    x = list(values.values())
    n = len(x)
    s = fsum(x)
    flips = sum(fsum(a*b for a,b in zip(x,sgn))>=s-1e-12
                for sgn in product((-1,1),repeat=n))
    lo = [exp((s-v)/(n-1)) for v in x]
    print(f"{name:30s} {n:2d} {sum(v>0 for v in x):2d} {exp(s/n):.4f}",
          f"{min(lo):.4f} {max(lo):.4f} {flips}/{2**n}")
    return exp(s/n),min(lo),flips/(2**n)


def pace(days,flags,ids,all_new,T):
    def marks(i,label):
        return T[i,label.lower(),"planted" if label.isupper() else "program"]
    def contrast(i,x,y,metric="R",d=0):
        def value(t,shift):
            if metric=="P":
                return growth(t,earlier=True)
            if metric=="R-P":
                return growth(t)-growth(t,earlier=True)
            return growth(t,shift)
        return value(marks(i,x),-d)-value(marks(i,y),d)
    def sample(x,y,panel=ids,metric="R",d=0):
        return balanced(days,panel,lambda i:contrast(i,x,y,metric,d))
    main = sample("calls","real")
    print("Panel | days positive ratio omit-low omit-high signs")
    r,lo,p = summarize("call vs real",main)
    tr = summarize("true call vs real",sample("CALLS","real"))[0]
    bz = summarize("planted buzz vs real",sample("buzzes","real"))[0]
    summarize("true buzz vs real",sample("BUZZES","real"))
    summarize("call vs planted buzz",sample("calls","buzzes"))
    summarize("true call vs true buzz",sample("CALLS","BUZZES"))
    for metric in ("P","R-P"):
        summarize(metric+" call vs real",sample("calls","real",metric=metric))
    for name,panel in [
        ("all incl C048",all_new),
        ("sperm only",[i for i in ids if flags[i]=="sperm"]),
        ("omit disagreements",[i for i in ids if i not in ("A099","B002")]),
        ("away from earlier scenes",[i for i in ids if i not in ("A050","A099","N033")])]:
        summarize(name,sample("calls","real",panel))
    added = marks("A099","real")
    added.append(added[-1]+267000)
    summarize("add later A099",sample("calls","real"))
    added.pop()
    print("Joint rule",len(main)>=8 and r>=1.20 and lo>1 and p<=.05 and tr>1 and abs(log(bz))<abs(log(r)))
    print("Station-day | paired IDs | mean log contrast | ratio omitting day")
    for k,v in main.items():
        others=[z for h,z in main.items() if h!=k]
        print(k, ",".join(i for i in ids if days[i]==k), f"{v:.5f} {exp(mean(others)):.5f}")
    print("Time bounds on ratio, adverse shifts on both sides")
    score = lambda d:mean(sample("calls","real",d=d).values())
    for d in LIMITS:
        print(d,f"{exp(score(d)):.5f} {exp(score(-d)):.5f}")
    cap=min(t[j]-t[j-3] for i in ids for lab in ("calls","real")
            for t in [marks(i,lab)] for j in (-6,-3))
    low,high=0.,cap-1e-6
    assert score(high)<0
    if score(0)>0:
        for _ in range(50):
            m=(low+high)/2
            if score(m)>0:
                low=m
            else:
                high=m
    print("Zero adverse mean within ms",f"{low/1000:.6f}")


def calibration(all_new,T):
    for kind in ("calls","buzzes"):
        pairs=[(T[i,kind,"planted"],T[i,kind,"program"]) for i in all_new]
        delta=[[abs(x-y) for x,y in zip(a[-12:],b[-12:])] for a,b in pairs]
        for d in LIMITS[:2]:
            good=sum(k<=d for v in delta for k in v)
            triples=sum(max(v[j] for j in (-9,-6,-3))<=d for v in delta)
            print(kind,d,"ordinal within",good,"of",12*len(pairs),"anchors",triples,"of",len(pairs))
        hit=0
        for a,b in pairs:
            j=0
            for t in a:
                while j<len(b) and b[j]<t-2100:
                    j+=1
                if j<len(b) and b[j]<=t+2100:
                    hit+=1
                    j+=1
        errors=[growth(b)-growth(a) for a,b in pairs]
        print(kind,"ordered hits",hit,"of",12*len(pairs),
              "mean R error, median absolute, max absolute",*(f"{e:.5f}" for e in
              (mean(errors),median(map(abs,errors)),max(map(abs,errors)))))


def steady(t):
    d=[b-a for a,b in pairwise(t[-6:])]
    return int(all(x<y for x,y in pairwise(d)))


def envelope(vals):
    # Maximum observed distance above the lower hull at known indices.
    points = [(i,y) for i,y in enumerate(vals) if y is not None]
    hull=[]
    for k,z in points:
        while len(hull)>1:
            (i,x),(j,y)=hull[-2:]
            if (y-x)*(k-j)<=(z-y)*(j-i):
                break
            hull.pop()
        hull.append((k,z))
    return max(F((y-x)*(k-i)-(z-x)*(j-i), k-i)
               for (i,x),(k,z) in pairwise(hull) for j,y in points if i<=j<=k)


def measures(t):
    z=t[-6:]
    d=[b-a for a,b in pairwise(z)]
    one=F(max(0,max(x-y for x,y in pairwise(d))),2)
    strict=steady(t)
    full=envelope(z)
    assert full>=one
    v=t[-7:]
    extra=min(envelope(v[:k]+v[k+1:]) for k in range(6))
    u=t[-5:]
    lost=min([full]+[envelope(u[:k]+[None]+u[k:]) for k in range(1,5)])
    return strict,one,full,lost,extra,min(lost,extra)


def smooth(name,seq):
    rows=list(map(measures,seq))
    print(name,"n",len(rows),"strict",sum(r[0] for r in rows),"global>local",
          sum(r[2]>r[1] for r in rows),"median full ms",f"{float(median(r[2] for r in rows))/1000:.4f}")
    for d in [0,*LIMITS]:
        print(d,*(sum(r[k]<=d for r in rows) for k in range(1,6)))


def planted():
    rng=Random(3287)
    flat=0
    for _ in range(200):
        t=[0,rng.randint(20,45)*1000]
        for _ in range(11):
            t.append(2*t[-1]-t[-2]+rng.randint(1,8)*1000)
        d=[1000*rng.randint(8,12) if rng.random()<.4 else 0 for _ in t]
        o=[u+v for u,v in zip(t,d)]
        flat+=steady(o)
        assert all(x<y for x,y in pairwise(o))
        assert growth(o,-12000)<=growth(t)<=growth(o,12000)
        assert envelope(o[-6:])<=max(d[-6:])
    print("Synthetic bounded",200,"steady after delays",flat)


if __name__=="__main__":
    planted()
    days,flags,new,old,all_new,T=load()
    pace(days,flags,new,all_new,T)
    calibration(all_new,T)
    print("Ordered or repairable | us single full missing extra either")
    for name,ids in [("old",old),("new",new),("pooled",old+new)]:
        smooth(name,[T[i,"real","program"] for i in ids])
    for k,w in product(("calls","buzzes"),("planted","program")):
        smooth(k+" "+w,[T[i,k,w] for i in all_new])
