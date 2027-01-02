"""Are two first clicks a valid comparison? Rebuild lags from within-row matches."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import runpy
import sys
from statistics import median

lib = runpy.run_path(str(Path(__file__).with_name('score.py')))


def clicks(row):
    n = int(row['nClicks'])
    seq = [F(row['TsTo'])*1000]
    for i in range(1, n):
        try:
            delta = F(row['ICI'+str(i)])*1000
        except (ValueError, KeyError):
            return []
        if delta <= 0:
            return []
        seq.append(seq[-1]+delta)
    return seq


def align(a,b):
    """A best chain is a longest increasing subsequence in some lag strip."""
    pairs = [(i,j,y-x) for i,x in enumerate(a) for j,y in enumerate(b)]
    size, solutions = 3,set()
    for z in set(d for i,j,d in pairs):
        strip = [p for p in pairs if z <= p[2] <= z+5]
        if len(strip)<size:
            continue
        lengths, back = [],[]
        for k,(i,j,_) in enumerate(strip):
            predecessors = [l for l,(r,s,_) in enumerate(strip[:k]) if r<i and s<j]
            best = max((lengths[l] for l in predecessors), default=0)
            lengths.append(best+1)
            back.append([l for l in predecessors if lengths[l]==best])
        if max(lengths)<size:
            continue
        if max(lengths)>size:
            size, solutions = max(lengths),set()

        def trace(k, suffix):
            chain = (strip[k],) + suffix
            if not back[k]:
                solutions.add(chain)
            for l in back[k]:
                trace(l, chain)
        for k, length in enumerate(lengths):
            if length==size:
                trace(k, ())
    return solutions


def recount(a,b):
    """Slow direct enumeration for the decisive cases."""
    for length in range(min(len(a),len(b)),2,-1):
        best = set()
        for ii in combinations(range(len(a)), length):
            for jj in combinations(range(len(b)), length):
                chain = tuple((i,j,b[j]-a[i]) for i,j in zip(ii,jj))
                ds = [x[2] for x in chain]
                if max(ds)-min(ds)<=5:
                    best.add(chain)
        if best:
            return best
    return set()


def bounds(rows):
    """Existence by interval propagation, universal by worst pair."""
    intervals = None
    universal = True
    observed = []
    for t, choices in rows:
        if not choices:
            continue
        if any(max(abs(max(choices)-min(s)),abs(min(choices)-max(s)))>2+6*(t-u)
               for u,s in observed):
            universal = False
        if intervals is None:
            intervals = [(y-1,y+1) for y in choices]
        else:
            step = 6*(t-observed[-1][0])
            new = []
            for c in choices:
                for l,h in intervals:
                    lo,hi = max(c-1,l-step),min(c+1,h+step)
                    if lo<=hi:
                        new.append((lo,hi))
            intervals = []
            for l,h in sorted(new):
                if intervals and l<=intervals[-1][1]:
                    intervals[-1]=(intervals[-1][0],max(intervals[-1][1],h))
                else:
                    intervals.append((l,h))
        observed.append((t,choices))
    return int(intervals is None or bool(intervals)), int(universal)


def classify(rows):
    return bounds(rows)+tuple(min(a,b) for a,b in zip(bounds(rows[::2]),bounds(rows[1::2])))


def main(root):
    rows = dict(enumerate(lib['read'](root,'s.csv'),2))
    _, groups = lib['blocks'](root)
    counts, choices_count, types = Counter(), Counter(), Counter()
    totals = [[0]*4 for i in range(3)]
    focus = {4,9,28,35,38}
    verified = 0
    print('id line first matches lag_change_ms')
    for number, (key, points) in enumerate(sorted(groups.items()),1):
        raw, rebuilt, cautious = [],[],[]
        for t,d,i,j in sorted(points,key=lambda x:(x[0],x[2:])):
            a,b=clicks(rows[i]),clicks(rows[j])
            sol=align(a,b)
            first={s[0][:2]==(0,0) for s in sol}
            status = {(): 'unscored',(True,):'forced',(False,):'impossible',
                      (False,True):'optional'}[tuple(sorted(first))]
            counts[status]+=1
            med = {median([z for r,s,z in path]) for path in sol}
            choices_count[len(med)]+=1
            if number in focus or status!='forced':
                assert recount(a,b)==sol
                verified+=1
            if status!='forced' or i in {1352,1353,1354,2034,2267,2678,3508,3510}:
                print(number,f'{i}/{j}',status,len(sol),*(f'{float(z-d):+.6f}' for z in sorted(med)))
            raw.append((t,{d}))
            rebuilt.append((t,med))
            cautious.append((t,med if len(med)==1 else {d}))
        results = list(map(classify,(raw,rebuilt,cautious)))
        if number in focus or any(not z[3] for z in results):
            print('block',number,*(''.join(map(str,x)) for x in results))
        for j,vec in enumerate(results):
            totals[j]=[a+b for a,b in zip(totals[j],vec)]
        types[results[0],results[1]]+=1
    print('status',sorted(counts.items()),'medians',sorted(choices_count.items()),'verified',verified)
    print('one_any one_all alternating_any alternating_all')
    for name,vec in zip(['raw','rebuilt','cautious'],totals):
        print(name,*vec)
    for transition,c in sorted(types.items()):
        print('transition',*(''.join(map(str,x)) for x in transition),c)


if __name__=='__main__':
    main(Path(sys.argv[1]))
