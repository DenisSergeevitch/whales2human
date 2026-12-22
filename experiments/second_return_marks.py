"""Post hoc alignment of all paired returns in the second-recorder audit."""
from collections import Counter
from itertools import combinations
from math import log
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import second_return as sr


def positions(events, base):
    return [t-base for t in events["marks"]]


def align(short,long):
    """All endpoint-preserving alignments. Also check by deleting internal positions."""
    n,m = len(short),len(long)
    assert n<=m<=n+2
    matches = {}
    for inside in combinations(range(1,m-1),n-2):
        kept = (0,*inside,m-1)
        matches[kept] = max(abs(x-long[j]) for x,j in zip(short,kept))
    check = {}
    for omit in combinations(range(1,m-1),m-n):
        retained = tuple(j for j in range(m) if j not in omit)
        delta = [long[j]-x for j,x in zip(retained,short,strict=True)]
        check[retained] = max(max(delta),-min(delta))
    assert matches==check
    best = min(matches.values())
    return best,[k for k,v in matches.items() if v==best],[k for k,v in matches.items() if v<=2*sr.MS]



def precision(short,long,b_choices):
    """Allow one common correction to longer minus shorter A-relative times."""
    bound = sr.MS//5
    tol = 2*sr.MS
    intervals = {}
    cuts = {-bound,bound}
    for omit in combinations(range(1,len(long)-1),len(long)-len(short)):
        k = tuple(i for i in range(len(long)) if i not in omit)
        diffs = [long[j]-t for j,t in zip(k,short,strict=True)]
        lo = max(-bound,-tol-min(diffs))
        hi = min(bound,tol-max(diffs))
        if lo<=hi:
            intervals[k] = lo,hi
        for d in diffs:
            cuts.update(t for t in (-tol-d,tol-d) if abs(t)<=bound)
    union = []
    for lo,hi in sorted(intervals.values()):
        if union and lo<=union[-1][1]:
            union[-1][1] = max(hi,union[-1][1])
        else:
            union.append([lo,hi])
    status = "all" if union==[[-bound,bound]] else "some" if union else "none"
    # Independent check, including single-point solutions at boundaries.
    cuts = sorted(cuts)
    mids = [(a+b)/2 for a,b in zip(cuts,cuts[1:])]
    hits = []
    for d in cuts+mids:
        got = align(short,[v+d for v in long])[2]
        assert set(got)=={k for k,(a,b) in intervals.items() if a<=d<=b}
        hits.append(bool(got))
    assert status==("all" if all(hits) else "some" if any(hits) else "none")
    # In these count disagreements either B has multiple solutions,
    # or A has one possible solution even allowing all corrections.
    unique = []
    if len(b_choices)==1:
        assert len(intervals)<=1
        unique = union if b_choices[0] in intervals else []
    def to_ms(bounds):
        return [(a/sr.MS,b/sr.MS) for a,b in bounds]
    return status,to_ms(union),to_ms(unique)


def run(root):
    data,src,mates,recs = sr.setup(root)
    print("grid",sum(r["start"]%(sr.MS//10)==0 for r in src.values()),len(src))
    print("input",sum(len(r["marks"]) for r in src.values()),len({r["Tag"] for r in src.values()}),
          len({r["REC"] for r in src.values()}),len({r["Date"][-4:]+r["Tag"][2:5] for r in src.values()}))
    events = set()
    for key,panel in data.items():
        for d,seq in panel.items():
            if len(seq)<2:
                continue
            for c in seq:
                status,other = sr.alternate(c,key,src,mates,recs)
                if other:
                    events.add((*c.lines,*other[:2]))
    assert len({(b,y) for p,a,b,x,y in events})==len(events)
    unordered = {tuple(sorted((b,y))) for p,a,b,x,y in events}
    lines = {i for v in events for i in v}
    print("events",len(events),len(unordered),len(lines),len({src[i]["REC"] for i in lines}))
    counts,clock = Counter(),dict()
    for p,a,b,x,y in sorted(events):
        if len(src[b]["g"])>len(src[y]["g"]):
            a,b,x,y = x,y,a,b
        s,t = src[b],src[y]
        diff = len(t["g"])-len(s["g"])
        if diff>2:
            print("abstain",b,y)
            continue
        first = align(positions(s,src[a]["start"]),positions(t,src[x]["start"]))
        second = align(positions(s,s["start"]),positions(t,t["start"]))
        counts[diff,bool(first[2]),bool(second[2])] += 1
        print("distance",b,y,diff,first[0]/sr.MS,second[0]/sr.MS,len(first[2]),len(second[2]))
        status,bounds,good = precision(positions(s,src[a]["start"]),positions(t,src[x]["start"]),second[2])
        clock[b,y] = status
        print("precision",b,y,status,bounds,"both unique",good if diff else "-")
        if diff:
            short = positions(s,s["start"])
            alternatives = {}
            for i,q in src.items():
                if i!=y and q["Tag"]==t["Tag"] and q["Date"][-4:]==t["Date"][-4:] and len(q["g"])==len(t["g"]):
                    alternatives[i] = align(short,positions(q,q["start"]))[0]
            print("decoys",b,y,len(alternatives),sum(v<=2*sr.MS for v in alternatives.values()),
                  min((v/sr.MS,i) for i,v in alternatives.items()) if alternatives else None)
            for label,res in (("A",first),("B",second)):
                for kept in res[1]:
                    omitted = [k+1 for k in range(len(t["marks"])) if k not in kept]
                    z = [t["marks"][k] for k in kept[:3]]
                    shift = log((z[2]-z[1])/(z[1]-z[0]))-log(src[p]["g"][1]/src[p]["g"][0])
                    print("best",b,y,label,"omit",omitted,"log change",shift)
            passes = (len(first[2])==1 and first[2]==second[2]
                      and all(v>2*sr.MS for v in alternatives.values()))
            print("audio candidate",b,y,passes)
    print("pattern",dict(counts))
    once = {tuple(sorted(k)):v for k,v in clock.items()}
    assert all(once[tuple(sorted(k))]==v for k,v in clock.items())
    print("robust ordered",Counter(clock.values()),"unordered",Counter(once.values()))


if __name__=="__main__":
    run(Path(sys.argv[1]))
