"""Test whether registration and terminal rank are interchangeable on plants."""
from collections import Counter
from math import exp
from pathlib import Path
from runpy import run_path
from statistics import mean

api = run_path(str(Path(__file__).with_name("score.py")))
growth, steady = api["growth"], api["steady"]
BANDS = [(2100,2100),(2100,12000),(12000,12000)]


def minimum(a,b,early,late):
    # Consume all planted marks and a suffix of the reported marks.
    # Zero cost for unassigned initial reported marks only.
    prev = [0]*(len(b)+1)
    for x in a:
        curr = [prev[0]+1]
        for j,y in enumerate(b):
            n = min(prev[j+1],curr[j])+1
            if -early<=y-x<=late:
                n = min(n,prev[j])
            curr.append(n)
        prev=curr
    return prev[-1]


def evaluate(i,label,T):
    a,b = T[i,label,"planted"], T[i,label,"program"]
    assert (len(a),len(b)) == (12,13)
    assert all(y-x>4200 for t in (a,b) for x,y in zip(t,t[1:]))
    match = {j:k for j in range(-12,0) for k in range(-13,0)
             if abs(a[j]-b[k])<=2100}
    snap = b.copy()
    for j,k in match.items():
        snap[k]=a[j]
    assert all(x<y for x,y in zip(snap,snap[1:]))
    anchors = tuple(0 if j not in match else (2 if j==match[j] else 1)
                    for j in [-9,-6,-3])
    return dict(id=i,kind=label,snap=snap,original=b,truth=a,anchors=anchors,
                last=match.get(-1)==-1,before=abs(growth(b)-growth(a)),
                after=abs(growth(snap)-growth(a)),
                edits=[minimum(a,b,*band) for band in BANDS])


def diagnostics(data):
    error = sum(r["after"] for r in data)/sum(r["before"] for r in data)
    zeros = mean(r["edits"][1]==0 for r in data)
    return error,zeros


def main():
    days,_,ids,_,all_ids,T = api["load"]()
    rows = [evaluate(i,label,T) for i in all_ids for label in ["calls","buzzes"]]
    for name in ("calls","buzzes","all"):
        seq=[s for s in rows if name=="all" or s["kind"]==name]
        print(name,len(seq),"last matches",sum(s["last"] for s in seq))
        vec = [v for s in seq for v in s["anchors"]]
        print("  same, shifted, absent",vec.count(2),vec.count(1),vec.count(0))
        print("  endings all anchor times, also all ranks",
              sum(min(s["anchors"])>=1 for s in seq),sum(min(s["anchors"])==2 for s in seq))
        print("  strict steady original snapped true",*(sum(steady(s[f]) for s in seq)
                                                        for f in ["original","snap","truth"]))
        print("  total absolute error original snapped",
              *(f"{sum(r[f] for r in seq):.6f}" for f in ["before","after"]))
        for j,band in enumerate(BANDS):
            print("  early late us",*band,"edits: frequency",
                  sorted(Counter(s["edits"][j] for s in seq).items()))
    a,b = diagnostics(rows)
    print("Error ratio, no-edit share, joint criterion",f"{a:.6f}",f"{b:.6f}",a>=.75 and b<.50)
    omit = [diagnostics([r for r in rows if days[r["id"]]!=day]) for day in sorted({days[i] for i in all_ids})]
    print("Delete one day, error low high, no-edit low high",*(f"{v:.6f}" for vals in zip(*omit)
                                                            for v in (min(vals),max(vals))))
    snapped = {s["id"]:s["snap"] for s in rows if s["kind"]=="calls"}
    def change(i):
        return growth(snapped[i])-growth(T[i,"real","program"])
    print("Snapped call / real, same panel",f"{exp(mean(api['balanced'](days,ids,change).values())):.6f}")


if __name__=="__main__":
    main()
