"""Compare local limits with a single frozen residual ceiling."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import runpy
from statistics import median
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
code = here/'stereo_caller_label.py'
assert sha256(code.read_bytes()).hexdigest()=='6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e'
m = runpy.run_path(str(code))
m['verify'](root)
fs = m['FS']
rows = m['load_rows'](root/m['S19A_NAME'])
clips = dict(m['join_clips'](rows))
times = {(c['line'],k+1):t for c in rows for k,t in enumerate(c['t'])}
isolated = {}
m['measure'](rows,root/'S07',Counter(),isolated)
sos = butter(4,[2000,45000],fs=fs,btype='bandpass',output='sos')


from itertools import product
from collections import defaultdict


def write(key,records):
    with (here/f'id-bandnull-frozen-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
        out.writeheader()
        out.writerows(records)


def strongest(y,k):
    return k-240+int(np.argmax(abs(y[k-240:k+241]).sum(axis=1)))


def measure(x,y,p,floor):
    d,ncc,edge = m['delay_m1'](y[p-60:p+60])
    if edge or ncc<m['NCC_MIN'] or abs(x[p-60:p+61]).max()>=.999:
        return None
    if not (abs(y[p-3:p+4]).max(axis=0)>10*floor).all():
        return None
    return d


def extract(i):
    c = clips[i]
    x,rate = sf.read(root/f'S07/{i}.wav',always_2d=True)
    assert rate==fs
    y = sosfiltfilt(sos,x,axis=0)
    floor = np.median(abs(y),axis=0)
    pulses = []
    for rank,t in enumerate(c['t'],1):
        if any(abs(u-t)<.003 for (line,_),u in times.items() if line!=c['line']):
            continue
        p = strongest(y,round((t-c['start']+.5)*fs))
        d = measure(x,y,p,floor)
        if d is None:
            continue
        amp = np.linalg.norm(y[p-60:p+60])
        pulses.append(dict(rank=rank,pos=p,delay=d,amp=amp,raw=x[p-540:p+541],
                           band=y[p-540:p+541],floor=floor))
    assert [r['delay'] for r in pulses]==isolated[c['line']]
    return pulses


def decide(w,o,a,b,db,shift):
    # Floating sum on a common axis from -420 through +420.
    scale = w['amp']/o['amp']*10**(db/20)
    keep = slice(120-shift,961-shift)
    x = w['raw'][120:961]+scale*o['raw'][keep]
    y = w['band'][120:961]+scale*o['band'][keep]
    floor = np.hypot(w['floor'],scale*o['floor'])
    factor = min(1.,.99/abs(x).max())
    p = strongest(y,420)
    if p!=strongest(y,420+shift):
        return '-', 'peak'
    d = measure(factor*x,factor*y,p,factor*floor)
    if d is None:
        return '-', 'quality'
    return classify(d,a,b)[0],residual(y,p,d)


def classify(d,a,b):
    if abs(d-a)<=2 and abs(d-b)>4:
        return 'W','issued'
    if abs(d-b)<=2 and abs(d-a)>4:
        return 'O','issued'
    return '-','distance'


def residual(signal,p,delay):
    offsets = np.arange(-16,17)
    kernel = np.hanning(33)*np.sinc(offsets-delay*fs/1e6)
    kernel /= kernel.sum()
    a = signal[p-160:p+160,0]
    b = np.correlate(signal[p-176:p+176,1],kernel,mode='valid')
    assert len(b)==len(a)==320
    gain = (a[100:220]@b[100:220])/(b[100:220]@b[100:220])
    error = a-gain*b
    return float((error@error)/(a@a))



from statistics import mean


def frozen(name,digest):
    path = here/f'id-bandnull-{name}.csv'
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


training = frozen('residual-solos','264223e61f75a38d53ed28867348813b9361ab4987dddc36cd172eadcbae4c88')
scores = {(side,r['rank']):residual(r['band'],540,r['delay'])
          for side,i in [('W',1360),('O',1381)] for r in extract(i)}
assert len(scores)==14
assert all(abs(scores[r['expected'],int(r['rank'])]-float(r['score']))<1e-12 for r in training)
ceiling = max(scores.values())
print('Frozen ceiling',ceiling)
selection = frozen('transfer-selected','a12a393b7c7a08de2eb8f5a460fff1c709c793edd8e119d8f8b9f1ad0c116d39')
original = frozen('transfer-pairs','acc2c4451ddc55c6514b733ddd040f4e68b248a554247ada5417b78dc70af166')
picked = [(int(r['w']),int(r['o'])) for r in selection]
episode = {int(r['w']):int(r['episode']) for r in selection}
assert len({r[c] for r in selection for c in ('wc','oc')})==90
donors = {k:extract(k) for edge in picked for k in edge}
assert {clips[k]['rec'] for k in donors}.isdisjoint({clips[k]['rec'] for k in [1360,1381]})
stats = defaultdict(Counter)
limits = Counter()
for i,j in picked:
    ws,os = donors[i],donors[j]
    for r in ws+os:
        r['score'] = residual(r['band'],540,r['delay'])
    supported = 0
    for w,o in product(ws,os):
        train = [r for r in ws+os if r is not w and r is not o]
        a = median(r['delay'] for r in ws if r is not w)
        b = median(r['delay'] for r in os if r is not o)
        if abs(a-b)<=4:
            continue
        supported += 1
        limit = max(r['score'] for r in train)
        limits['tighter' if ceiling<limit else 'looser' if ceiling>limit else 'equal']+=1
        solos = Counter()
        for expected,r in [('W',w),('O',o)]:
            p = strongest(r['band'],540)
            d = measure(r['raw'],r['band'],p,r['floor'])
            before = classify(d,a,b)[0] if d is not None else '-'
            score = residual(r['band'],p,d) if d is not None else None
            fixed = before if before!='-' and score<=ceiling else '-'
            after = before if before!='-' and score<=limit else '-'
            for key,answer in [('old',before),('local',after),('fixed',fixed)]:
                solos[key+'_solo_'+('hit' if answer==expected else 'hold' if answer=='-' else 'wrong')]+=1
        panels = ['all','both'] if solos['old_solo_hit']==2 else ['all']
        for panel in panels:
            stats[panel,i,j,'all','all'].update(solos)
        for db,shift in product((-12,-6,0,6,12),(-120,-60,0,60,120)):
            before,score = decide(w,o,a,b,db,shift)
            fixed = before if before!='-' and score<=ceiling else '-'
            after = before if before!='-' and score<=limit else '-'
            for panel in panels:
                for lev,dt in [('all','all'),(db,'all'),('all',shift),(db,shift)]:
                    entry = stats[panel,i,j,lev,dt]
                    entry['n']+=1
                    for key,answer in [('old',before),('local',after),('fixed',fixed)]:
                        entry[key+'_'+('hold' if answer=='-' else answer)]+=1
    assert supported==int(next(r for r in selection if int(r['w'])==i)['supported'])
print(limits)
fields = ['n']+[p+'_'+q for p in ['old','local','fixed'] for q in
                ['W','O','hold','solo_hit','solo_wrong','solo_hold']]


def collect(counters,full=True):
    c = sum(counters,Counter())
    return {f:c[f] for f in fields if full or 'solo' not in f}


def record(c):
    sole = c['old_solo_hit']
    mix = c['old_W']+c['old_O']
    if not sole or not mix:
        return None
    return tuple(rate for k in ('local','fixed') for rate in
                 (1-c[k+'_solo_hit']/sole,1-(c[k+'_W']+c[k+'_O'])/mix))


details,grid,summaries = [],[],[]
for panel in ('all','both'):
    groups = defaultdict(list)
    for i,j in picked:
        c = stats[panel,i,j,'all','all']
        rates = record(c)
        details.append(dict(panel=panel,w=i,o=j,episode=episode[i],**collect([c]),
                            local_solo_loss=rates[0] if rates else '',local_mix_loss=rates[1] if rates else '',
                            fixed_solo_loss=rates[2] if rates else '',fixed_mix_loss=rates[3] if rates else ''))
        groups[episode[i]].append(c)
    for lev,dt in product(['all',-12,-6,0,6,12],['all',-120,-60,0,60,120]):
        grid.append(dict(panel=panel,db=lev,shift=dt,
                         **collect([stats[panel,i,j,lev,dt] for i,j in picked],False)))
    for mode,key in [('all','')]+list(product(('episode','omit'),sorted(groups))):
        g = [v for k,v in groups.items() if mode=='all' or (mode=='episode')==(key==k)]
        if not g:
            continue
        cells = [c for group in g for c in group]
        rates = [[record(c) for c in group if record(c)] for group in g]
        active = [r for r in rates if r]
        loss = [mean(mean(t[col] for t in r) for r in active) for col in range(4)] if active else ['']*4
        summaries.append(dict(panel=panel,mode=mode,key=key,episodes=len(active),
                              pairs=sum(map(len,active)),**collect(cells),
                              local_solo_loss=loss[0],local_mix_loss=loss[1],
                              fixed_solo_loss=loss[2],fixed_mix_loss=loss[3]))
for row,prev in zip(details,original,strict=True):
    for k in ('panel','w','o','episode',*fields):
        if not k.startswith('fixed'):
            assert str(row[k])==prev[k.replace('local_', 'new_')]
write('pairs',details)
write('grid',grid)
write('summary',summaries)
