"""Offline local search for more pulses with the four selected shapes."""
from pathlib import Path
from statistics import median
import subprocess
import sys
import xlrd
import numpy as np
from scipy import signal,ndimage
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import skipped as core

M,O=map(Path,sys.argv[1:])
fs=60000
stem="sw140b_Coda_25"
manifest=dict((name,h) for h,name in (r.split() for r in Path(__file__).with_name("skipped-may.sha256").read_text().splitlines()))
for ext in (".flac",".xls"):
    core.verify(M/(stem+ext),manifest[stem+ext])
raw=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(M/(stem+".flac")),"-f","s16le","-"]),"<i2").astype(float)/32768
table=xlrd.open_workbook(str(M/(stem+".xls"))).sheet_by_index(0)
marks=[(round(t*fs),j+1,k) for j in range(1,table.nrows) for k,t in enumerate(table.row_values(j)[4:],1) if t!=""]
seeds=[round(t*fs) for t in (30.064867,30.156950,30.245267,30.288600)]


def template(x,h):
    a=np.stack([x[z-h:z+h] for z in seeds])
    a=a/np.linalg.norm(a,axis=1)[:,None]
    ref=np.mean(a*np.sign(a@a[0])[:,None],axis=0)
    return ref/np.linalg.norm(ref)


def search(x,h,rms):
    ref=template(x,h)
    # The score at i aligns samples [i-h,i+h) to ref.
    energy=ndimage.uniform_filter1d(x*x,2*h)*2*h
    peaks=ndimage.maximum_filter1d(rms,31)
    numerator=signal.oaconvolve(x,ref[::-1],mode="same")
    norm=np.abs(numerator)/np.sqrt(np.maximum(energy,1e-14))
    norm[peaks<10**(-45/20)]=0
    idx=signal.find_peaks(norm,height=.75,distance=300)[0]
    assert all(abs(norm[i]-abs(np.dot(ref,x[i-h:i+h]))/np.linalg.norm(x[i-h:i+h]))<1e-5 for i in idx)
    return [(int(i),float(norm[i])) for i in idx]


def shape(x,i):
    a=x[i-30:i+30]
    y=np.lib.stride_tricks.sliding_window_view(x[i+120-30:i+360+30],60)
    b=np.linalg.norm(y,axis=1)
    ratio=b/np.linalg.norm(a)
    c=np.abs(y@a)/np.maximum(1e-15,b*np.linalg.norm(a))
    ok=ratio>=.04
    if not np.any(ok):
        return dict(ipi_ms=None,peak=None,ratio=None)
    k=np.argmax(c*ok)
    return dict(ipi_ms=(120+k)/60,peak=c[k],ratio=ratio[k])


def compare(x,i,a,b):
    v=np.lib.stride_tricks.sliding_window_view(x[i+a-15:i+b+15],b-a)
    return max(np.max(np.abs(v@x[j+a:j+b])/
         np.maximum(1e-15,np.linalg.norm(v,axis=1)*np.linalg.norm(x[j+a:j+b]))) for j in seeds if j!=i)


detections=[]
for lo,hi in [(3000,20000),(5000,24000)]:
    x=signal.sosfiltfilt(signal.butter(4,[lo,hi],fs=fs,btype="bandpass",output="sos"),raw)
    rms=np.sqrt(np.maximum(ndimage.uniform_filter1d(x*x,15),1e-20))
    for h in [150,30]:
        hits=search(x,h,rms)
        for i,s in hits:
            dist,j,k=min((abs(i-u),j,k) for u,j,k in marks)
            detections.append(dict(band=lo,ms=h/30,t=i/fs,corr=s,nearest=j,click=k,off_ms=dist/60,
                                   unmarked=int(dist>180),db=20*np.log10(max(rms[i-15:i+16]))))
        print("band",lo,"ms",h/30,len(hits),"total, in gap",(np.array([i/fs for i,_ in hits if 23.48<i/fs<30.30])).round(6))
        if (lo,h)!=(3000,150):
            continue
        baseline=detections.copy()
        local=[]
        for t,row,k in marks+[(t,0,j+1) for j,t in enumerate(seeds)]:
            if row!=0 and not 4<=row<=14:
                continue
            i=t if row==0 else t-120+np.argmax(rms[t-120:t+121])
            local.append(dict(row=row,click=k,t=i/fs,db=20*np.log10(rms[i]),
                      **shape(x,i),one=compare(x,i,-30,30),tail=compare(x,i,120,360)))
        core.save(O/"pulse-spacing.csv",local)
        for j in sorted({z["row"] for z in local}):
            vals=[z for z in local if z["row"]==j]
            print("row",j,"intervals",[round(r["ipi_ms"] or 0,3) for r in vals],
                  "signal median",round(median(r["peak"] or 0 for r in vals),3),"tail median",
                  round(median(r["tail"] for r in vals),3))
core.save(O/"pulse-search.csv",detections)
outside=[r for r in baseline if r["t"]<22 or r["t"]>35]
length=[]
for i,x in enumerate(outside):
    length.append(1+max([length[j] for j in range(i) if .035<=x["t"]-outside[j]["t"]<=.2],default=0))
print("Outside 22–35 s",len(outside),"of",sum(t/fs<22 or t/fs>35 for t,_,_ in marks),"marked clicks",
      "unmarked",sum(z["unmarked"] for z in outside),"max chain",max(length,default=0),
      "ends of >=4 chains",sum(n>=4 for n in length))
print("inside",[(round(z["t"],5),z["nearest"],round(z["off_ms"],2)) for z in baseline if 22<=z["t"]<=35])
