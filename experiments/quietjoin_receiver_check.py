"""Check paired receiver result with exact rational times and rotations."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise, accumulate
from pathlib import Path
from statistics import mean
import sys

def time(row):
    r = retag[int(row)]
    return list(accumulate([F(r['TsTo'])]+[F(r[f'ICI{i}']) for i in range(1,int(r['nClicks']))]))


def rotate(v):
    gaps = [b-a for a,b in pairwise(v)]
    for i in range(len(gaps)):
        yield list(accumulate(gaps[i:]+gaps[:i],initial=v[0]))


def score(x,y):
    options = [1000*max(b-a for a,b in pairwise(sorted(u+v))) for u in rotate(x) for v in rotate(y)]
    return options[0],mean(options),max(x[0],y[0])<min(x[-1],y[-1])


def numbers(s):
    return round(float(s[0]),9),round(float(s[1]),9),s[2], 'win' if s[0]<s[1] else 'tie' if s[0]==s[1] else 'loss'


if __name__=='__main__':
    path = Path(sys.argv[1])
    assert sha256(path.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    with path.open() as f:
        retag = dict(enumerate(csv.DictReader(f),2))
    with open(sys.argv[2]) as f:
        paired = [r for r in csv.DictReader(f,delimiter='\t') if F(r['phase'])==0 and r['paired']]
    assert len(paired)==6
    va,vb=[],[]
    for r in paired:
        ap,bp=[r['focal'],r['other']],r['paired'].split('/')
        left=F(r['left'])
        aa,bb,ordinals=[],[],[]
        for ar,br in zip(ap,bp):
            x,y=time(ar),time(br)
            assert len(x)==len(y)
            assert all(abs((b-a)-(d-c))<F('0.001') for (a,b),(c,d) in zip(pairwise(x),pairwise(y)))
            indices=[k for k,t in enumerate(x) if left<=t<left+2]
            ordinals.append([k+1 for k in indices])
            aa.append([x[k] for k in indices])
            bb.append([y[k] for k in indices])
        a,b=score(*aa),score(*bb)
        va.append(a)
        vb.append(b)
        assert abs(a[0]-F(r['obs_ms']))<F('1e-8') and abs(a[1]-F(r['exp_ms']))<F('1e-8')
        print('/'.join(ap),'/'.join(bp),ordinals,numbers(a),numbers(b))
    for v in [va,vb]:
        print('mean six',float(mean(x[0] for x in v)),float(mean(x[1] for x in v)),
              'overlap',float(mean(x[0] for x in v if x[2])),float(mean(x[1] for x in v if x[2])))
