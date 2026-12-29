"""Recount close role pairs with one shared time vector per event."""
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

N = 9999
SEC = 10**9
LIMIT = SEC//10


def records(path, pin):
    assert sha256(Path(path).read_bytes()).hexdigest() == pin
    with open(path, newline='', encoding='utf-8-sig') as file:
        yield from csv.DictReader(file)


def simulate(name, width, removed, trim=False):
    by_rec = defaultdict(list)
    for line,(rec,role,t) in enumerate(events,2):
        if line not in removed:
            by_rec[rec].append((t//width,role,t))
    rng = np.random.default_rng(4476)
    total = np.zeros(N+1,dtype=int)
    pairs = exact = size = groups = 0
    contributions = []
    for rec,rows in sorted(by_rec.items()):
        if trim:
            first,last = min(rows)[0],max(rows)[0]
            rows = [r for r in rows if first < r[0] < last]
        size += len(rows)
        shifts = {}
        # Column zero retains the observed event times.
        samples = []
        rows.sort()
        for b,role,t in rows:
            if (b,role) not in shifts:
                offsets = np.empty(N+1,dtype=np.int64)
                offsets[0] = 0
                offsets[1:] = rng.integers(0,width,N)
                shifts[b,role] = offsets
            samples.append(b*width + (t%width+shifts[b,role])%width)
        groups += len(shifts)
        roles = sorted({role for _,role,_ in rows})
        hits = {pair:np.zeros(N+1,dtype=bool) for pair in combinations(roles,2)}
        zeros = set()
        for i,(b,role,t) in enumerate(rows):
            for j in range(i+1,len(rows)):
                c,other,u = rows[j]
                if c > b+1:
                    break
                if role != other:
                    pair = tuple(sorted((role,other)))
                    if t == u:
                        zeros.add(pair)
                    hits[pair] |= np.abs(samples[i]-samples[j]) < LIMIT
        brute = {tuple(sorted((a,b))) for (_,a,t),(_,b,u) in combinations(rows,2)
                 if a != b and abs(t-u) < LIMIT}
        assert brute == {pair for pair,x in hits.items() if x[0]}
        exact += len(zeros)
        pairs += len(hits)
        if hits:
            result = np.sum(list(hits.values()),axis=0)
            total += result
            contributions.append(result[0]-result[1:].mean())
    mean = total[1:].mean()
    q = np.quantile(total[1:],[.025,.975])
    print(name,'rows groups pairs zeros hits',size,groups,pairs,exact,total[0],
          'mean interval min_omitted max_omitted', mean,q,total[0]-mean-max(contributions),
          total[0]-mean-min(contributions),flush=True)


events = [(r["REC"],int(r["Whale"]),round(Decimal(r["TsTo"])*SEC))
          for r in records(sys.argv[1],"1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")]
discard = {int(r["click_twice"] or max(int(r["line"]),int(r["other_line"])))
           for r in records(sys.argv[2],"61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
           if r["table"]=="dialogues"}
simulate("primary",2*SEC,discard)
simulate("raw",2*SEC,set())
simulate("one",SEC,discard)
simulate("four",4*SEC,discard)
simulate("trimmed",2*SEC,discard,True)
