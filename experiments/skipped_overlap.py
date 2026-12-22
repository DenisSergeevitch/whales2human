"""Check a possible unlabelled train in S04 sw140b_Coda_25. No source audio exported."""
from itertools import combinations
from pathlib import Path
import subprocess
import sys
import csv
import numpy as np
from scipy import signal, ndimage
import xlrd
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import skipped as core

M,O=map(Path,sys.argv[1:])
stem="sw140b_Coda_25"
f=M/(stem+".flac")
manifest=dict((name,h) for h,name in (r.split() for r in Path(__file__).with_name("skipped-may.sha256").read_text().splitlines()))
for ext in (".flac",".xls"):
    core.verify(M/(stem+ext),manifest[stem+ext])
fs=60000
raw=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(f),"-f","s16le","-"]),"<i2").astype(float)/32768
x=signal.sosfiltfilt(signal.butter(4,[3000,20000],btype="bandpass",fs=fs,output="sos"),raw)
rms=np.sqrt(np.maximum(ndimage.uniform_filter1d(x*x,15),1e-20))
table=xlrd.open_workbook(str(M/(stem+".xls"))).sheet_by_index(0)
rows={j+1:[round(t*fs) for t in table.row_values(j)[4:] if t!=""] for j in range(1,table.nrows)}
near=lambda i: i-120+np.argmax(rms[i-120:i+121])
peaks=[near(round(t*fs)) for t in [30.06487,30.15695,30.24527,30.28860]]
def similarity(i,j,h):
    a=x[i-h:i+h]
    b=np.lib.stride_tricks.sliding_window_view(x[j-h-15:j+h+15],2*h)
    return np.max(np.abs(b@a)/np.maximum(1e-20,np.linalg.norm(a)*np.linalg.norm(b,axis=1)))
def score(i):
    return [max(similarity(i,t,h) for t in peaks if abs(t-i)>300) for h in [30,150]]
def values(i):
    return dict(t=i/fs,db=20*np.log10(rms[i]),clipped=int(max(abs(raw[i-150:i+150]))>=.999))
controls=[]
for row in range(4,15):
    for k,m in enumerate(rows[row],1):
        p=near(m)
        a,b=score(p)
        controls.append(dict(row=row,click=k,**values(p),ms1=a,ms5=b))
    q=[r for r in controls if r["row"]==row]
    print("row",row,"1ms,5ms median and maximum",[(round(float(np.median([r[k] for r in q])),3),round(max(r[k] for r in q),3)) for k in ("ms1","ms5")])
core.save(O/"wave-controls.csv",controls)
idx=signal.find_peaks(rms,height=10**(-45/20),distance=.015*fs)[0]
events=[]
for i in idx[(idx>=22*fs)&(idx<=35*fs)]:
    dt,row,k=min((abs(i-m),j,k) for j,v in rows.items() for k,m in enumerate(v,1))
    a,b=score(i)
    rec=dict(**values(i),nearest=row,k=k,off_ms=1000*dt/fs,ms1=a,ms5=b,
             candidate=int(min(a,b)>=.70),suggested=int(i in peaks))
    events.append(rec)
    if i in peaks or (rows[8][-1]<i<peaks[0] and rec["candidate"]):
        print("pulse",*(round(v,5) for v in rec.values()))
core.save(O/"wave-events.csv",events)
print("four suggested",len(peaks),np.diff(peaks)/fs)
# A simple copy shifts the four clicks together. Best scale within [0.98,1.02]
# occurs at an endpoint or a crossing of two affine residual functions.
def spread(x,y):
    return np.ptp(x-y)*1000/fs
p=np.array(peaks)-peaks[0]
alignments=[]
for row,c in rows.items():
    for seq in combinations(range(len(c)),4):
        v=np.array([c[k] for k in seq])
        v=v-v[0]
        scales=[.98,1.02,1.]+[(p[i]-p[j])/(v[i]-v[j]) for i,j in combinations(range(4),2)]
        scaled,rate=min((spread(p,v*r),r) for r in scales if .98<=r<=1.02)
        alignments.append(dict(row=row,clicks=" ".join(str(k+1) for k in seq),ms=spread(p,v),
                               relaxed_ms=scaled,scale=rate,earlier=int(c[seq[0]]<peaks[0])))
print(len(alignments),"possible four-click subsets")
for filt in [alignments,[a for a in alignments if a["earlier"]],[a for a in alignments if a["row"]==10]]:
    for k in ("ms","relaxed_ms"):
        print(k,min(filt,key=lambda r:r[k]))
core.save(O/"echo-control.csv",sorted(alignments,key=lambda r:r["ms"])[:20])
