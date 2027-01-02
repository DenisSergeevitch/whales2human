"""Recount via repeated argmax, scalar assignment and separate list lengths."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import runpy
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


audit = runpy.run_path(str(here/'id_roleloss.py'))
helper = Path(sys.argv[3]) if len(sys.argv)>3 else here/'id_rolecoverage_support.py'
local,origins = audit['local_marks'](root,helper)
tag = audit['read'](Path(sys.argv[2]),audit['TAG_HASH'])
contested = defaultdict(dict)

marks = defaultdict(list)
for r in read(here/'id-roleloss-marks.csv'):
    marks[r['second'],r['channel']].append(r)
cells = {(r['second'],r['channel'],r['depth']):r for r in read(here/'id-roleloss-cells.csv')}
sos = butter(4,[.05,1/3],btype='bandpass',output='sos')
for (s,c),rows in marks.items():
    ref = tag[s,c]
    a = int(s)*120000-origins[int(ref['clip'])]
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
    seq = local[int(s)]
    assert len(seq)==len(rows)==int(ref['entries'])
    assert [int(r['index']) for r in rows]==list(range(len(seq)))
    t,lines,flags = zip(*seq)
    for r,flag in zip(rows,flags):
        r['role'] = str(flag)  # In memory only.
        r['omit'] = False
    credits = {}
    near = set()
    for rank,p in enumerate(selected,1):
        choices = sorted((abs(v-p),i) for i,v in enumerate(t) if abs(v-p)<=240)
        near.update(i for d,i in choices)
        if choices:
            assert len(choices)==1 or choices[0][0]<choices[1][0]
            winner = choices[0][1]
            credits[winner]=rank
            for _,loser in choices[1:]:
                gap = abs(t[loser]-t[winner])
                nearest = min(abs(t[loser]-v) for j,v in enumerate(t) if j!=loser)
                contested[c,flags[loser]][s,loser] = (gap,nearest)
                rows[loser]['omit'] = flags[loser]==0 and s=='3934' and gap<=3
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
                assert selected.index(blocker)+1==int(r['block_rank'])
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

# Review sensitivity. Preserve winners and the frozen cutoff. Export aggregates only.
results = []
for role in (0,1):
    assert contested['1',role].keys()==contested['2',role].keys()
    for c in ('1','2'):
        sub = [r for (s,ch),rs in marks.items() if ch==c for r in rs if int(r['role'])==role]
        assert len(contested[c,role])==sum(float(r['competition']) for r in sub)
        for omit in ['none', *sorted({r['cluster'] for r in sub})]:
            before = [r for r in sub if r['cluster']!=omit]
            losses = {(r['second'],int(r['index'])) for r in before if float(r['competition'])}
            gaps = [contested[c,role][k] for k in losses]
            remain = [r for r in before if not r['omit'] and not float(r['initial'])]
            next13,later = [sum(int(float(r[k])) for r in remain) for k in ('to13','later')]
            results.append(dict(channel=c,flag_group=role,omit_cluster=omit,
                                losses=len(losses),seconds=len({s for s,i in losses}),
                                winner_le3=sum(a<=3 for a,b in gaps),winner_le9=sum(a<=9 for a,b in gaps),
                                nearest_le3=sum(b<=3 for a,b in gaps),nearest_le9=sum(b<=9 for a,b in gaps),
                                removed=sum(r['omit'] for r in before),misses=len(remain),
                                through13=next13,later=later,residual=len(remain)-next13-later))
audit['write']('duplicates',results)
