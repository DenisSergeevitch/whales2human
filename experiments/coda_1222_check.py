"""T-1222. Adapt T-1196 GMT grid scan. Optimize by dilating constant-cost spans."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from math import isfinite
from pathlib import Path


def tracks(path):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
    data = defaultdict(dict)
    with path.open(newline='', encoding='utf-8') as source:
        for row in csv.DictReader(source):
            name = row['ind']
            if name not in ('sw17_182a', 'sw17_182b', 'sw17_186a', 'sw17_186b'):
                continue
            width = round(Decimal(row['duration'])*1000)
            if width < 1:
                continue
            day = datetime(2017, 7, 1 if name.startswith('sw17_182') else 5)
            stamp = datetime.fromisoformat(row['GMTtime']) - day
            start = int(stamp.total_seconds())*1000 + round(Decimal(row['sfromtot'])*1000)%1000
            fields = [float(row[k]) if row[k] not in ('NA','') else float('nan')
                      for k in ('depth_first', 'pitch_first')]
            data[name[-4:]].setdefault(start, (start, start+width, row['label'], int(row['']), *fields))
    return {k:sorted(v.values()) for k,v in data.items()}


def scan(data, day, shift):
    begin, end, cap = {'182':(62236000,108052000,30000),
                        '186':(83338000,128792000,38000)}[day]
    rows = {}

    for recipient in ('a', 'b'):
        tag = day+recipient
        other = day+('a' if recipient=='b' else 'b')
        x, y = data[other], data[tag]
        dx = 1000*shift if other.endswith('b') else 0
        dy = 1000*shift if tag.endswith('b') else 0
        a = [r[0]+dx for r in x]
        b = [r[0]+dy for r in y]
        for s in range(begin+(-begin)%15000, end-14999, 15000):
            i = bisect_right(a, s)-1
            j = bisect_right(b, s)-1
            if min(i,j)<0 or x[i][2]!='RC' or y[j][2]!='RC':
                continue
            if min(a[i],b[j])<begin or max(a[i],b[j])>s-5000:
                continue
            if not all(map(isfinite, (*x[i][4:], *y[j][4:]))):
                continue
            stop = y[j][1]+dy
            if not (s < x[i][1]+dx <= s+15000 and stop > s):
                continue
            nxt = b[j+1] if j+1<len(b) else float('inf')
            if nxt<=end:
                status = int(nxt<=stop+1000 and y[j+1][2]=='BUZZ')
            else:
                status = -1 if end<stop+1000 else 0
            t = x[i][1]+dx
            rows.setdefault((tag,j),(t,stop-t,status))
    return sorted(rows.values()), begin, end, cap


def solve(rows, lo, hi, cap, rate, start, finish, sign):
    # Inclusive integer ranges. Negative unit costs minimize minus hits.
    spans = [(0,cap,0)] if start is None else [(start,start,0)]
    last = lo
    marginal = line_hits = 0
    prev = start if start is not None else cap//2
    for t,gap,label in rows+[(hi,0,0)]:
        step = rate*(t-last)//1000
        last = t
        line = cap//2
        l, r = 0, cap
        if start is not None:
            line = start+(finish-start)*(t-lo)//(hi-lo)
            u,v = (t-lo)*rate//1000,(hi-t)*rate//1000
            l,r = max(l,start-u,finish-v),min(r,start+u,finish+v)
        assert abs(line-prev)<=step
        prev = line
        # Adding one point first gives independent bounds with endpoint anchors.
        yes = label==1 or (label==-1 and sign<0)
        i,j = (gap-90000,gap-1) if yes else (-1,-1)
        marginal += (i<=l and r<=j) if sign>0 else (i<=r and l<=j)
        line_hits += i<=line<=j
        if not yes:
            # Dilation alone still enforces integer step rounding.
            i = j = -1
        grown = [(max(l,a-step),min(r,b+step),c) for a,b,c in spans
                 if a-step<=r and b+step>=l]
        ends = sorted({p for a,b,_ in grown for p in (a,b+1)} |
                      {p for p in (i,j+1) if l<p<=r})
        spans = []
        for a,b in zip(ends,ends[1:]):
            costs = [c for x,y,c in grown if x<=a<=y]
            if not costs:
                continue
            c = min(costs)+sign*(i<=a<=j)
            if spans and spans[-1][1]==a-1 and spans[-1][2]==c:
                a = spans.pop()[0]
            spans.append((a,b-1,c))
    best = sign*min(c for a,b,c in spans)
    assert sign*marginal<=sign*best<=sign*line_hits
    return marginal,best,line_hits


def main(path):
    # Two individually possible hits cannot both fit a 14 ms step.
    assert solve([(1000,2000,1),(2000,100000,1)],0,3000,30000,14,
                 None,None,-1)==(2,1,1)
    data = tracks(path)
    for day in ('182','186'):
        for offset in (0,-2,2):
            rows,lo,hi,cap = scan(data,day,offset)
            for kind,l,r in [('flat',cap//2,cap//2),('rise',cap//4,3*cap//4),
                             ('free',None,None)]:
                for rate in (14,7,28):
                    bounds = [solve(rows,lo,hi,cap,rate,l,r,s) for s in (1,-1)]
                    print('range',day,1000*offset,kind,rate,len(rows),
                          *(x for pair in zip(*bounds) for x in pair))


if __name__=='__main__':
    main(Path(sys.argv[1]))
