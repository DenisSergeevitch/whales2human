"""Independent integer transfer for T-4890. No ray fit, waveform or imported project code."""
import csv
import io
import json
from pathlib import Path
import sys
import hashlib
from fractions import Fraction as F
from itertools import product

# Read only public summaries, including the original sample gaps.
DIGESTS = {
    'angles.csv': '848aba6e00eec2dc87b0f1e911ed71164042eb9235cbc21e84a4dc7b474f5c43',
    'expected.json': '47a9167ad91368537f7b4904a354f0c31f4b760fb232c39bbbd8a488cd1565c2',
    'exclusions.csv': 'b609ab691b0d6f96c16f5edb25ab46d9c3214858d4e82b09c3506bc69d57b042',
}


def read(name):
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'two-clocks'
    raw = (folder / name).read_bytes().replace(bytes([13,10]), bytes([10]))
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError(name)
    return raw.decode()


if not __debug__:
    raise RuntimeError('Keep assertions enabled')
report = json.loads(read('expected.json'))
old_floors = report['layers']['close']['floors']
assert report['layers']['close']['counts']['late25'] == 0
assert [report['panels']['close'][k] for k in ('initial','eligible','same')] == [24,8,5]
assert report['layers']['close']['eligible']==5 and len(old_floors)==2
ticks = {(r['case'], r['view'], r['station']):int(r['gap_ticks'])
         for r in csv.DictReader(io.StringIO(read('angles.csv')))}
rows = [r for r in csv.DictReader(io.StringIO(read('exclusions.csv')))
        if r['group']=='close' and r['case'] in old_floors]

# Work in lengths scaled by 16,000 and times in 16 ticks per ms.
U, V = 1450, 20
D, E, RATE, T = 25*16, 64, 16000, 16
# The old positive coefficient can be at most 27/29 of the new coefficient.
# Given that one station witnesses an old floor, lower-bound its new length.
def transfer(signed, old):
    costs = [U*(s+E)+20*RATE for s in signed]
    spare = [max(0, (U+V)*T*old+c) for c in costs]
    # Min over the undisclosed witness, max over stations, retain triangle elsewhere.
    n = min(max((29*spare[i] if i==j else 0)-27*(costs[i]+U*D)
                for i in range(2)) for j in range(2))
    return n

def show(row):
    key = row['case']
    gaps = tuple(ticks[key,'rays',s] for s in ('384','705'))
    assert gaps==tuple(ticks[key,'second',s] for s in ('384','705'))
    assert gaps==tuple(T*F(row['gap'+s+'_ms']) for s in ('384','705'))
    assert row['possible_hum_file']=='1'
    old = old_floors[key]
    print(row['date'], 'old', old, 'gaps in samples', gaps)
    for label,radius,gate in (('original',0,0),('repick, radius only',64,0),
                              ('repick, eligibility',64,64)):
        pairs=[(gaps[0]+a,gaps[1]+b) for a,b in product(range(-radius,radius+1),repeat=2)
               if min(gaps[0]+a,gaps[1]+b)>gate]
        bounds = [F(min(transfer(tuple(sign*g for g in v),old) for v in pairs),
                    27*T*(U+V)) for sign in (1,-1)]
        print(label,len(pairs),'directed ms',*bounds,*(f'{float(t):.7f}' for t in bounds),
              'pass',min(bounds)>15)
    return min(bounds)>15

assert sum(show(r) for r in rows)==1
