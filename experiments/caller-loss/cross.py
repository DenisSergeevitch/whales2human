"""XOR certificates for coda and edge loss, checked against joint block masks."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from runpy import run_path
import csv
import sys

HERE = Path(__file__).resolve().parent
M = run_path(str(HERE.parent/"caller-checks/families.py"))


def verify(ends,options,e):
    panels = list(M["panels"](ends,options,e))
    assert len(panels)==1 or len(options)==1 and options[0][0]==0
    joint = M["assemble"](ends,options,e)
    ordered,seen = [],set()
    for group,states in panels:
        edges = M["edges"](group)[2]
        vertices = {v for edge in edges for v in edge}
        assert seen.isdisjoint(vertices)
        seen.update(vertices)
        offset = len(ordered)
        ordered.extend(edges)
        mask = (1<<len(edges))-1
        projection = {}
        for bits,cost in joint.items():
            local = (bits>>offset)&mask
            projection[local] = min(projection.get(local,e+1),cost)
        assert projection==states
    assert ordered==M["edges"](ends)[2]
    # Every state extends with a fixed, zero-cost choice in every other panel.
    cheapest = next(bits for bits,price in joint.items() if price==0)
    offset = 0
    for group,states in panels:
        size = len(M["edges"](group)[2])
        base = cheapest & ~(((1<<size)-1)<<offset)
        assert all(joint[base | (bits<<offset)]==cost for bits,cost in states.items())
        offset += size
    return panels,len(joint)


def certificates(group,states,direct):
    required,_,edges = M["edges"](group)
    bit = {edge:1<<i for i,edge in enumerate(edges)}
    visible = required if direct else edges
    keep = sum(bit[p] for p in visible)
    values = {}
    for bits in states:
        d = tuple(int(bool(bits&bit[j-2,j]))-int(bool(bits&bit[j-1,j])) for j in group)
        assert values.setdefault(bits&keep,d)==d
    hits = [defaultdict(set),defaultdict(set)]
    largest = [0,0]
    for (x,a),(y,b) in combinations(values.items(),2):
        if a==b:
            continue
        diff = x^y
        first = edges[(diff&-diff).bit_length()-1]
        common = set(first)
        while common and diff:
            common.intersection_update(edges[(diff&-diff).bit_length()-1])
            diff &= diff-1
        changed = {i for i,(u,v) in enumerate(zip(a,b)) if u!=v}
        for k,units in enumerate((common,[first] if (x^y).bit_count()==1 else [])):
            for unit in units:
                hits[k][unit].update(changed)
                largest[k] = max(largest[k],len(changed))
    for k,n in enumerate((len({i for edge in visible for i in edge}),len(visible))):
        yield ("edge" if k else "coda",n,len(hits[k]),len(set().union(*hits[k].values())),largest[k])


def replay(folder):
    blocks = M["blocks"](folder,HERE.parent/"turn-consensus/windows.py")
    dates = sorted({d for d,*_ in blocks})
    for e in range(3):
        data = defaultdict(list)
        floor = joint = count = split = 0
        for day,_,a,b,ends in blocks:
            minimum,options = M["costs"](a,b,ends,e)
            floor += minimum
            if not ends:
                continue
            panels,n = verify(ends,options,e)
            split += len(panels)>1
            joint += n
            count += len(panels)
            for group,states in panels:
                for direct in (False,True):
                    for unit,*result in certificates(group,states,direct):
                        data["direct" if direct else "full",unit].append((day,len(group),*result))
        assert floor==63
        print("E, joint masks, split blocks, panels",e,joint,split,count)
        for (questions,unit),rows in data.items():
            assert sum(r[1] for r in rows)==116
            for scope,date in [("all","")]+[(s,d) for s in ("only","omit") for d in dates]:
                part = [r for r in rows if scope=="all" or (scope=="only")== (r[0]==date)]
                yield [e,questions,unit,scope,date,*[sum(r[i] for r in part) for i in range(1,5)],
                       max(r[5] for r in part)]


if __name__=="__main__":
    rows = list(replay(Path(sys.argv[1])))
    with (HERE/"cross.csv").open("w",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow("excess questions loss scope date triples units vulnerable coordinates max_change".split())
        writer.writerows(rows)
