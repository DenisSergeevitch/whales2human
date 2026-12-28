"""Independent finite-panel check. Python 3.10+, standard library.

Each block has a Pareto frontier of (edits, 3M+D, D). A frontier
is sorted by edits and strictly improves in (3M+D,D). An omitted
point could not win after appending any common continuation.
Pool blocks by min-plus convolution of these frontiers.
"""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import re
import sys

# Lexicographic cost without tuple allocation in the convolution.
# Larger than the total number of rows in every panel.
BASE = 10000
ORIGIN = ((0, 0),)


def trim(points):
    best = {}
    for edits, value in points:
        if edits not in best or best[edits] > value:
            best[edits] = value
    cost = float("inf")
    out = []
    for edits, value in sorted(best.items()):
        if value < cost:
            out.append((edits, value))
            cost = value
    return tuple(out)


def step(states, bit, delete):
    choices = defaultdict(list)
    for last, points in states.items():
        for e, value in points:
            if delete:
                choices[last].append((e+1, value+BASE+1))
            for y in (0, 1):
                choices[y].append((e+(bit!=y), value+3*BASE*(last==y)))
    return {y:trim(q) for y,q in choices.items()}


@lru_cache(None)
def local(bits, swaps, delete):
    previous, current = None, {-1: ORIGIN}
    for i, bit in enumerate(bits):
        straight = step(current, bit, delete)
        if i and swaps[i-1]:
            reverse = step(step(previous, bit, delete), bits[i-1], delete)
            for key, values in reverse.items():
                straight[key] = trim(straight.get(key, ()) + values)
        previous, current = current, straight
    return trim(pair for seq in current.values() for pair in seq)


@lru_cache(2048)
def pool(a, b):
    if a == ORIGIN:
        return b
    if b == ORIGIN:
        return a
    return trim((e+f,u+v) for e,u in a for f,v in b)


def combine(curves):
    total = ORIGIN
    for f in curves:
        total = pool(total, f)
    return total


def brute(bits, swaps, delete):
    # Try all masks and all corrected strings, explicitly counting
    # equal neighbors in the retained sequence.
    orders = set()
    for mask in product(*[(0,1) if s else (0,) for s in swaps]):
        if any(x*y for x,y in zip(mask,mask[1:])):
            continue
        seq = list(bits)
        for i,v in enumerate(mask):
            if v:
                seq[i],seq[i+1] = seq[i+1],seq[i]
        orders.add(tuple(seq))
    allcosts = []
    for y in product((-1,0,1) if delete else (0,1), repeat=len(bits)):
        out = tuple(x for x in y if x>=0)
        d = len(bits)-len(out)
        m = sum(x==z for x,z in zip(out,out[1:]))
        edits = min(sum(a!=b for a,b in zip(t,y)) for t in orders)
        allcosts.append((edits, BASE*(3*m+d)+d))
    return trim(allcosts)


def small():
    checked = 0
    for n in range(1,6):
        for x in product((0,1),repeat=n):
            for s in product((0,1),repeat=n-1):
                for d in [False,True]:
                    assert local(x,s,d) == brute(x,s,d)
                    checked += 1
    print("Exhaustive local frontiers",checked)


def read(file, manifest):
    assert sha256(file.read_bytes()).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    tags = sorted(re.findall(r"S06/(sw\d\d_\d{3}[a-z])prh",manifest.read_text()))
    assert len(tags)==22
    by_day = defaultdict(list)
    short = {}
    for t in tags:
        by_day[t[:-1]].append(t)
        short["sw"+t[5:]] = t
    rows,names = defaultdict(list),defaultdict(Counter)
    with file.open(newline="") as src:
        for r in csv.DictReader(src):
            if r["Tag"] not in short:
                continue
            tag=short[r["Tag"]]
            bit={"0.0":0,"1.0":1}.get(r["Focal"])
            rows[tag].append((Decimal(r["TsTo"]),r["REC"],bit))
            if bit==1 and r["Name"]:
                names[tag][r["Name"]]+=1
    groups=[]
    for day in by_day:
        labels={names[tag].most_common(1)[0][0] for tag in by_day[day] if names[tag]}
        joined={day}
        for old,vals in list(groups):
            if labels & vals:
                joined |= old
                labels |= vals
                groups.remove((old,vals))
        groups.append((joined,labels))
    return by_day,rows,[g for g,_ in groups]


def segments(rows,gap):
    block=[]
    prev=None
    for t, part in groupby(sorted(rows,key=lambda r:r[0]),key=lambda r:r[0]):
        same=list(part)
        _, rec, bit=same[0]
        discard=len(same)>1 or bit is None
        if block and (discard or prev!=rec or t-block[-1][0]>gap):
            yield block
            block=[]
        if not discard:
            block.append((t,bit))
            prev=rec
    if block:
        yield block


def one(rows,gap,delete,swap):
    curves=[]
    n=0
    for group in segments(rows,gap):
        ts,bits=zip(*group)
        can=tuple(swap and b-a<=Decimal(".020") for a,b in zip(ts,ts[1:]))
        curves.append(local(bits,can,delete))
        n+=len(group)
    return n,len(curves),combine(curves)


def report(name,data):
    n=sum(v[0] for v in data)
    assert n<BASE
    blocks=sum(v[1] for v in data)
    if not n:
        print(name,"empty")
        return
    frontier=combine(v[2] for v in data)
    def describe(pair):
        e,x=pair
        score,d=divmod(x,BASE)
        assert (score-d)%3==0 and d<n
        return e,(score-d)//3,d,score
    zero=describe(frontier[0])
    fixed=describe(max(p for p in frontier if p[0]<=n//20))
    need=describe(next(p for p in frontier if p[1]//BASE<=n))
    print(name,n,blocks,zero[1],"|",*fixed,"|",*need)


def main():
    small()
    f=Path(sys.argv[1])
    path=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parents[1]/"heard-call.sha256"
    tags,rows,groups=read(f,path)
    print("panel N blocks M0 | five-percent E M D 3M+D | minimum E M D 3M+D")
    for name,gap,view,delete,swap in [
            ("main",10,0,True,False),("short",2,0,True,False),
            ("long",30,0,True,False),("relabels",10,0,False,False),
            ("last",10,-1,True,False),("swaps",10,0,True,True)]:
        panels={k:one(rows[v[view]],gap,delete,swap) for k,v in tags.items()}
        report(name,list(panels.values()))
        if name=="main":
            for day,p in panels.items():
                report(tags[day][0],[p])
                report("omit-"+day,[v for d,v in panels.items() if d!=day])
            for g in groups:
                report("group-out-"+",".join(sorted(g)),[v for d,v in panels.items() if d not in g])


if __name__=="__main__":
    main()
