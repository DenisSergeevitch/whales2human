"""Separate a budget for bridges on the largest date from total insertions."""
from fractions import Fraction as F
from itertools import chain, product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import load, episodes
from solve import Panel, Chain, cross, fmt, segment, tally


def lower(rows):
    """Pointwise minimum of exact-budget rows with potentially different lengths."""
    best = []
    for row in rows:
        best.extend([None]*(len(row)-len(best)))
        for i,v in enumerate(row):
            if v is not None and (best[i] is None or v < best[i]):
                best[i] = v
    return best


def partitions(pieces, cap, unit):
    """Enumerate the locations of joins explicitly. At most six per chain here."""
    out = {}
    for mask in range(1 << (len(pieces)-1)):
        start, row = 0, [0]
        for j in range(1, len(pieces)+1):
            if j < len(pieces) and (mask >> (j-1)) & 1:
                continue
            points = list(chain.from_iterable(pieces[start:j]))
            k, v = segment(points, "rejoin", 0, cap, unit)
            row = cross(row, [None]*k+v, cap)
            start = j
        out[mask] = row
    return out


def combine(curves, parts, cap):
    """Charge each join against both the special-date and the overall budget."""
    by_count = {}
    for mask,row in parts.items():
        by_count.setdefault(mask.bit_count(), []).append(row)
    out = {}
    for k,rows in by_count.items():
        local = lower(rows)
        for j,global_row in curves.items():
            out.setdefault(j+k, []).append(cross(local, global_row, cap))
    return {k: lower(rows) for k,rows in out.items()}


def check():
    n = 0
    unit = lcm(*range(1,10))
    for gaps in ((10,20,10,20), (1,11,11,1), (11,20,12,20)):
        for bits in product((0,1), repeat=5):
            points = [(F(sum(gaps[:j])),y) for j,y in enumerate(bits)]
            parts = partitions(episodes(points),4,unit)
            got = combine({0:[0]},parts,4)
            brute = {}
            for choices in product((-1,0,1),repeat=4):
                x = [points[0]]
                joins = 0
                for y,p,gap in zip(choices,points[1:],gaps):
                    if y != -1:
                        x.append(((x[-1][0]+p[0])/2,y))
                        joins += gap > 10
                    x.append(p)
                loc = joins,len(x)-5
                score = sum(s-u for s,u in map(tally,episodes(x)))
                brute[loc] = min(brute.get(loc,score),score)
            assert {(i,k):F(v,unit) for i,row in got.items()
                    for k,v in enumerate(row) if v is not None} == brute
            n += 1
    print("all two-budget costs on short chains",n)


def main(raw,register):
    check()
    data, _, _ = load(raw,register)
    whole, fixed = Panel(data,"rejoin"), Panel(data,"fixed")
    unit = whole.unit
    d = max(whole.N,key=whole.N.get)
    cap, _, _ = fixed.run()
    best, _, unrestricted = whole.run()
    limits = (best,9*cap//10)
    assert cap == 340 and limits == (239,306) and d == 4
    print("date rank",d,"limits",*limits)
    rest = [0]
    for j,row in whole.rows.items():
        if j != d:
            rest = cross(rest,row,cap)
    parts = [partitions(c.pieces,cap,unit) for c in whole.C[d]]
    curves = {0:[0]}
    for part in parts:
        curves = combine(curves,part,cap)
    front = {j:cross(v,rest,cap) for j,v in curves.items()}
    assert lower(front.values()) == unrestricted[:cap+1]
    assert front[0] == cross(fixed.rows[d],rest,cap)
    assert sorted(front) == list(range(33))
    print("no bridges on this date: first failure",
          next(k for k,x in enumerate(front[0]) if x is not None and x <= 0))

    def at_most(row,k):
        return min(x for x in row[:k+1] if x is not None)

    for limit in limits:
        previous = None
        for j in sorted(front):
            val = at_most(front[j],limit)
            if val <= 0:
                print("cost <=",limit,"minimum required here",j,"H with zero, one fewer, here",
                      fmt(F(at_most(front[0],limit),unit)),
                      "na" if previous is None else fmt(F(previous,unit)),fmt(F(val,unit)))
                break
            previous = val if previous is None else min(previous,val)

    # Each unselected chain has its original unrestricted table.
    prefix = [rest]
    suffix = [[0]]
    for c in whole.C[d]:
        prefix.append(cross(prefix[-1],c.row,cap))
    for c in reversed(whole.C[d]):
        suffix.append(cross(suffix[-1],c.row,cap))
    gaps = []
    for i,part in enumerate(parts):
        c = whole.C[d][i]
        assert lower(part.values()) == c.row[:cap+1]
        if len(part) == 1:
            continue
        others = cross(prefix[i],suffix[-i-2],cap)
        for z in range(len(c.pieces)-1):
            without = lower(row for mask,row in part.items() if not (mask >> z) & 1)
            # A prohibited join is also a hard boundary in the first program.
            left = Chain(c.pieces[:z+1],"rejoin",0,cap,unit)
            right = Chain(c.pieces[z+1:],"rejoin",0,cap,unit)
            assert without == cross(left.row,right.row,cap)
            v = cross(others,without,cap)
            gaps.append([F(at_most(v,k),unit) for k in limits])
    assert len(gaps) == 32
    for limit,vals in zip(limits,zip(*gaps)):
        needed = [j for j,x in enumerate(vals,1) if x>0]
        print("cost <=",limit,"essential",len(needed),"ordinal(s)",*needed)
        print("H when each is excluded",*(fmt(x) for x in vals))


if __name__ == "__main__":
    main(*sys.argv[1:])
