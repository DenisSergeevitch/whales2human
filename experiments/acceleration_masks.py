"""Matched interpolation controls for acceleration_lull.py. CPython 3.13."""
from collections import defaultdict
from functools import cache
from hashlib import sha256
from itertools import accumulate, groupby, product
from math import ceil, hypot
from pathlib import Path
from random import Random
from statistics import median, fmean
from decimal import Decimal
import runpy
import sys


reader = Path(__file__).with_name('acceleration_lull.py')
digest = '24f6430147c547cd24a14ceb2effc4e34612df23f500856a3962b187cf1e6a15'
if not __debug__ or reader.is_symlink() or sha256(reader.read_bytes()).hexdigest() != digest:
    raise ValueError('Check flags and script version')
api = runpy.run_path(str(reader))
checked = api['checked']
detect = api['detector']


def decompose(mask):
    return [tuple(j for _,j in group)
            for _,group in groupby(enumerate(sorted(mask)), key=lambda p:p[1]-p[0])]


def choices(run, mask, mode):
    def stratum(j):
        return (j+5)//10
    for i in range(51-len(run)):
        moved = range(i, i+len(run))
        if mode != 3 and not mask.isdisjoint(moved):
            continue
        if mode == 2:
            if abs(i-run[0]) > 5:
                continue
        elif any(stratum(x) != stratum(y) for x,y in zip(run,moved)):
            continue
        yield moved


def alternatives(mask, mode, limit, seed):
    runs = decompose(mask)
    options = [list(choices(r,mask,mode)) for r in runs]

    @cache
    def size(k, floor, same):
        if k == len(runs):
            return int(not same)
        return sum(size(k+1, r.stop+1, same and r.start==runs[k][0])
                   for r in options[k] if r.start >= floor)

    def decode(index):
        floor, same, other = 0, True, set()
        for k, row in enumerate(options):
            for r in row:
                if r.start < floor:
                    continue
                agrees = same and r.start==runs[k][0]
                count = size(k+1, r.stop+1, agrees)
                if index < count:
                    floor, same = r.stop+1, agrees
                    other.update(r)
                    break
                index -= count
            else:
                raise ValueError('Bad rank')
        assert not same and index==0 and len(mask)==len(other)
        assert [len(r) for r in runs]==[len(r) for r in decompose(other)]
        assert mode==3 or other.isdisjoint(mask)
        return frozenset(other)

    total = size(0,0,True)
    sample = range(total) if total<=limit else Random(seed).sample(range(total), limit)
    masks = [decode(j) for j in sample]
    assert len(set(masks))==len(masks) and mask not in masks
    # Compare with explicit Cartesian enumeration for small problems.
    cells = 1
    for row in options:
        cells *= len(row)
    if 0 < cells <= 20000:
        literal = [set().union(*rs) for rs in product(*options)
                   if all(a.stop < b.start for a,b in zip(rs, rs[1:]))]
        literal = [x for x in literal if x!=mask]
        assert total==len(literal) and all(literal[j]==m for j,m in zip(sample,masks))
    return total, masks


def edit(data, mask):
    changed = data.copy()
    for r in decompose(mask):
        i,j = r[0]-1,r[-1]+1
        assert i>=0 or j<50
        for t in r:
            if i<0:
                changed[t] = data[j]
            elif j==50:
                changed[t] = data[i]
            else:
                changed[t] = (data[i]*(j-t) + data[j]*(t-i))/(j-i)
    return int(detect(changed)[1]), max(abs(x-y) for x,y in zip(data,changed))/median(data)


def windows(root):
    tags = api['timing'](root)
    links = api['corroboration'](tags)
    pins = checked(reader.parent/'translator/sensors.sha256',api['PIN'])
    refs = {f[5:9]:(p,f) for p,f in (s.split() for s in pins.decode().splitlines())}
    for panel in ('EARLY','LATE'):
        for tag in api[panel]:
            checksum,name = refs[tag]
            trace = api['movement'](checked(root/'S06'/name,checksum))
            p,v = trace
            rows = tags[tag]
            ticks = {int(10*t+Decimal('.5')) for r in rows for t in accumulate((r.time,*r.gaps))}
            starts = {r.line:ceil(10*r.time)+5 for r in rows}
            for c in api['run'](tag,rows,links,trace,0):
                if not c.clean:
                    continue
                k = starts[c.line]
                mask = {j for j in range(50) if k+j in ticks}
                data = [hypot(*(v[k+j+m*len(p)] for m in range(3))) for j in range(50)]
                new,amplitude = edit(data,mask)
                assert detect(data)[1]==c.hit
                if c.hit:
                    n,_,_,flip,_,size = c.audit[4][2]
                    assert n==len(mask) and bool(1-new)==flip and amplitude==size
                yield panel,c,data,mask,new,amplitude


def attribution(root,cases):
    tags = api['timing'](root)
    for _,c,data,mask,new,_ in cases:
        if not c.hit:
            if new:
                print('new dip after interpolation', c.line)
            continue
        rows = tags[c.tag]
        start = next(r.time for r in rows if r.line==c.line)
        k = ceil(10*start)+5
        sources = defaultdict(set)
        for r in rows:
            for t in accumulate((r.time,*r.gaps)):
                j = int(10*t+Decimal('.5'))-k
                if 0<=j<50:
                    sources[r.line].add(j)
        own = sources[c.line]
        other = set().union(*(s for i,s in sources.items() if i!=c.line))
        assert not own.intersection(other) and own.union(other)==mask
        print('anchor, actual, anchor train only, others only, tick counts',
              c.line,1-new,1-edit(data,own)[0],1-edit(data,other)[0],len(own),len(other))
        if new:
            continue
        flips = [j for j in range(50) if not edit(data,{j})[0]]
        print('sufficient single samples, marked subset',flips,sorted(mask.intersection(flips)))
        print('individual train masks sufficient',sorted(i for i,s in sources.items()
                                                       if not edit(data,s)[0]))
        if c.line!=1112:
            continue
        assert flips==[40] and 40 in sources[1114] and edit(data,mask-{40})[0]
        later = next(r.time for r in rows if r.line==1114)
        assert int(10*later+Decimal('.5'))-k==40
        changed = data.copy()
        changed[40] = (data[39]+data[41])/2
        print('other train onset lag',later-start,'edit',edit(data,{40})[1])
        print('before and after bins',detect(data)[0],detect(changed)[0])
        total,placed = alternatives(mask,3,100000,0)
        assert len(placed)==total
        table = defaultdict(lambda:[0,0])
        for option in placed:
            counts = table[len(option.intersection(mask))]
            counts[0] += 1
            counts[1] += 1-edit(data,option)[0]
        print('line 1112 all overlapping controls, erased',total,sum(r[1] for r in table.values()))
        print('shared ticks, count and erased',sorted(table.items()))


def main(root):
    cases = list(windows(root))
    assert len(cases)==237 and sum(c.hit for _,c,*_ in cases)==14
    assert sum(c.hit and not new for _,c,_,_,new,_ in cases)==4
    for mode in (1,2,3):
        print('mode',mode)
        for panel in ('EARLY','LATE'):
            for state in (1,0):
                group = [r for r in cases if r[0]==panel and r[1].hit==state]
                by_date = defaultdict(list)
                for _,c,data,mask,new,actual in group:
                    n,options = alternatives(mask,mode,8192 if state else 512,10000*mode+c.line)
                    tests = [edit(data,opt) for opt in options]
                    flips = sum(value!=state for value,_ in tests)
                    bigger = sum(amount>=actual for _,amount in tests)
                    if state:
                        print('line, placements, checked, erased, controls erased, size, as large',
                              c.line,n,len(options),1-new,flips,round(actual,8),bigger)
                    if tests:
                        by_date[c.tag].append((int(new!=state),flips/len(tests),bigger/len(tests)))
                supported = [x for t in by_date.values() for x in t]
                print(panel,'erase' if state else 'create','windows, actual flips, dated groups',
                      len(group),sum(r[4]!=state for r in group),len(by_date))
                if not supported:
                    continue
                print('supported, actual flips, mean control flips summed, any control flip, '
                      'any control as large',len(supported),sum(x[0] for x in supported),
                      round(sum(x[1] for x in supported),6),sum(x[1]>0 for x in supported),
                      sum(x[2]>0 for x in supported))
                differences = {k:fmean(a-b for a,b,_ in v) for k,v in by_date.items()}
                print('actual minus alternative, equal dates',
                      round(fmean(differences.values()),7),{k:round(v,7) for k,v in differences.items()})

    attribution(root,cases)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
