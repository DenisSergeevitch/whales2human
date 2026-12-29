"""Minimum start gaps under local phase rotations, shared across role pairs."""
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

SEC = 10**9
DRAWS = 9999


def read(path, pin):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == pin
    with open(path) as f:
        return list(csv.DictReader(f))


def screen(label, rows, excluded, seconds=2, trim=False):
    width = seconds*SEC
    data = defaultdict(lambda: defaultdict(list))
    for line,r in enumerate(rows,2):
        if line not in excluded:
            t = round(Decimal(r['TsTo'])*SEC)
            data[r['REC']][t//width,int(r['Whale'])].append(t)
    rng = np.random.default_rng(4476)
    overall = np.zeros(DRAWS+1,dtype=int)
    effects = []
    total = ties = 0
    print(label, "REC pairs hits zero expected")
    for rec,groups in sorted(data.items()):
        bounds = min(groups)[0],max(groups)[0]
        events = defaultdict(list)
        for (k,role), times in sorted(groups.items()):
            if trim and k in bounds:
                continue
            offset = np.r_[0,rng.integers(0,width,DRAWS)]
            for t in times:
                events[role].append((k,k*width+(t%width+offset)%width))
        count = np.zeros_like(overall)
        pairs = zero = 0
        for a,b in combinations(sorted(events),2):
            pairs += 1
            hit = np.zeros(DRAWS+1,dtype=bool)
            tied = False
            for ka,x in events[a]:
                for kb,y in events[b]:
                    if abs(ka-kb) <= 1:
                        tied |= x[0]==y[0]
                        hit |= np.abs(x-y) < SEC//10
            count += hit
            zero += int(tied)
        if pairs:
            total += pairs
            ties += zero
            overall += count
            mu = count[1:].mean()
            effects.append(count[0]-mu)
            if label == "primary":
                print(rec,pairs,count[0],zero,"%.5f"%mu)
    draws = overall[1:]
    diff = overall[0]-draws.mean()
    lo,hi = np.quantile(draws,[.025,.975])
    print("summary", label, "REC pairs hits zeros",len(effects),total,overall[0],ties,
          "null %.5f [%.3f %.3f]"%(draws.mean(),lo,hi),
          "excess %.5f omissions %.5f %.5f"%(diff,diff-max(effects),diff-min(effects)),
          "pass", bool(overall[0]>hi and diff>max(effects)))


if __name__ == "__main__":
    events = read(sys.argv[1],"1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    links = read(sys.argv[2],"61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    drop = {int(r['click_twice'] or max(int(r['line']),int(r['other_line'])))
            for r in links if r['table']=='dialogues'}
    print("rows, removed",len(events),len(drop))
    screen("primary",events,drop)
    screen("raw",events,set())
    screen("one",events,drop,1)
    screen("four",events,drop,4)
    screen("interior",events,drop,trim=True)
