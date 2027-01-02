"""Small impossibility certificates. Enumerate four path choices per row pair."""
import sys
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import raw, sample, S
U = 2*S


def pair(data, i, j, gap):
    pieces = set()
    for x,y in product((0,1),repeat=2):
        marks = [(a+b,b-a,path) for line,path in ((i,x),(j,y)) for a,b in data[line]]
        intervals = [(60*U,300*U)]
        for (t,l,p),(s,h,q) in combinations(marks,2):
            if p == q:
                if abs(t-s) < gap*U or 1000*abs(l-h) > 3*abs(t-s):
                    intervals = []
                    break
                continue
            center = (p-q)*(t-s)
            lo, hi = center-gap*U, center+gap*U
            intervals = [(u,v) for a,b in intervals
                         for u,v in ((a,min(b,lo)),(max(a,hi),b)) if u<=v]
        pieces.update(intervals)
    out = []
    for a,b in sorted(pieces):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1],b))
        else:
            out.append((a,b))
    return out


if __name__ == '__main__':
    (_,first),(_,second) = sample(raw(sys.argv[1]))
    for data,g,starts in ((first,61,(2094,2096)),
                          (second,17,(2168,2171,2180)),
                          (second,50,(2180,2205))):
        shared = [(60*U,300*U)]
        for i in starts:
            spans = pair(data,i,i+1,g)
            print(g, i, i+1, *(f'[{Decimal(a)/U:f},{Decimal(b)/U:f}]' for a,b in spans))
            shared = [(max(a,x),min(b,y)) for a,b in shared for x,y in spans
                      if max(a,x)<=min(b,y)]
        if g == 50:
            assert not shared
            print('no common H')
            continue
        ((a,b),) = shared
        # A fit at g+d gives a fit for each H within d at g, clipped
        # to the domain. The intersection here touches neither endpoint.
        assert 60*U < a <= b < 300*U
        print('common necessary H', Decimal(a)/U, Decimal(b)/U)
        print('upper bound on g', g+Decimal(b-a)/(2*U),
              'equality requires H', Decimal(a+b)/(2*U))
    short = [(sum(b)-sum(a),i,k) for i,seq in second.items()
             for k,(a,b) in enumerate(zip(seq,seq[1:]),1) if sum(b)-sum(a) < 50*U]
    d,i,k = min(short)
    print(len(short), 'short consecutive gaps on', sorted({row for _,row,_ in short}))
    print('shortest ms', Decimal(d)/U, 'A line', i, 'retained positions', k, k+1)
