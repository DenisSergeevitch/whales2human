"""Audit forecast scores and waveform attribution, post hoc."""
import runpy
from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from itertools import product
from collections import Counter
import subprocess
import sys
import xlrd
import csv

src=runpy.run_path(str(Path(__file__).with_name("wave.py")))
records,fit,scores,dump,paths,O=[src[k] for k in ["records","fit","scores","dump","paths","O"]]
scores_out=[]
files=sorted(set(r["record"]["file"] for r in records))
for mode in ["all","nonwearer",*files]:
    trial=[r for r in records if r["record"]["file"]!=mode and (mode!="nonwearer" or not r["record"]["role"])]
    day=np.array([r["record"]["day"] for r in trial])
    y=np.array([r["Y"] for r in trial])
    x=np.array([r["X"]["shared"] for r in trial])
    raw=np.array([r["X"]["click"] for r in trial])
    candidates={"clock":x[:,:4],"role":x[:,:5],"no_flag":np.delete(x,4,axis=1),"shared":x,"click":raw}
    for model,z in candidates.items():
        fields=[]
        for d in [140,143]:
            te=day==d
            fields.append(scores(y[te],fit(z,y,te)))
        avg={k:round((fields[0][k]+fields[1][k])/2,7) for k in fields[0]}
        scores_out.append(dict(keep_or_exclude_file=mode,n=len(y),model=model,
                               may20=fields[0]["rmse_s"],may23=fields[1]["rmse_s"],**avg))
dump("ablation.csv",scores_out)
for case in ["all","nonwearer","sw143a_Coda_8"]:
    print(case,[(v["model"],v["n"],v["rmse_s"],v["brier_early"]) for v in scores_out if v["keep_or_exclude_file"]==case])
sos=signal.butter(4,[3000,20000],fs=60000,btype="bandpass",output="sos")
def pulse(z,t):
    v=signal.sosfiltfilt(sos,z[t-1800:t+1800])
    power=ndimage.uniform_filter1d(v**2,15)
    p=1680+np.argmax(power[1680:1921])
    if power[p]<=0 or power[p]<16*np.median(power):
        return None
    return v[p-42:p+42]
def score(a,b):
    b1=np.lib.stride_tricks.sliding_window_view(b,60)
    a1=a[12:-12]
    return np.max(abs(b1@a1)/np.maximum(np.linalg.norm(b1,axis=1)*np.linalg.norm(a1),1e-18))
pairs=[]
for file in files:
    cand=[q["record"] for q in records if q["record"]["file"]==file and q["record"]["early"]]
    if not cand:
        continue
    z=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(paths[file+".flac"]),
                                            "-f","s16le","-"]),"<i2").astype(float)/32768
    table=xlrd.open_workbook(str(paths[file+".xls"])).sheet_by_index(0)
    for q in cand:
        times=[round(table.cell_value(k-1,v)*60000) for k in [q["row"],q["next_row"]] for v in [4,5]]
        waves=[pulse(z,t) for t in times]
        early=(times[1]-times[2])/60.
        within=across=sep=""
        status="weak"
        if all(v is not None for v in waves):
            a,b,c,d=waves
            within=min(score(a,b),score(c,d))
            across=max(score(x,y) for x,y in product([a,b],[c,d]))
            sep=within-across
            status="pass" if within>=.65 and across<.55 else "uncertain"
        pairs.append(dict(file=file,role=q["role"],cue=q["row"],other=q["next_row"],
                          delay_ms=round(q["seconds"]*1000,3),early_ms=round(early,3),
                          any_clip=int(any(np.max(np.abs(z[t-120:t+121]))>=.999 for t in times)),
                          within=within,across=across,separation=sep,status=status))
print("checks",Counter(v["status"] for v in pairs))
for p in pairs:
    if p["status"]=="pass":
        print(p)
dump("pulse-audit.csv",pairs)
