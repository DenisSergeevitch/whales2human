"""Rebuild stereo delays, turn errors and a within-tag pressure check for T-1348."""
import csv
from hashlib import file_digest
from math import atan2, ceil, degrees, floor
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
import soundfile as sf
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt

root = Path(sys.argv[1])
for item in Path(__file__).with_name('stereo-caller-label.sha256').read_text().splitlines():
    digest,name = item.split()
    with (root/name).open('rb') as f:
        assert file_digest(f,'sha256').hexdigest()==digest
tag = root/'S06/sw15_061bprh10.mat'
with tag.open('rb') as f:
    assert file_digest(f,'sha256').hexdigest()=='3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861'
m = loadmat(tag,squeeze_me=True,variable_names=['p','fs','pitch','head'])
assert m['fs']==10
with (root/'S19A/dswp-2014-2016-retagged-maor-2025.csv').open() as f:
    data = {i:r for i,r in enumerate(csv.DictReader(f),2) if r['Tag']=='sw061b'}
times = {}
for i,r in data.items():
    t = [float(r['TsTo'])]
    for k in range(1,min(int(r['nClicks']),41)):
        dt = float(r['ICI'+str(k)])
        if dt<=0:
            break
        t.append(t[-1]+dt)
    times[i] = t
events = sorted((t,i) for i,v in times.items() for t in v)
ts = np.array([t for t,i in events])
recs = list(dict.fromkeys(data[i]['REC'] for i in range(2,220)))
order = sorted(range(2,220),key=lambda i:(recs.index(data[i]['REC']),int(data[i]['Whale']),i))
sos = butter(4,[2000,45000],fs=120000,btype='bandpass',output='sos')
delays = {}
accepted = 0
late = set()
for i,clip in zip(order,[n for n in range(1204,1423) if n!=1390],strict=True):
    raw,fs = sf.read(root/'S07'/f'{clip}.wav')
    assert fs==120000 and raw.shape[1]==2
    t = times[i]
    # The whole clip must end before issue for any usable forecast.
    if len(raw)/fs-.5 > t[-1]-t[0]+.6:
        print("late crop",i,len(raw)/fs-.5,t[-1]-t[0])
        late.add(i)
        continue
    y = abs(sosfiltfilt(sos,raw,axis=0))
    level = y.sum(axis=1)
    noise = np.median(y,axis=0)
    ds = []
    for u in t:
        a,b = ts.searchsorted([u-.003,u+.003])
        if any(j!=i for _,j in events[a:b]):
            continue
        k = 60000+round((u-t[0])*fs)
        p = k-240+np.argmax(level[k-240:k+241])
        decoy = max(max(level[z-240:z+241]) for z in (k-3000,k+3000))
        if level[p]<2*decoy or np.max(abs(raw[p-60:p+61]))>=.999:
            continue
        if np.any(y[p-3:p+4].max(axis=0)<=10*noise):
            continue
        # Refilter only a padded neighbourhood for an independent lag estimate.
        x = sosfiltfilt(sos,raw[p-660:p+660],axis=0)[600:720]*np.hanning(120)[:,None]
        cc = np.correlate(x[:,1],x[:,0],'full')[114:125]/np.prod(np.linalg.norm(x,axis=0))
        j = np.argmax(cc)
        if j in (0,10) or cc[j]<.7:
            continue
        frac = .5*(cc[j-1]-cc[j+1])/(cc[j-1]-2*cc[j]+cc[j+1])
        ds.append((j-5+frac)*1e6/fs)
    accepted += len(ds)
    if len(ds)>=3:
        delays[i] = median(ds)
print('local clicks, calls',accepted,len(delays))


def turn(i):
    q,h = (m[key][[i-20,i]] for key in ('pitch','head'))
    a,b = np.array([np.sin(q),np.cos(q)*np.sin(h),np.cos(q)*np.cos(h)]).T
    return degrees(atan2(np.linalg.norm(np.cross(a,b)),a@b))


def loss(i,flag):
    base = mean([turn(i),turn(i-20)])
    target = turn(i+20)
    return abs(base-target),abs(min(180,base+2*flag)-target)


with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f))
all_losses,common,changed = [],[],[]
for row in rows:
    a,b = int(row['a']),int(row['b'])
    assert not late.intersection((a,b))
    i = floor((times[b][-1]+.6)*10)
    assert i==int(row['i']) and int(row['k'])==ceil(times[b][0]*10)-1
    flag = int(row['flag'])
    v = loss(i,flag)
    assert np.allclose(v,[abs(float(row[k])-float(row['target'])) for k in ('base','added')],atol=1e-7,rtol=0)
    all_losses.append(v)
    if a in delays and b in delays:
        other = int(abs(delays[a]-delays[b])>4)
        common.append((*v,loss(i,other)[1],other))
        if flag!=other:
            changed.append(b)
print('all',len(rows),np.mean(all_losses,axis=0),'wins',sum(y<x for x,y in all_losses))
print('common',len(common),np.mean(common,axis=0),'changed',changed)
for shift in (-10,-5,5,10):
    wins = []
    for row,v in zip(rows,all_losses):
        x,y = loss(int(row['i'])+shift,int(row['flag']))
        if (y<x)!=(v[1]<v[0]):
            wins.append(row['b'])
    print('samples',shift,'changed wins',wins)

with open(sys.argv[3],'rb') as f:
    assert file_digest(f,'sha256').hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    f.seek(0)
    points = [line.split() for line in f if b'"sw15_061b"' in line]
p = m['p']
residuals = []
for _,s,_,z in points:
    k = floor(float(s)*10)
    if 100<=k<min(268000,len(p))-100 and z!=b'NA':
        residuals.append([abs(float(z)-p[k+j]) for j in (-100,-10,0,10,100)])
print('pressure',len(points),len(residuals),np.nanmedian(residuals,axis=0))
