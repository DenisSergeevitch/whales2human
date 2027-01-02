"""Rebuild one example with a gain envelope, then examine both halves for a delayed copy."""
from pathlib import Path
import sys
import hashlib
import numpy as np
import soundfile as sf
import csv
code,root=map(Path,sys.argv[1:])
sys.path.insert(0,str(code.resolve()))
from detector import extract,detect,peaks
with open('pilot.csv') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==34
for pair in ('A15/B19','A16/B21'):
    for kinds in [('original',),('earlier','later'),('to_later','to_earlier')]:
        sub=[r for r in rows if r['pair']==pair and r['kind'] in kinds]
        print(pair,kinds,len(sub),sum(r['status']=='step' for r in sub),'flags')
for name in ['sw140a_Coda_15.flac','sw140b_Coda_19.flac']:
    digest=hashlib.sha256((root/name).read_bytes()).hexdigest()
    assert [digest,name] in [line.split() for line in (code/'audio.sha256').read_text().splitlines()]
a,na=peaks(root/'sw140a_Coda_15.flac')
x,fs=sf.read(root/'sw140b_Coda_19.flac',dtype='float32')
assert fs==60000
m=40*60
cut=85720*60
w=np.clip((np.arange(x.size)-cut+fs)/(2*fs),0,1)
gain=(1-.7*w)/1.3
y=np.concatenate((np.zeros(m),x[:-m]))
z=(gain*x+(1-gain)*y).astype(np.float32)
assert z.size==x.size
b,nb=extract(z)
r=detect(a,b,na,nb)
print('Alternative mix',r['status'],r.get('step_ms'),r.get('time_a_ms'))
assert r['status']=='step' and abs(r['step_ms']-40)<=12 and abs(r['time_a_ms']-84530)<=5000
def corr(x,lag):
    d=np.diff(x.astype(np.float64))
    a,b=d[:-lag],d[lag:]
    return np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b))
for name,s in [('original',x),('mixed',z)]:
    for side,segment in [('before',s[cut-21*fs:cut-fs]),('after',s[cut+fs:cut+21*fs])]:
        print(name,side,'39,40,41 ms',*(round(corr(segment,ms*60),5) for ms in (39,40,41)))
