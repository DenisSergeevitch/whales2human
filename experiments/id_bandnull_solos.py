"""Unique click support and episode-conditioned offline selection."""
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
    with (here/f'id-bandnull-solos-{key}.csv').open('w',newline='') as f:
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
from fractions import Fraction as F

ledger, slots, unique = [], [], []
reference = frozen('frozen-pairs','a66e3ba2fdd4c6c6f77edef9d3fdf593a67a7fb93d39647e5d413b1a9feaa3fd')
for (i,j),prev in zip(picked,[r for r in reference if r['panel']=='all'],strict=True):
    assert i==int(prev['w']) and j==int(prev['o'])
    group = []
    for c,other in [(i,j),(j,i)]:
        assert len({r['pos'] for r in donors[c]})==len(donors[c])
        peaks = set()
        for r in donors[c]:
            p = strongest(r['band'],540)
            assert r['pos']+p-540 not in peaks
            peaks.add(r['pos']+p-540)
            d = measure(r['raw'],r['band'],p,r['floor'])
            assert d is not None
            _,quality,_ = m['delay_m1'](r['band'][p-60:p+60])
            score = residual(r['band'],p,d)
            cases = []
            for t in donors[other]:
                hold = [u for u in (r,t)]
                a,b = [median(v['delay'] for v in donors[k] if all(v is not z for z in hold))
                       for k in (i,j)]
                if abs(a-b)<=4:
                    continue
                offer = classify(d,a,b)[0]
                pred = {'W':i,'O':j,'-':0}[offer]
                distance = min(abs(a-d),abs(b-d))
                ticks = round(distance*fs*64/1e6)
                assert abs(distance-ticks*1e6/(fs*64))<1e-10
                cases.append(dict(episode=episode[i],clip=c,rank=r['rank'],other=other,
                                  excluded=t['rank'],pred=pred,fixed=pred if score<=ceiling else 0,
                                  distance=ticks,distance_float=distance,ncc=quality))
            if cases:
                unique.append(min(cases,key=lambda s:s['excluded']))
            group.extend(cases)
            record = dict(episode=episode[i],clip=c,rank=r['rank'],other=other,
                          options=len(donors[other]),supported=len(cases),ncc=quality,residual=score)
            for key in ('pred','fixed'):
                outcomes = Counter(s[key] for s in cases)
                record.update({key+'_hits':outcomes[c],key+'_wrong':outcomes[other],
                               key+'_hold':outcomes[0],key+'_states':len(outcomes)})
            ledger.append(record)
    for k,ref in [('pred','old'),('fixed','fixed')]:
        for label,check in [('hit',lambda s:s[k]==s['clip']),('wrong',lambda s:s[k]==s['other']),
                            ('hold',lambda s:s[k]==0)]:
            assert sum(map(check,group))==int(prev[ref+'_solo_'+label])
    slots.extend(group)
write('clicks',ledger)
write('folds',slots)

support,quota = [],[]
for panel,pool in [('slots',slots),('unique',unique)]:
    weights = {}
    for e in sorted(set(episode.values())):
        block = [s for s in pool if s['episode']==e and s['pred']]
        k = sum(bool(s['fixed']) for s in block)
        for s in block:
            weights[id(s)] = dict(fixed=F(int(bool(s['fixed']))),random=F(k,len(block)))
        for key in ('distance','distance_float','ncc'):
            sign = -1 if key=='ncc' else 1
            cut = sorted(sign*s[key] for s in block)[k-1] if k else -np.inf
            ties = sum(sign*s[key]==cut for s in block)
            share = F(k-sum(sign*s[key]<cut for s in block),ties or 1)
            for s in block:
                val = sign*s[key]
                weights[id(s)][key] = share if val==cut else F(int(val<cut))
    for mode,e in [('all',0)]+list(product(('episode','omit'),sorted(set(episode.values())))):
        rows = [s for s in pool if mode=='all' or (mode=='episode')==(s['episode']==e)]
        issued = [s for s in rows if s['pred']]
        bad = [s for s in issued if s['pred']!=s['clip']]
        support.append(dict(panel=panel,mode=mode,key=e,n=len(rows),issued=len(issued),errors=len(bad),
                            wrong_clicks=len({(s['clip'],s['rank']) for s in bad}),
                            wrong_rows=len({s['clip'] for s in bad}),
                            wrong_pairs=len({tuple(sorted((s['clip'],s['other']))) for s in bad}),
                            wrong_episodes=len({s['episode'] for s in bad})))
        k = sum(bool(s['fixed']) for s in issued)
        for rule in ('fixed','distance','distance_float','ncc','random'):
            ws = [weights[id(s)][rule] for s in issued]
            assert sum(ws)==k
            err = sum(weights[id(s)][rule] for s in bad)
            quota.append(dict(panel=panel,mode=mode,key=e,rule=rule,n=len(rows),issued=len(issued),
                              kept=k,partial=sum(0<v<1 for v in ws),hits=k-err,errors=err,
                              expected_errors=float(err)))
write('support',support)
write('quota',quota)
