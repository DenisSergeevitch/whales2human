"""Known two-input collisions with held-out template donors."""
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
    with (here/f'id-bandnull-mix-{key}.csv').open('w',newline='') as f:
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
    return classify(d,a,b)


def classify(d,a,b):
    if abs(d-a)<=2 and abs(d-b)>4:
        return 'W','issued'
    if abs(d-b)<=2 and abs(d-a)>4:
        return 'O','issued'
    return '-','distance'


with (here/'id-bandnull-double-events.csv').open() as f:
    roster = sorted({(int(r['w']),int(r['o'])) for r in csv.DictReader(f) if r['complete']=='1'})
assert len(roster)==4
solo,results,coverage = [],[],[]
for i,j in roster:
    ws,os = extract(i),extract(j)
    supported = 0
    if min(len(ws),len(os))>=4:
        # Locate the exact joint PCM clock. Held-out raw input windows must
        # be disjoint even before trimming down to the actual mixed region.
        x,z = [sf.read(root/f'S07/{c}.wav',dtype='int16')[0] for c in (i,j)]
        nominal = round(fs*(clips[j]['start']-clips[i]['start']))
        lags = []
        for lag in range(nominal-600,nominal+601):
            a,b = max(0,lag),max(0,-lag)
            size = min(len(x)-a,len(z)-b)
            if np.array_equal(x[a:a+size],z[b:b+size]):
                lags.append(lag)
        assert len(lags)==1
        centers = sorted([w['pos'] for w in ws]+[o['pos']+lags[0] for o in os])
        assert min(np.diff(centers))>1080
        for w,o in product(ws,os):
            a = median(r['delay'] for r in ws if r is not w)
            b = median(r['delay'] for r in os if r is not o)
            if abs(a-b)<=4:
                continue
            supported+=1
            base = dict(w=i,o=j,w_rank=w['rank'],o_rank=o['rank'])
            labels = []
            for r in (w,o):
                peak = strongest(r['band'],540)
                d = measure(r['raw'],r['band'],peak,r['floor'])
                labels.append(classify(d,a,b)[0] if d is not None else '-')
            both = int(labels==['W','O'])
            solo.append(dict(**base,w_solo=labels[0],o_solo=labels[1],both=both))
            for db,shift in product((-12,-6,0,6,12),(-120,-60,0,60,120)):
                answer,reason = decide(w,o,a,b,db,shift)
                results.append(dict(**base,both=both,db=db,shift=shift,answer=answer,reason=reason))
    coverage.append(dict(w=i,o=j,n_w=len(ws),n_o=len(os),pairs=len(ws)*len(os),supported=supported))
write('coverage',coverage)
write('solo',solo)
write('trials',results)
groups = defaultdict(list)
for r in results:
    for panel in (['all','both'] if r['both'] else ['all']):
        for db,shift in [(r['db'],r['shift']),(r['db'],'all'),('all','all')]:
            groups[panel,db,shift,'-'].append(r)
        for side in ['w','o']:
            for rank in sorted({s[side+'_rank'] for s in solo}):
                if r[side+'_rank']!=rank:
                    groups[panel,'all','all',side+str(rank)].append(r)
summary = []
for (panel,db,shift,omit),subset in groups.items():
    count = Counter(r['answer'] for r in subset)
    summary.append(dict(panel=panel,db=db,shift=shift,omit=omit,n=len(subset),W=count['W'],O=count['O'],
                        hold=count['-'],W_fraction=count['W']/len(subset)))
write('summary',summary)
