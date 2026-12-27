"""Aggregate S07 anchor and whole-crop proposal audit."""
import csv
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import subprocess
import sys
import numpy as np
import soundfile as sf

root,driver = map(Path,sys.argv[1:])
src = driver.read_bytes()
if sha256(src).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Expected #3306 strictagree at df756b024')
m = {}
exec(compile(src.split(b'\nexpected = ')[0],str(driver),'exec'),m)
manifest = subprocess.check_output(['git','show','134c8a46e:experiments/stereo-caller-label.sha256'])
assert sha256(manifest).hexdigest()=='1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
checks = {p:h for h,p in (s.split() for s in manifest.decode().splitlines())}
raw = (root/'S19A/retagged.csv').read_bytes()
assert sha256(raw).hexdigest()==checks['S19A/dswp-2014-2016-retagged-maor-2025.csv']
rows = dict(enumerate(list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))[:218],2))
assert len(rows)==218 and all(r['Tag']=='sw061b' for r in rows.values())
order = list(dict.fromkeys(r['REC'] for r in rows.values()))
lines = sorted(rows,key=lambda i:(order.index(rows[i]['REC']),int(D(rows[i]['Whale'])),i))
files = {}
for k in range(1204,1423):
    key = f'S07/{k}.wav'
    path = root/key
    assert sha256(path.read_bytes()).hexdigest()==checks[key]
    info = sf.info(path)
    assert (info.channels,info.samplerate,info.subtype)==(2,120000,'PCM_16')
    if k!=1390:
        files[k]=path


def save(name,records):
    with Path(__file__).with_name('id-bandnull-strictstereo'+name+'.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def marks(gaps):
    return list(accumulate(gaps,initial=D('.5')))


def at96(v):
    return np.array([round(t*96000) for t in v])


inventory = []
for k,i in zip(files,lines):
    r = rows[i]
    duration = D(r['Duration'])
    x,fs = sf.read(files[k])
    start = D(r['TsTo'])-D('.5')
    c = dict(k=k,rec=r['REC'],left=start-D('.005'),right=start+D(len(x))/fs+D('.005'),
             length_ok=abs(len(x)-fs*(1+duration))<=2,complete=False,eligible=False)
    inventory.append(c)
    n = int(D(r['nClicks']))
    gaps = [D(r.get(f'ICI{j}') or 'NaN') for j in range(1,n)]
    if not all(g.is_finite() and g>0 for g in gaps):
        continue
    c['complete']=True
    if abs(sum(gaps)-duration)>D('.002'):
        continue
    v = marks(gaps)
    assert n>=3 and round(v[-1]*fs)+240<len(x)
    centers = [round(u*fs) for u in v[1:-1]]
    def amplitude(delta):
        return np.array([abs(x[j+delta-240:j+delta+241]).max(axis=0) for j in centers])
    diff = np.median(amplitude(0)-amplitude(-3600),axis=0)
    target,decoy = at96(v),at96(marks(gaps[::-1]))
    assert np.array_equal(target[[0,-1]],decoy[[0,-1]])
    c.update(eligible=True,diff=diff,target=target,decoy=decoy,separated=max(abs(target-decoy))>192)

ordered = sorted(inventory,key=lambda c:(c['left'],c['k']))
right = D('-Infinity')
used = False
for c in ordered:
    if c['left']>right:
        used=False
    right = max(right,c['right'])
    c['first'] = c['eligible'] and not used
    used |= c['eligible']
support = []
for rec in ['all']+order:
    a = [c for c in inventory if rec=='all' or c['rec']==rec]
    b = [c for c in a if c['eligible']]
    d = np.median([c['diff'] for c in b],axis=0) if b else ['','']
    support.append(dict(rec=rec,linked=len(a),length_ok=sum(c['length_ok'] for c in a),
                        complete=sum(c['complete'] for c in a),eligible=len(b),first=sum(c['first'] for c in b),
                        median_ch1=d[0],median_ch2=d[1]))
save('-support',support)
print(support[0],flush=True)
if support[0]['length_ok']!=218 or not support[0]['eligible'] or min(support[0]['median_ch1'],support[0]['median_ch2'])<=0:
    sys.exit('Stop at alignment support')


def screen(v):
    return 4<=len(v)<=7 and v[-1]-v[0]<=192000 and min(np.diff(v))>=5760 and max(np.diff(v))<=43200


def exact(v,ref):
    return len(v)==len(ref) and max(abs(v-ref))<=192


valid = [c for c in inventory if c['eligible']]
for c in valid:
    x,_ = sf.read(files[c['k']])
    for ch in range(2):
        y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x[:,ch],4,5))
        t = m['detect'](y,24,960)
        groups,_ = m['proposals'](y,t,None)
        proposals = [t[ix] for ix in groups['inclusive','level'] if len(ix)>=2]
        aligned = m['align'](t,c['target'])
        # Post-result support audit on the unchanged peaks.
        diagnostics = dict(marks=len(c['target']),peaks=len(t),matched=len(aligned),
                           complete=int(len(aligned)==len(c['target'])),
                           raw_size_ok=sum(4<=len(v)<=7 for v in proposals),
                           raw_too_long=sum(len(v)>7 for v in proposals),
                           raw_size_match=sum(len(v)==len(c['target']) for v in proposals),
                           raw_gap_ok=sum(min(np.diff(v))>=5760 and max(np.diff(v))<=43200 for v in proposals),
                           raw_span_ok=sum(v[-1]-v[0]<=192000 for v in proposals))
        for mode,sets in [('all',proposals),('gate',[v for v in proposals if screen(v)])]:
            a,b = [sum(exact(v,c[key]) for v in sets) for key in ('target','decoy')]
            assert max(a,b)<=1
            c[ch,mode] = Counter(**diagnostics,proposals=len(sets),issued=int(bool(sets)),one=int(len(sets)==1),
                                 multiple=int(len(sets)>1),hit=a,solo_hit=a*(len(sets)==1),
                                 decoy=b,solo_decoy=b*(len(sets)==1),
                                 lost=c[ch,'all']['hit']-a if mode=='gate' else 0)

results = []
for unit in ('all','first'):
    for rec in ['all']+order:
        for comparison in ('all','separated'):
            subset = [c for c in valid if (unit=='all' or c['first']) and (rec=='all' or c['rec']==rec)
                      and (comparison=='all' or c['separated'])]
            if not subset:
                continue
            for mode in ('all','gate'):
                for ch in (0,1):
                    stats=Counter()
                    for c in subset:
                        stats.update(c[ch,mode])
                    shared = sum(c[0,mode]['hit']*c[1,mode]['hit'] for c in subset)
                    results.append(dict(unit=unit,rec=rec,comparison=comparison,mode=mode,channel=ch+1,
                                        n=len(subset),**stats,shared_hits=shared))
save('',results)
