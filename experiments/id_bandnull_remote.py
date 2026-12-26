"""Remote channel provenance and held-out PCM comparison, no retrieval."""
import csv
from hashlib import sha256
from pathlib import Path
import struct
import sys
import wave
import xml.etree.ElementTree as ET

import numpy as np
from scipy.signal import correlate
import xlrd

here = Path(__file__).parent
base = Path(sys.argv[1])/'Remote'
audio = base/'CETI22-027.WAV'
sheet = base/'CETI22-027.xls'
assert sha256(audio.read_bytes()).hexdigest()=='d662113d80a4e948a542ce546e5f3728b8a06cdb62dc746ebe7996677df42ed2'
assert sha256(sheet.read_bytes()).hexdigest()=='79f557db0600df821e93bb48e0f79bc99f14704427545691d7debdca40bd7dfd'
with audio.open('rb') as f:
    f.seek(12)
    while header := f.read(8):
        kind,n = struct.unpack('<4sI',header)
        if kind==b'iXML':
            xml = ET.fromstring(f.read(n).split(b'\x00')[0])
            break
        f.seek(n+n%2,1)
tracks = [(r.findtext('INTERLEAVE_INDEX'),r.findtext('CHANNEL_INDEX'),r.findtext('NAME'))
          for r in xml.findall('TRACK_LIST/TRACK')]
assert tracks==[('1','1','MixL'),('2','3','Track 1')]
fs = 96000
with wave.open(str(audio)) as f:
    assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(fs,2,2)
    pcm = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2)
n = len(pcm)//fs
x,y = pcm[:10*fs].astype(float).T
gain = (x@y)/(y@y)
print(tracks,'samples',len(pcm),'equal',np.sum(pcm[:,0]==pcm[:,1]),'rails',
      np.sum((pcm==-32768)|(pcm==32767),axis=0),'gain',gain)


def stats(x,y):
    err = x-gain*y
    return dict(x2=x@x,y2=y@y,xy=x@y,err2=err@err,within=np.count_nonzero(abs(err)<=2),samples=len(x))


def summary(s):
    return dict(corr=s['xy']/np.sqrt(s['x2']*s['y2']),energy=s['err2']/s['x2'],within=s['within']/s['samples'])


def pool(key,stats):
    print(key,summary({k:sum(s[k] for s in stats) for k in stats[0]}))


def lag(x,y):
    # Fixed x interior against equal-size y slices, both signs, normalized.
    m = 192
    a = x[m:-m]
    power = np.r_[0,np.cumsum(y*y)]
    co = correlate(y,a,mode='valid',method='fft')/np.sqrt((a@a)*(power[len(a):]-power[:-len(a)]))
    j = np.argmax(co)
    return j-m,co[j]


blocks,raw,shifted = [],[],[]
for j in range(10,n):
    x,y = pcm[j*fs:(j+1)*fs].astype(float).T
    raw.append(stats(x,y))
    k,c = lag(x,y)
    blocks.append(dict(second=j,**summary(raw[-1]),peak_lag=k,peak_corr=c))
    if j>10:
        shifted.append(stats(x,pcm[(j-1)*fs:j*fs,1].astype(float)))
pool('complete',raw)
pool('paired',raw[1:])
pool('shifted',shifted)
if n*fs<len(pcm):
    pool('including_tail',raw+[stats(*pcm[n*fs:].astype(float).T)])
for k in ('corr','peak_lag','peak_corr','energy','within'):
    print(k,np.percentile([b[k] for b in blocks],[0,50,100]))
with (here/'id-bandnull-remote-blocks.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=blocks[0],lineterminator='\n')
    w.writeheader()
    w.writerows(blocks)
s = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
marks = [round(u*fs) for j in range(s.nrows) for u in s.row_values(j) if u!='']
print('marks',len(marks),len(set(marks)))
allcuts = []
for kind,shift in [('pulse',0),('early',2880)]:
    windows = np.array([pcm[t-shift-96:t-shift+96] for t in marks])
    assert windows.shape==(len(marks),192,2)
    cuts = [w[:,ch].tobytes() for w in windows for ch in [0,1]]
    allcuts.extend(cuts)
    print(kind,'exact pairs',sum(a==b for a,b in zip(cuts[::2],cuts[1::2])),
          'repeat cuts',len(cuts)-len(set(cuts)))
    pool(kind,[stats(*w.astype(float).T) for w in windows])
print('all repeats',len(allcuts)-len(set(allcuts)))

# Post hoc diagnostic. Retain the same MixL samples at both lags.
def local(centers, left, right):
    rows = []
    for t in centers:
        window = pcm[t-left-1:t+right]
        x = window[1:,0].astype(float)
        y = window[:,1].astype(float)
        r0 = summary(stats(x,y[1:]))['corr']
        v = y[:-1]
        local_gain = (x@v)/(v@v)
        err = x-local_gain*v
        rows.append([r0,summary(stats(x,v))['corr'],local_gain,(err@err)/(x@x),
                     int(np.any((v==-32768)|(v==32767)))])
    arr = np.array(rows)
    print('local: zero,aligned,gain,residual',np.percentile(arr[:,:4],[0,50,100],axis=0),
          'clipped',int(arr[:,4].sum()),'aligned >=.99',int((arr[:,1]>=.99).sum()))


local(range(10*fs,n*fs,fs),0,fs)
local(marks,96,96)
local([t-2880 for t in marks],96,96)
same = set(marks)&{t-2880 for t in marks}
assert 2*len(same)==len(allcuts)-len(set(allcuts))
print('same coordinates',len(same))

# All possible competitors before episode, rhythm, signal and duration filters.
# Worst-case center error of 2 ms can change each distance by at most 4 ms.
from itertools import combinations
from statistics import mean

rows = [sorted(round(u*fs) for u in s.row_values(j) if u!='') for j in range(s.nrows)]
eligible = [row for row in rows if len(row)>=4 and min(np.diff(row))>=4800]
margins = []
for a,b in combinations(sorted(eligible),2):
    if len(a)!=len(b) or b[0]-a[-1]<6720:
        continue
    for q,r in ((a,b),(b,a)):
        for p in (0,1):
            t = mean(q[p::2])
            margins.append((abs(t-mean(r[1-p::2]))-abs(t-mean(q[1-p::2])))/fs)
print('possible pairs, minimum time advantage s, directions above 8 ms',
      len(margins)//4,min(margins),sum(x>.008 for x in margins))
