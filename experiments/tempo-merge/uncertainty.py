"""Post hoc. Order uncertainty with independent +/- 5 s perturbations."""
import argparse
import csv
import sys
from bisect import bisect_right
from collections import defaultdict
from itertools import permutations
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coarse
import run


def feasible(times, order):
    clock = min(times)-5
    for k in order:
        clock = max(clock,times[k]-5)
        if clock>times[k]+5:
            return False
    return True


def bounds(times,z):
    assert list(times)==sorted(times)
    n = len(z)
    windows = [(1 << bisect_right(times,t+10))-1 for t in times]
    state = {((1<<n)-1,None):(0.,(),0.,())}
    for _ in range(n):
        new = {}
        for (left,last),pair in state.items():
            first = (left & -left).bit_length()-1
            avail = left & windows[first]
            while avail:
                bit = avail & -avail
                avail -= bit
                k = bit.bit_length()-1
                value = 0 if last is None else z[last]*z[k]
                coarse.relax(new,(left-bit,k),pair,k,value)
        state = new
    lo,a = min((v[0],v[1]) for v in state.values())
    hi,b = max((v[2],v[3]) for v in state.values())
    for order,val in ((a,lo),(b,hi)):
        assert sorted(order)==list(range(n)) and feasible(times,order)
        assert abs(val-run.edge_sum(order,z))<=1e-10
    return (a,b)


def check():
    for times in ([0,10],[0,11],[0,0,4,10,11],[0,3,4,5,10,13,15,21]):
        z = [(i*i+7*i+3)%17-7 for i in range(len(times))]
        valid = [run.edge_sum(x,z) for x in permutations(range(len(z))) if feasible(times,x)]
        a,b = bounds(times,z)
        assert (run.edge_sum(a,z),run.edge_sum(b,z))==(min(valid),max(valid))
    assert feasible([0,10],[1,0]) and not feasible([0,11],[1,0])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("roles", type=Path)
    p.add_argument("calls", type=Path)
    p.add_argument("directory", type=Path, nargs="?")
    args = p.parse_args()
    if not __debug__:
        raise SystemExit("Please enable assertions")
    check()
    cells = run.roster(run.read(args.roles,run.R),run.read(args.calls,run.C),
                       run.read(Path("tools/coda-pairs.csv"),run.PAIRS))
    def largest(events):
        times = [e.time for e in events]
        return max(bisect_right(times,t+10)-i for i,t in enumerate(times))
    width = max(largest(e) for k,e in cells)
    print("Largest closed window",width)
    if width>18:
        print("Abstain")
        return
    groups = defaultdict(list)
    rows,orders = [],[]
    for key,events in cells:
        z,q = run.centered(events)
        t = [e.time for e in events]
        a,b = bounds(t,z)
        low,high = (1/len(z)+run.edge_sum(x,z)/q for x in (a,b))
        inner = coarse.solve(events,coarse.windows(events))
        assert low<=inner[0]+1e-10 and high>=inner[1]-1e-10
        d = key[0].isoformat()
        rows.append((d,low,high))
        orders.extend((d,i,events[u].key,events[v].key)
                      for i,(u,v) in enumerate(zip(a,b),1))
        groups["2015-03-31" if d=="2015-04-01" else d].append((low,high))
    print("Cells crossing zero",sum(a< -1e-9 and b>1e-9 for _,a,b in rows))
    for k in range(2):
        x = [fmean(v[k] for v in cell) for cell in groups.values()]
        omit = [fmean(x[:i]+x[i+1:]) for i in range(len(x))]
        print(("Low","High")[k],"units",len(x),"positive",sum(a>1e-9 for a in x),
              "mean, omission extremes",fmean(x),min(omit),max(omit))
        if k==0:
            print("Positive guarantee",min([fmean(x),*omit])>1e-9)
    if args.directory:
        for name,heading,records in [("scores","date low high",rows),
                                     ("orders","date rank low_key high_key",orders)]:
            with (args.directory/("time-"+name+".csv")).open("x",newline="") as f:
                w = csv.writer(f)
                w.writerow(heading.split())
                w.writerows(records)


if __name__=="__main__":
    main()
