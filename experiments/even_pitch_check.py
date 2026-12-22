"""Independent pitch calculation from T-1361 case locators, plus post-score bounds."""
from collections import Counter
import csv
from hashlib import sha256
from math import degrees, floor, isclose
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
pitch = {}
for line in Path(__file__).with_name('pair-range.sha256').read_text().splitlines():
    digest, name = line.split()
    if name.startswith('S01/'):
        continue
    path = root/Path(name).name
    assert sha256(path.read_bytes()).hexdigest() == digest
    if path.suffix == '.mat':
        m = loadmat(path, variable_names=['pitch', 'fs'], squeeze_me=True)
        assert m['fs'] == 10
        pitch['sw'+path.name[5:9]] = m['pitch']
    else:
        with path.open() as f:
            marks = dict(enumerate(csv.DictReader(f), 2))

with open(sys.argv[2]) as f:
    cases = list(csv.DictReader(f))
counts = Counter(r['day'] for r in cases)
assert len(counts) == 4


def rebuild(r, shift):
    a, b = (marks[int(r[k])] for k in ('a','b'))
    assert a['Focal'] == '1.0' and b['Focal'] == '0.0' and b['Tag'] == r['tag']
    gaps = [[float(m[f'ICI{k}']) for k in range(1,int(m['nClicks']))] for m in (a,b)]
    assert max(abs(u-v) for u,v in zip(*gaps, strict=True)) <= .002000000001
    first, second = gaps[1][:2]
    flag = max(first, second)*9 <= min(first, second)*11
    assert flag == int(r['flag'])
    i = floor(10*float(a['TsTo']))-10
    j = floor(10*(float(b['TsTo'])+sum(gaps[1])+1))+shift

    def avg(mark, k):
        return degrees(mean(map(float, pitch[mark['Tag']][k-9:k+1])))

    caller, hold = avg(a,i), avg(b,j)
    h = (5*hold-avg(b,j-40))/4
    y = avg(b,j+40)
    d = (caller-h)*flag
    if shift == 0:
        for key,value in zip(('history','cue','hold','target'), (h,h+d/5,hold,y)):
            assert isclose(value,float(r[key]),rel_tol=0,abs_tol=1e-9)
    weight = 1/(counts[r['day']]*(6 if r['day'] in ('15_090a','15_091a') else 3))
    return h,d,hold,y,weight


def score(records, fraction, clip=False):
    total = 0
    for h,d,b,y,w in records:
        v = b if fraction is None else h+fraction*d
        if clip:
            v = max(-90,min(90,v))
        total += w*abs(v-y)
    return total


for clip in (False, True):
    passed = 0
    for shift in range(-10,11):
        data = [rebuild(r,shift) for r in cases]
        base, update, hold = (score(data,f,clip) for f in (0,.2,None))
        passed += base-update >= .1 and update < hold
        print(clip, shift, round(base,6), round(update,6), round(hold,6))
        if shift == 0:
            # Between consecutive target or clipping crossings the loss is affine.
            knots = {0.,1.}
            for h,d,b,y,w in data:
                if d:
                    for z in ([y,-90,90] if clip else [y]):
                        if 0 < (z-h)/d < 1:
                            knots.add((z-h)/d)
            print('minimum and fraction', min((score(data,f,clip),f) for f in knots))
            if not clip:
                print('outside',sum(abs(h)>90 for h,*_ in data))
                for r, (h,d,b,y,w) in zip(cases,data):
                    r['change'] = abs(h+d/5-y)-abs(h-y)
                for choose in (min,max):
                    print(choose(cases,key=lambda r:r['change']))
    print('passes',clip,passed)
