"""Daily calibration check on the fixed summaries, Python 3.12."""
from pathlib import Path
from fractions import Fraction as Q
from hashlib import sha256
from statistics import mean
from collections import defaultdict
from csv import DictReader
import re

ROOT = Path(__file__).resolve().parents[1]
ONE = Q(1,12)


def read(path, digest):
    data = (ROOT/path).read_bytes()
    assert sha256(data).hexdigest() == digest
    return data.decode().splitlines()


def panels():
    out = defaultdict(dict)

    def add(region, day, n, seen, expected, k=1):
        assert day not in out[region]
        def unit(s):
            return Q(1, 10**len(s.split('.')[1]))
        half = (unit(seen)+unit(expected))*k/2
        error = (Q(seen)-Q(expected))*k
        assert -1 <= Q(expected)*k + ONE <= 1
        out[region][day] = int(n), error, half

    for r in DictReader(read('who-turns/sums.csv',
                        'd9067dc697391476a1b77ce8ec82d001d0d9b61348bc4a2e1010d1b7e5f35dcd')):
        if r['way']=='cycle':
            name = {'own':'Dominica','other':'other'}[r['whose_call']]
            add(name,r['day'],r['calls'],r['seen'],r['foretold'],int(r['days']))
    for r in DictReader(read('norway-call-turns/days.csv',
                        '7ac8b0f7a04d4b9af82940e828a472ed75005eb3a774a8eae82f20757267156d')):
        add('Norway',r['day'],r['calls'],r['seen'],r['foretold'])
    for line in read('who-turns-azores/score.txt',
                     '55c71061ae3c20a7b29e4199a8f67cef804221c90cca81b7c6fbe9a2d25867b5'):
        match = re.match(r'\s*(pm10_\d+)\s+(\d+) calls, seen ([+\-.\d]+), foretold ([+\-.\d]+)',line)
        if match:
            add('Azores',*match.groups())
    for key, counts in dict(Dominica=(10,17),Azores=(4,30),Norway=(15,29),other=(7,21)).items():
        assert (len(out[key]),sum(n for n,_,_ in out[key].values())) == counts
    return out


def gain(data, c, power):
    return mean(abs(x)**power - abs(x-c)**power for x in data)


def limit(data, p):
    """Supremum of improving offsets in (0,1]. A return of zero denotes empty support."""
    if p==2:
        return min(1,max(0,2*mean(data)))
    points = sorted({Q(0),Q(1),*(x for x in data if 0<x<1)})
    for a,b in zip(points,points[1:]):
        # Absolute gain has slope +1 left of each error, -1 to its right.
        slope = Q(2*sum(x>a for x in data),len(data))-1
        if slope < 0:
            intercept = Q(2,len(data))*sum(x for x in data if 0<x<=a)
            root = -intercept/slope
            if root<=b:
                return root
        elif not slope and not a:
            return 0
    return 1


def verify(data,p):
    threshold = limit(data,p)
    # Solve again numerically on the original losses.
    left,right = 0.,1.
    v = list(map(float,data))
    for _ in range(40):
        c = (left+right)/2
        if sum(abs(x)**p-abs(x-c)**p for x in v)>1.e-15:
            left = c
        else:
            right = c
    assert abs(float(threshold)-left)<1e-8
    if threshold:
        assert gain(data,threshold/2,p)>0
        if threshold<1:
            assert gain(data,threshold,p)==0
    return threshold


def display(*items):
    print(' '.join(f'{float(x):+.8f}' if isinstance(x,Q) else str(x) for x in items))


def evaluate(name, rows):
    print(name,'day calls error roundingRadius squaredGain absoluteGain')
    for date,(n,e,h) in rows.items():
        display(date,n,e,h, gain([e],ONE,2),gain([e],ONE,1))
    report = {}
    print('omitted days wins tied | nominal squared, absolute | worst, best squared | worst, best absolute | worst rounding limits squared, absolute')
    for omit in [None,*rows]:
        def errors(sign):
            return [e+sign*h for d,(_,e,h) in rows.items() if d!=omit]
        v = errors(0)
        limited = [verify(errors(-1),p) for p in [2,1]]
        report[omit] = min(limited)
        display(omit or 'none',len(v),sum(x>ONE/2 for x in v),v.count(ONE/2),
                *(gain(v,ONE,p) for p in (2,1)),
                *(gain(errors(s),ONE,p) for p in (2,1) for s in (-1,1)),*limited)
    bound = min(report.values())
    day = next(d for d in report if report[d]==bound)
    display(name,'mean',mean(e for _,e,_ in rows.values()),'upper boundaries for both losses',
            'full',report[None],'all deletions',bound,'binds',day)
    return report[None],bound


if __name__=='__main__':
    for p in (1,2):
        assert verify([Q(1,10)]*3,p)==Q(1,5)
    assert verify([Q(-1,5),Q(1,3)],1)==0
    result = {k:evaluate(k,rows) for k,rows in panels().items()}
    display('common full and robust suprema, primary only',
            *map(min, zip(*(v for k,v in result.items() if k!='other'))))
