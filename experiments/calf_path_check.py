"""Independent scalar replay of T-1136 from paired S01 line locators."""
import csv
from decimal import Decimal as D
from pathlib import Path
from statistics import median
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
with (root/'sperm-whale-dialogues.csv').open(encoding='utf-8-sig') as f:
    rows = dict(enumerate(csv.DictReader(f),2))


def trace(name, hz):
    p = loadmat(root/name, squeeze_me=True, variable_names=['p'])['p']
    def read(time):
        i = int(time*hz)
        return float(median(p[i-4:i+1]))
    return read


def times(line):
    r = rows[line]
    t = D(r['TsTo'])-(D('7446.3355') if r['REC'].startswith('sw133a') else 0)
    return [t+sum(D(r[f'ICI{i}']) for i in range(1,k+1)) for k in range(4)]


def score(t, d):
    half = (b(t-6)-b(t-2))/8
    if half < .15:
        return 'slow'
    if any(b(u-1)-b(u)<half for u in (t-1,t,d)):
        return 'prior'
    below = [b(d+k)-b(d+k+1)<half for k in range(4)]
    return 'brake' if any(x and y for x,y in zip(below,below[1:])) else 'no'


a = trace('sw16_133aprh10.mat',10)
b = trace('sw16_133bprh13.mat',D('12.5'))
points = []
for i,j in zip(range(3594,3604), [3657,3658,3659,*range(3793,3800)], strict=True):
    first,*_,last = times(j)
    print(j,*(score(first-k,last-k) for k in (0,15,30)))
    for x,y in zip(times(i),times(j)):
        points.append((float(x),1500*float(y-x),max(0,abs(a(x)-b(y))-20)))

# For fixed drift the largest possible clock intercept is the smallest
# offset left after subtracting the required vertical travel. A minimum
# occurs at an endpoint or an intersection of two upper or lower lines.
def limit(slope):
    return max(d-slope*t for t,d,g in points)-min(d-slope*t-g for t,d,g in points)


slopes = {-0.15,0.15}
for t,d,g in points:
    for u,e,h in points:
        if t!=u:
            slopes.update([(d-e)/(t-u),(d-g-e+h)/(t-u)])
print('metres',limit(0),min(limit(s) for s in slopes if abs(s)<=.15))
