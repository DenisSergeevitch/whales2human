"""Reconstruct covered cells from crop endpoints and iteratively mask peaks."""
import csv
from hashlib import sha256
from collections import defaultdict
from itertools import accumulate
from math import log
from pathlib import Path
import sys
import numpy as np
from scipy import signal
import soundfile as sf

root = Path(sys.argv[1])
here = Path(__file__).parent
rate = 120000


def rows(p):
    with p.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


source = root/'S19A/dswp-2014-2016-retagged-maor-2025.csv'
if sha256(source.read_bytes()).hexdigest()!='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError(source)
for line in (here/'stereo-caller-label.sha256').read_text().splitlines():
    digest,name = line.split(maxsplit=1)
    if sha256((root/name).read_bytes()).hexdigest()!=digest:
        raise ValueError(name)
sheet = rows(source)
marks = defaultdict(list)
rec = defaultdict(list)
for i,r in enumerate(sheet):
    if r['Tag']!='sw061b':
        continue
    a = float(r['TsTo'])
    if i<218:
        rec[r['REC']].append((int(float(r['Whale'] or 0)),i,a))
    increments = []
    for j in range(1,min(41,int(float(r['nClicks'])))):
        delta = float(r['ICI'+str(j)] or 0)
        if delta<=0:
            break
        increments.append(delta)
    for t in accumulate(increments,initial=a):
        s,p = divmod(round(rate*t),rate)
        marks[s].append(p)

covers = defaultdict(list)
times = [v for group in rec.values() for _,_,v in sorted(group)]
for j,t in zip(sorted(set(range(1204,1423))-{1390}),times,strict=True):
    start = round(rate*(t-.5))
    stop = start+sf.info(root/'S07'/f'{j}.wav').frames
    for s in range(-(-(start+2400)//rate),(stop-2400)//rate):
        covers[s].append((j,s*rate-start))
support = rows(here/'id-taggrid-support.csv')
assert sorted(covers)==[int(r['second']) for r in support]
expected = set()
for r in support:
    s = int(r['second'])
    assert min(covers[s])[0]==int(r['clip'])
    assert len(covers[s])==int(r['copies'])
    assert {'targets','start'}.isdisjoint(r)
    assert len(marks[s])==int(r['entries'])
    assert int(r['eligible'])==int(1<=len(marks[s])<=12)
    if 1<=len(marks[s])<=12:
        expected.update([(s,1),(s,2)])

filt = signal.butter(4,[.05,1/3],btype='bandpass',output='sos')
for r in rows(here/'id-taggrid-decisions.csv'):
    s,c = int(r['second']),int(r['channel'])
    expected.remove((s,c))
    assert {'targets','start'}.isdisjoint(r)
    assert len(marks[s])==int(r['entries'])
    j,a = min(covers[s])
    x = sf.read(root/'S07'/f'{j}.wav')[0][a-2400:a+122400,c-1]
    z = abs(signal.sosfiltfilt(filt,x))
    pos = signal.find_peaks(z)[0]
    pos = pos[(pos>=2400)&(pos<122400)]
    picks,heights = [],[]
    for _ in range(13):
        b = pos[np.argmax(z[pos])]
        picks.append(b-2400)
        heights.append(z[b])
        pos = pos[abs(pos-b)>1200]
    assert picks==list(map(int,r['picks'].split()))
    np.testing.assert_allclose(heights,list(map(float,r['heights'].split())),rtol=1e-10)
    k = max(range(1,13),key=lambda n:log(heights[n-1])-log(heights[n]))
    for key,n in [('mode',1),('median',3),('gap',k)]:
        exact = n==len(marks[s])
        full = exact and max(abs(i-j) for i,j in zip(sorted(marks[s]),sorted(picks[:n])))<=240
        assert [n,int(exact),int(full)]==[int(r[key+t]) for t in ('','_exact','_full')]
assert not expected
print('Verified coverage, worksheet offsets, 13 peaks per channel, counts and full hits.')
