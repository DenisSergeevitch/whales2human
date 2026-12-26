"""Support and track diagnostics only. No stereo retrieval scores."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys
import wave
import xml.etree.ElementTree as ET

import numpy as np
from scipy.signal import butter, sosfiltfilt
import xlrd

here = Path(__file__).resolve().parent
path = Path(sys.argv[1]) / 'Remote'
wav = path/'CETI22-027.WAV'
xls = path/'CETI22-027.xls'
raw = wav.read_bytes()
assert sha256(raw).hexdigest()=='d662113d80a4e948a542ce546e5f3728b8a06cdb62dc746ebe7996677df42ed2'
assert sha256(xls.read_bytes()).hexdigest()=='79f557db0600df821e93bb48e0f79bc99f14704427545691d7debdca40bd7dfd'
j = raw.index(b'iXML')
size = int.from_bytes(raw[j+4:j+8],'little')
xml = ET.fromstring(raw[j+8:j+8+size].strip(b'\x00 \n\t\r'))
tracks = [r.findtext('NAME') for r in xml.findall('.//TRACK_LIST/TRACK')]
print(tracks)
assert tracks==['MixL','Track 1']
del raw
with wave.open(str(wav)) as w:
    fs = w.getframerate()
    assert (fs,w.getnchannels(),w.getsampwidth())==(96000,2,2)
    x = np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
sheet = xlrd.open_workbook(str(xls)).sheet_by_index(0)
rows = {i+1:[round(t*fs) for t in sheet.row_values(i) if t!=''] for i in range(sheet.nrows)}
assert len(rows)==91 and all(min(np.diff(t))>0 for t in rows.values())
episode = {}
end = -11*fs
e = 0
for i in sorted(rows,key=lambda i:rows[i][0]):
    t = rows[i]
    e += int(t[0]-end>10*fs)
    episode[i] = e
    end = max(end,t[-1])
marks = [(i,k,t) for i,ts in rows.items() for k,t in enumerate(ts)]
sos = butter(4,[3000,20000],btype='bandpass',fs=fs,output='sos')
edges = np.arange(2000,20001,3000)
freq = np.fft.rfftfreq(192,1/fs)
flags = defaultdict(set)
cuts = defaultdict(list)
offsets = []
checks = defaultdict(list)
for i,k,t in marks:
    if t<3840 or t+3840>len(x):
        flags[i].add('boundary')
        continue
    for view,shift in [('pulse',0),('early',2880)]:
        u = t-shift
        window = x[u-192:u+768].astype(float)
        rms = window.std(axis=0)
        aligned = np.corrcoef(window[1:,0],window[:-1,1])[0,1]
        checks[view].append((abs(np.corrcoef(window.T)[0,1]),20*np.log10(rms[1]/rms[0]),aligned))
    y = sosfiltfilt(sos,x[t-3840:t+3840].astype(float),axis=0)
    rms = np.sqrt(np.mean(np.lib.stride_tricks.sliding_window_view(y,24,axis=0)**2,axis=-1))
    core = rms[3840-12-2880:3840-12+2881]
    pos = np.argmax(core[2880-192:2880+193],axis=0)-192
    offsets.append(abs(int(pos[0]-pos[1])))
    if offsets[-1]>96:
        flags[i].add('offset')
    for ch in range(2):
        if core[2880+pos[ch],ch]<4*np.median(core[:,ch]):
            flags[i].add('contrast')
        for shift in (0,2880):
            center = t+int(pos[ch])-shift
            if any(abs(center-s)<1152 for r,m,s in marks if (i,k)!=(r,m)):
                flags[i].add('other_mark')
            v = x[center-192:center+768,ch]
            if len(v)!=960:
                flags[i].add('boundary')
                continue
            if min(v)==-32768 or max(v)==32767:
                flags[i].add('clip')
            power = abs(np.fft.rfft(v[96:288]*np.hanning(192)))**2
            if not np.std(v) or not np.histogram(freq,bins=edges,weights=power)[0].sum():
                flags[i].add('energy')
            cuts[i].append((k,shift,center-192,center+768))
print('samples at rails',[(int((x[:,c]==-32768).sum()),int((x[:,c]==32767).sum())) for c in range(2)])
print('peak offsets median and max',np.median(offsets),max(offsets))
for view,values in checks.items():
    print(view,len(values),'correlation, gain, shifted correlation p10 median p90',np.percentile(values,[10,50,90],axis=0))
for i,t in rows.items():
    if len(t)<4 or min(np.diff(t))<4800:
        flags[i].add('size_or_spacing')
    if not flags[i]:
        for (k,s,a,b),(m,r,c,d) in combinations(cuts[i],2):
            assert (k,s)==(m,r) or max(a,c)>=min(b,d)
valid = [i for i in rows if not flags[i]]
print('row exclusions, overlapping',Counter(f for fs_ in flags.values() for f in fs_),len(valid))


def separate(i,j):
    return min(rows[i][-1],rows[j][-1])+6720<=max(rows[i][0],rows[j][0])


def shape(i):
    t = rows[i]
    return [Fraction(b-a,t[-1]-t[0]) for a,b in zip(t,t[1:])]


kept = []
counts = Counter()
for i,j in combinations(valid,2):
    if episode[i]!=episode[j] or len(rows[i])!=len(rows[j]):
        continue
    counts['episode_count'] += 1
    d,h = [rows[k][-1]-rows[k][0] for k in (i,j)]
    ratio = Fraction(max(d,h),min(d,h))
    if ratio>Fraction(11,10):
        continue
    counts['duration'] += 1
    diff = max(abs(a-b) for a,b in zip(shape(i),shape(j)))
    if diff>Fraction(1,50):
        continue
    counts['rhythm'] += 1
    if not separate(i,j):
        continue
    for _,_,a,b in cuts[i]:
        for _,_,c,d in cuts[j]:
            assert max(a,c)>=min(b,d)
    kept.append((diff,ratio,i,j))
print(counts)
chosen = []
for _,_,i,j in sorted(kept):
    if all(separate(u,v) for u in (i,j) for pair in chosen for v in pair):
        chosen.append((i,j))
print('eligible, disjoint',len(kept),len(chosen))
with (here/'id-bandstereo-remote-support.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['episode','rows','usable','pairs','disjoint'])
    for ep in sorted(set(episode.values())):
        out.writerow([ep,list(episode.values()).count(ep),sum(episode[i]==ep for i in valid),
                      sum(episode[i]==ep for _,_,i,j in kept),sum(episode[i]==ep for i,j in chosen)])
