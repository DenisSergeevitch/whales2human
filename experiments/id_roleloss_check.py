"""Recount via repeated argmax, scalar assignment and separate list lengths."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


tag = {(r['second'],r['channel']):r for r in read(Path(sys.argv[2]))}
marks = defaultdict(list)
for r in read(here/'id-roleloss-marks.csv'):
    marks[r['second'],r['channel']].append(r)
cells = {(r['second'],r['channel'],r['depth']):r for r in read(here/'id-roleloss-cells.csv')}
sos = butter(4,[.05,1/3],btype='bandpass',output='sos')
for (s,c),rows in marks.items():
    ref = tag[s,c]
    a = int(ref['start'])
    x = sf.read(root/'S07'/(ref['clip']+'.wav'))[0][a-2400:a+122400,int(c)-1]
    y = abs(sosfiltfilt(sos,x))
    pos = find_peaks(y)[0]
    pos = pos[(pos>=2400)&(pos<122400)]
    selected = []
    left = pos.copy()
    while len(left):
        p = left[np.argmax(y[left])]
        selected.append(int(p)-2400)
        left = left[abs(left-p)>1200]
    t = [int(r['offset']) for r in rows]
    flags = [int(r['role']) for r in rows]
    assert t==list(map(int,ref['targets'].split()))
    credits = {}
    near = set()
    for rank,p in enumerate(selected,1):
        choices = sorted((abs(v-p),i) for i,v in enumerate(t) if abs(v-p)<=240)
        near.update(i for d,i in choices)
        if choices:
            assert len(choices)==1 or choices[0][0]<choices[1][0]
            credits[choices[0][1]]=rank
    for i,r in enumerate(rows):
        if i in credits:
            rank = credits[i]
            key = 'initial' if rank<=int(ref['gap']) else 'to13' if rank<=13 else 'later'
        elif i in near:
            key = 'competition'
        else:
            raw = pos[abs(pos-2400-t[i])<=240]
            key = 'suppression' if len(raw) else 'empty'
            if len(raw):
                best = raw[np.argmax(y[raw])]-2400
                blocker = next(q for q in selected if abs(q-best)<=1200)
                assert blocker==int(r['block_peak'])
        assert float(r[key])==1
    for depth,k in [('gap',int(ref['gap'])),('pool',13),('full',len(selected))]:
        cell = cells[s,c,depth]
        assert int(cell['picks'])==k
        for role in [0,1]:
            matched = sum(rank<=k and flags[i]==role for i,rank in credits.items())
            assert matched==float(cell[f'hit{role}'])
for c in ['1','2']:
    sub = [r for (s,ch),rs in marks.items() if ch==c for r in rs if r['role']=='0']
    for omit in sorted({r['cluster'] for r in sub}):
        rows = [r for r in sub if r['cluster']!=omit]
        recovered = sum(float(r['to13'])+float(r['later']) for r in rows)
        residual = sum(1-float(r['initial']) for r in rows)-recovered
        print('channel',c,'omit',omit,'recovered',int(recovered),'residual',int(residual))
print('Checked',len(marks),'lists and',len(cells),'prefixes.')
