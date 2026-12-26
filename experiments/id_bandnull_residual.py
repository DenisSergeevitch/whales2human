"""Apply a held-out single-pulse residual limit to the frozen sums."""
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
    with (here/f'id-bandnull-residual-{key}.csv').open('w',newline='') as f:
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


def frozen(key,digest):
    path = here/f'id-bandnull-mix-{key}.csv'
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


prior = {(int(r['w_rank']),int(r['o_rank'])):r for r in frozen('solo',
    '4a1b341f2e630ce728cf1bf1cb1a6cef67d0aaceaf5d3269ddf54a1a15f8a9be')}
trial = {tuple(int(r[k]) for k in ('w_rank','o_rank','db','shift')):r for r in frozen('trials',
    '12a2bb45f8b3185498ae6c3d3f833552ac4a9c28edb88906fd83dcf2eaa31981')}
ws,os = extract(1360),extract(1381)
assert len(ws)==5 and len(os)==9
for r in ws+os:
    r['score'] = residual(r['band'],540,r['delay'])

solos,sums = [],[]
for w,o in product(ws,os):
    rw,ro = w['rank'],o['rank']
    ref = prior.pop((rw,ro))
    train = [r for r in ws+os if r is not w and r is not o]
    assert len(train)==12
    limit = max(r['score'] for r in train)
    a = median(r['delay'] for r in ws if r is not w)
    b = median(r['delay'] for r in os if r is not o)
    base = dict(w_rank=rw,o_rank=ro,both=int(ref['both']),limit=limit)
    for expected,r in [('W',w),('O',o)]:
        peak = strongest(r['band'],540)
        d = measure(r['raw'],r['band'],peak,r['floor'])
        offer = classify(d,a,b)[0]
        assert offer==ref[expected.lower()+'_solo']
        score = residual(r['band'],peak,d)
        solos.append(dict(**base,expected=expected,rank=r['rank'],score=score,old=offer,
                          new=offer if score<=limit else '-'))
    for db,shift in product((-12,-6,0,6,12),(-120,-60,0,60,120)):
        offer,score = decide(w,o,a,b,db,shift)
        assert offer==trial.pop((rw,ro,db,shift))['answer'] and isinstance(score,float)
        sums.append(dict(**base,db=db,shift=shift,score=score,old=offer,
                         new=offer if score<=limit else '-'))
assert not prior and not trial
write('solos',solos)
write('sums',sums)
groups = defaultdict(list)
for r in sums:
    for panel in (['all','both'] if r['both'] else ['all']):
        for db,shift in [(r['db'],r['shift']),(r['db'],'all'),('all',r['shift']),('all','all')]:
            groups[panel,'sum',db,shift].append(r)
for r in solos:
    for panel in (['all','both'] if r['both'] else ['all']):
        for role,rank in [('all','all'),(r['expected'],'all'),(r['expected'],r['rank'])]:
            groups[panel,'solo',role,rank].append(r)
summary = []
for (panel,kind,key,value),rows in groups.items():
    record = dict(panel=panel,kind=kind,db_or_role=key,shift_or_rank=value,n=len(rows))
    for phase in ('old','new'):
        count = Counter(r[phase] for r in rows)
        record.update({phase+'_'+label:count[label] for label in ('W','O')})
        record[phase+'_hold'] = count['-']
    summary.append(record)
write('summary',summary)

# Post-score numerical verification using explicit sample indexing, a
# least-squares solver and the shift derived from the delay grid directly.
def verify_score(y,p):
    cut = y[p-60:p+60]*np.hanning(120)[:,None]
    bins = np.fft.rfft(cut,n=240,axis=0)
    cross = bins[:,0].conj()*bins[:,1]
    ticks = np.arange(-153,154)
    phase = np.exp(2j*np.pi*np.outer(ticks,np.arange(121))/(240*32))
    corr = np.real(phase[:,0]*cross[0]+2*(phase[:,1:]@cross[1:]))
    lag = ticks[np.argmax(corr)]/32
    u = np.arange(-16,17)
    weights = (.5+.5*np.cos(np.pi*u/16))*np.sinc(lag-u)
    rows = p+np.arange(-160,160)
    predicted = (y[rows[:,None]+u,1]@weights)/weights.sum()
    target = y[rows,0]
    gain = np.linalg.lstsq(predicted[100:220,None],target[100:220],rcond=None)[0][0]
    return np.sum((target-predicted*gain)**2)/np.sum(target**2)


for donors in [ws,os]:
    for r in donors:
        assert abs(verify_score(r['band'],540)-r['score'])<1e-10
for row in sums:
    w = next(d for d in ws if d['rank']==row['w_rank'])
    o = next(d for d in os if d['rank']==row['o_rank'])
    cut = np.arange(-420,421)+540
    y = w['band'][cut]+o['band'][cut-row['shift']]*(10**(row['db']/20)*w['amp']/o['amp'])
    p = int(np.argmax(np.abs(y[180:661]).sum(axis=1)))+180
    score = verify_score(y,p)
    assert abs(score-row['score'])<1e-10
    threshold = max(d['score'] for d in ws+os if d is not w and d is not o)
    assert row['new']==(row['old'] if score<=threshold else '-')
