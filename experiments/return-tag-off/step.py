"""Exact post-review bounds on the frozen test counts. Standard library only."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

FILE = Path(__file__).with_name('counts.csv')
CELLS = ('00','01','10','11')


def read():
    if sha256(FILE.read_bytes()).hexdigest()!='1afbcf64ec7d98001374321bae7449e256b5d9076b7baec424144b0297c2163b':
        raise ValueError('Use the original grouped counts')
    with FILE.open(newline='') as f:
        return [r for r in csv.DictReader(f) if r['sample']=='test']


def weights(rows,equal_dates):
    days = Counter()
    for r in rows:
        days[r['tag']] += int(r['n'])
    return [(r, F(int(r['n']),len(days)*days[r['tag']] if equal_dates else days.total()))
            for r in rows]


def terms(sample):
    cells = {k:[F(0),F(0)] for k in CELLS}
    for r,w in sample:
        y = int(r['early'])
        sign = int(r['tempo'])-int(r['progress'])
        cells[r['young']+r['sparse']][1-y] += w*sign*(2*y-1)
    return list(cells.values())


def choices(a,b,d):
    """Best clipped probabilities, or free ordered probabilities for d=None."""
    lo,hi = (F(0),F(1)) if d is None else (d,min(2*d,F(1)))
    m,q = max(a,b),abs(a-b)
    optimum = m/q if q else hi if m>0 else lo
    w = min(hi,max(lo,optimum))
    low,high = (F(0),w) if a>=b else (1-w,F(1))
    if d is not None:
        p = w-d if a>=b else 1-w+d
        assert (low,high)==(max(0,p-d),min(1,p+d))
    else:
        p = None
    return 2*m*w-q*w*w,(low,high),p


def best(cells,d):
    return sum(choices(a,b,d)[0] for a,b in cells)


def envelope(cells):
    # Between knots the best width in each cell is constant, d or 2d.
    knots = {F(0),F(1,2),F(1)}
    for a,b in cells:
        if a!=b:
            v=max(a,b)/abs(a-b)
            knots.update(x for x in (v,v/2) if 0<x<1)
    ordered = sorted(knots)
    points = set(knots)
    for left,right in zip(ordered,ordered[1:]):
        mid=(left+right)/2
        points.add(mid)
        x,y,z = (best(cells,k) for k in (left,mid,right))
        # V(left+t*(right-left)) = A*t*t + B*t + x
        A = 2*(x+z-2*y)
        B = z-x-A
        if A<0 and 0 < -B/(2*A) < 1:
            points.add(left-(right-left)*B/(2*A))
    value = max(best(cells,d) for d in points)
    return value, sorted(d for d in points if best(cells,d)==value)


def check(sample,cells,d):
    pairs = [choices(a,b,d) for a,b in cells]
    forecasts = {k:x[1] for k,x in zip(CELLS,pairs)}
    loss = F(0)
    for r,w in sample:
        numbers=forecasts[r['young']+r['sparse']]
        loss+=w*((numbers[int(r['progress'])]-int(r['early']))**2
                 -(numbers[int(r['tempo'])]-int(r['early']))**2)
    if loss!=best(cells,d):
        raise ValueError('Direct losses differ')
    return loss,' '.join(f'{k}={v[2]}' if d is not None else f'{k}=({v[1][0]},{v[1][1]})'
                        for k,v in zip(CELLS,pairs))


def test(rows,equal_dates,omission='none'):
    sample = weights([r for r in rows if r['tag']!=omission],equal_dates)
    cells = terms(sample)
    top,positions = envelope(cells)
    fixed,p = check(sample,cells,F(1,10))
    free,pairs = check(sample,cells,None)
    value,probs = check(sample,cells,positions[0])
    if not fixed<=top<=free or value!=top:
        raise ValueError('Incorrect ordering')
    print('omit',omission,'fixed',fixed,'common',top,'step',positions[0],
          'only zero',positions==[0],'free',free)
    if omission=='none':
        print('  signed early/late weights',*['('+', '.join(map(str,pair))+')' for pair in cells])
        print('  fixed p',p)
    if top>0 or omission=='none':
        print('  common p',probs)
    if free>0:
        print('  free (low, high)',pairs)
    return fixed,top,free


def main():
    rows=read()
    different=[r for r in rows if r['tempo']!=r['progress']]
    for panel,name in [(different,'opposite'),(rows,'all')]:
        print(name,sum(int(r['n']) for r in panel),'equal dates')
        test(panel,True)
        for key in sorted({r['tag'] for r in panel}):
            test(panel,True,key)
        print(name,'equal cases')
        test(panel,False)


if __name__=='__main__':
    main()
