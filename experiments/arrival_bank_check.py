"""Scalar replay of T-912 window flags on the selected source rows."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from math import degrees, isfinite, remainder, tau, ceil
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
with (root/'S01/sperm-whale-dialogues.csv').open(encoding='utf-8-sig') as f:
    early = dict(enumerate(csv.DictReader(f), 2))
with (root/'dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig') as f:
    later = dict(enumerate(csv.DictReader(f), 2))


def assess(start, end):
    if start < 0 or end+50 >= limit:
        return 'coverage'
    run = 0
    hit = 0
    unstable = False
    for k in range(start, end+51):
        if not isfinite(bank[k]) or not abs(degrees(pitch[k])) < 60:
            return 'quality'
        diff = degrees(remainder(bank[k]-bank[start], tau))
        if k <= end:
            unstable |= abs(diff)>5
        elif not hit:
            if diff>=10:
                run = max(run,0)+1
            elif diff<=-10:
                run = min(run,0)-1
            else:
                run = 0
            if abs(run)==3:
                hit = k-end-2
    return 'prior' if unstable else str(hit)


trials = defaultdict(list)
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith('case '):
        _, tag, num, _, _, a, b = line.split()
        trials[tag].append((int(num),a,b))
assert set(trials) == {'106a','114b','061b','085a','103a'}
gains = []
for tag, cases in trials.items():
    file, = (root/'S06').glob('*_'+tag+'prh10.mat')
    raw = loadmat(file, squeeze_me=True, variable_names=['roll','pitch'])
    bank, pitch = raw['roll'], raw['pitch']
    limit = min(len(bank),dict(zip(['106a','114b','061b','085a'],
                                   [306250,233600,268000,342300])).get(tag,len(bank)))
    n = Counter()
    after, control = {}, {}
    for num, a, b in cases:
        r = (later if tag=='103a' else early)[num]
        first = Decimal(r['TsTo'])
        third = first+Decimal(r['ICI1'])+Decimal(r['ICI2'])
        i, j = int(10*first)-20, ceil(10*third)
        assert (assess(i,j),assess(i-150,j-150)) == (a,b), (tag,num)
        if a.isdigit() and b.isdigit():
            if int(a):
                after[j+int(a)] = num
            if int(b):
                control[j-150+int(b)] = num
            n['pairs'] += 1
            n['after'] += int(a)>0
            n['earlier'] += int(b)>0
    for k in sorted(after.keys() & control.keys()):
        print('shared onset sample', tag, k, after[k], control[k])
    print(tag, len(cases), n)
    if n['pairs']:
        gains.append((n['after']-n['earlier'])/n['pairs'])
print('mean difference', mean(gains))

# Read by deployment sample, with a pre-click buffer. Separate from bank scoring.
pressure = loadmat(root/'S06/sw15_061bprh10.mat', squeeze_me=True, variable_names=['p'])['p']
for line in [206,207,211,213,215]:
    r = early[line]
    end = int((Decimal(r['TsTo'])-Decimal('.3'))*10)
    print('already rising?', line, pressure[end-20]-pressure[end])
