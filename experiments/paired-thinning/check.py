"""Rebuild eligibility and gains from the public pair table, stdlib only."""
from argparse import ArgumentParser
import ast
from bisect import bisect_left
from collections import defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from math import fsum, isfinite, log
from pathlib import Path
from statistics import median


def samples(raw, right):
    times = sorted(raw)
    scale = 10**13
    span = 60*scale
    available = []
    for k in range(times[0]//span, times[-1]//span):
        begin = k*span
        if begin<times[0]:
            continue
        windows = []
        heads = None
        for start,end in ((0,30*scale),(3015*scale//100,span)):
            cuts = [bisect_left(times,begin+t) for t in (start,end)]
            picks = times[cuts[0]:cuts[1]]
            z = [raw[t] for t in picks]
            gaps = sorted(log((b-a)/scale) for a,b in zip(picks,picks[1:])
                          if scale//4<=b-a<=5*scale//2)
            if len(z)<8 or not all(map(isfinite,z)) or len(gaps)<6:
                break
            def quantile(j):
                q, r = divmod((len(gaps)-1)*j,4)
                return (gaps[q]*(4-r)+gaps[q+1]*r)/4
            v = (z[-1]-z[0])*scale/(picks[-1]-picks[0])
            windows.append((quantile(3)-quantile(1),median(gaps),median(z),v))
            if start==0:
                heads = [t-begin for t in picks]
                if not right:
                    break
        if len(windows)==1+right:
            available.append((heads,windows[0],windows[-1][0]/log(10)))
    if len(available)>64:
        available = [available[(len(available)-1)*j//63] for j in range(64)]
    cut = list(map(median,zip(*(r[1] for r in available))))
    return [(t,tuple(v>c for v,c in zip(x,cut)),y) for t,x,y in available]


def passes(t,u):
    left = 0
    remaining = 0
    gaps = 0
    last = -1
    for i,mark in enumerate(t):
        while left<len(u) and u[left]<mark-15*10**11:
            left += 1
        if left==len(u) or u[left]>mark+15*10**11:
            remaining += 1
            if i and last==i-1 and 25*10**11<=mark-t[i-1]<=25*10**12:
                gaps += 1
            last = i
    return remaining>=8 and gaps>=6


def risk(rows, cue):
    cells = defaultdict(list)
    for h,x,y in rows:
        cells[(h,x if cue else None)].append(y)
    def ss(seq):
        m = fsum(seq)/len(seq)
        return fsum((y-m)**2 for y in seq)
    return fsum(map(ss,cells.values()))/len(rows)


def hold(rows, flags, train_mark):
    observed = [row for row,flag in zip(rows,flags) if flag==train_mark]
    tests = [row for row,flag in zip(rows,flags) if flag==1-train_mark]
    cells = defaultdict(list)
    for h,x,y in observed:
        cells[()].append(y)
        cells[(h,)].append(y)
        cells[h,x].append(y)
    means = {k:fsum(v)/len(v) for k,v in cells.items()}
    zero = means[()]
    def square(row,extra):
        h,x,y = row
        base = means.get((h,),zero)
        m = means.get((h,x),base) if extra else base
        return (y-m)**2
    return [fsum(square(row,extra) for row in tests) for extra in (False,True)]


def check(a,b,metrics):
    rows = []
    ids = []
    lost = 0
    for j,(u,h,y) in enumerate(b):
        cues = set()
        for i,(t,x,_) in enumerate(a):
            if passes(t,u) and passes(u,t):
                rows.append((h,x[0],y))
                ids.append((i,j))
                cues.add(x[0])
        lost += len(cues)<2
    for title,mode in [('time',lambda n:int(n>=32)),('parity',lambda n:n&1)]:
        for which in ('B','both'):
            keep = [(row,mode(j)) for row,(i,j) in zip(rows,ids)
                    if which=='B' or mode(i)==mode(j)]
            data, flags = zip(*keep)
            totals = [sum(col)/len(keep) for col in zip(hold(data,flags,0),hold(data,flags,1))]
            metrics[title,which].append(totals)
    return len(rows), risk(rows,False)-risk(rows,True), lost


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('table',type=Path)
    p.add_argument('--pairs',type=Path,default=Path(__file__).resolve().parents[1]/
                   'search-irregularity-coupling'/'score.py')
    p.add_argument('--result',type=Path,default=Path(__file__).with_name('screen.txt'))
    args = p.parse_args()
    text = args.pairs.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(text).hexdigest()=='9cca54f5d35c43a79c3dd57bc6a02ce73247be7945b3bd5a0dd55d582fcf090c'
    panel = ast.literal_eval(text.decode().split('PAIRS = ',1)[1].split('\n\n',1)[0])
    groups = {}
    for a,b,_,day in panel:
        ordinal = date.fromisoformat(day).toordinal()
        groups.setdefault(ordinal,(a,b))
    pairs = [groups[d] for d in sorted(groups) if d-1 not in groups]
    raw = {name:{} for pair in pairs for name in pair}
    with args.table.open('rb') as f:
        h = sha256(next(f))
        for line in f:
            h.update(line)
            _,t,tag,z = line.split()
            name = tag.decode().strip('"')
            if name in raw:
                raw[name].setdefault(int(Decimal(t.decode())*10**13),
                                     float('nan') if z==b'NA' else float(z))
    assert h.hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    panels = [(samples(raw[a],False), samples(raw[b],True)) for a,b in pairs]
    seen = set()
    metrics = defaultdict(list)
    total = 0
    for line in args.result.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('panel ') and line[6].isdigit():
            _,i,j,n,k,g,_,_,_,missing = line.split()
            a,b = panels[int(i)-1][0],panels[int(j)-1][1]
            assert len(a)*len(b)==int(n) and i!=j
            count, gain, lost = check(a,b,metrics)
            assert count==int(k) and lost==int(missing)
            assert abs(gain-float(g))<=1e-12+abs(gain)*5e-9
            seen.add((i,j))
            total += count
    assert len(seen)==42
    print(len(seen),'panels,',total,'selected combinations, all primary gains and support counts match')
    for key,rows in metrics.items():
        base, extra = map(fsum,zip(*rows))
        print(*key,'relative gain (%)',format(100*(base-extra)/base,'.10g'))


if __name__ == '__main__':
    main()
