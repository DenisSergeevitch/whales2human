"""Rebuild T-777 signed transitions directly and aggregate the private predictions."""
from collections import defaultdict
from decimal import Decimal
from math import copysign, sin
from pathlib import Path
import csv
import statistics
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
truth, n = defaultdict(dict), 0
with open(sys.argv[2]) as stream:
    for row in csv.reader(stream,delimiter='\t'):
        truth[row[2]][n] = row
        n += 1


def sign(v):
    return int(copysign(1,v)) if v else 0


means = defaultdict(list)
for day, cases in truth.items():
    mat, = (root/'S06').glob('sw??_'+day+'prh10.mat')
    data = loadmat(mat, squeeze_me=True, variable_names=['pitch','p'])
    z = data['p']
    local = defaultdict(list)
    for line in cases.values():
        mode, case, _, q, observed, *forecasts = line
        t = int(Decimal(q)*10)+1
        signed = count = changed = 0
        for k in range(t,t+50,10):
            head = sign(sin(data['pitch'][k]))
            now = sign(z[k]-z[k+10])
            later = sign(z[k+10]-z[k+20])
            if now != later:
                changed += 1
                if head == later:
                    signed += 1
                    count += 1
                elif head == now:
                    signed -= 1
        y = {'one-way': count, 'net': signed, 'unsigned': changed}[mode]/5
        assert abs(float(observed)-y) < 1e-12
        local[mode,case].append([abs(float(p)-y) for p in forecasts])
    for label, group in local.items():
        means[label].append([statistics.mean(col) for col in zip(*group)])
for label, rows in means.items():
    actual = [round(statistics.mean(col),9) for col in zip(*rows)]
    print(*label,*actual)
    if label == ('net','full'):
        assert actual == [.036663159,.036782821,.036777008,.021191563]
assert n==2602
print('Targets and scores checked',n)
