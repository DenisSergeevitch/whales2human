"""Use original S04 data, never write waveforms. Python + NumPy/SciPy/xlrd + ffmpeg."""
import csv
from pathlib import Path
import sys
import subprocess
import hashlib
import numpy as np
from scipy.signal import butter,sosfiltfilt,hilbert,find_peaks
import xlrd

base=Path(sys.argv[1])
hashes={
'a_Coda_15':('577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048',
'15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d'),
'b_Coda_19':('9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1',
'899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6')}
fs=60000
def samples(ms): return round(60*ms)
def write(name,fields,rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(fields.split())
        out.writerows(rows)

def window(z,t,n): return z[t-n:t+n]
def peak(z,t,h):
    return int(np.argmax(z[t-h:t+h+1])+t-h)

sos=butter(4,[2000,20000],btype='bandpass',fs=fs,output='sos')
marks={}
signal={}
env={}
for stem,(audiohash,sheethash) in hashes.items():
    label=stem[0]
    audio,sheet=[base/('sw140'+stem+'.'+ext) for ext in ['flac','xls']]
    assert hashlib.sha256(audio.read_bytes()).hexdigest()==audiohash
    assert hashlib.sha256(sheet.read_bytes()).hexdigest()==sheethash
    # Keep absolute native indices. Truncate only the filtering and envelope work.
    data=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),'-f','s16le','-']),'<i2')
    signal[label]=np.zeros(len(data),dtype=float)
    env[label]=np.zeros(len(data),dtype=float)
    band=signal[label][120*fs:152*fs]
    band[:]=sosfiltfilt(sos,data[120*fs:152*fs]/32768.)
    env[label][120*fs:152*fs]=np.abs(hilbert(band))
    sh=xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    for i in range(1,sh.nrows):
        r=sh.row_values(i)
        marks[label,i+1]=[round(t*fs) for t in r[4:] if t!='']
        assert len(marks[label,i+1])==r[0]

groups={'five':(12,11),'seven':(13,10)}
regular=int(round(np.median(np.subtract(marks['b',11][:4],marks['a',12][:4]))))
late=marks['b',11][4]
early=marks['a',12][4]+regular
def anchors(group,tag):
    a,b=groups[group]
    starts=marks[tag,a if tag=='a' else b].copy()
    if group=='five' and tag=='b': starts[-1]=early
    return starts

def spikes(tag,t,lo,hi,distance=.65,limit=10):
    shift=t+samples(lo)
    z=env[tag][shift:t+samples(hi)]
    p=find_peaks(z,distance=samples(distance))[0]+shift
    return sorted(sorted(p,key=lambda j:-env[tag][j])[:limit])

if '--inspect' in sys.argv:
    for group in groups:
        for tag in 'ab':
            print(group,tag)
            for i,t in enumerate(anchors(group,tag),1):
                peaks=spikes(tag,t,-3,57,.8,15)
                print(i,round(t/fs,5),' '.join(f'{(p-t)/60:.2f}:{env[tag][p]:.4f}' for p in peaks))
    for tag in 'ab':
        t=early if tag=='b' else early-regular
        print(tag,[(round((p-t)/60,3),round(float(env[tag][p]),5)) for p in spikes(tag,t,7,23,.4,14)])

def db(a,b):
    return 20*np.log10(a/b)

def local_rms(tag,t,h=30):
    return np.std(window(signal[tag],t,h))

def bounded(tag,d,lo,hi):
    a=d+samples(lo)
    b=d+samples(hi)
    return int(a+np.argmax(env[tag][a:b]))

def cosine(tag,p,q,h=24):
    z,w=(window(signal[tag],t,h) for t in (p,q))
    return z@w/np.linalg.norm(z)/np.linalg.norm(w)

traj,fit,coords,control=[],[],{},[]
for group in groups:
    for tag in 'ab':
        e=env[tag]
        initial=anchors(group,tag)
        direct=np.array([peak(e,t,120) for t in initial])
        x=(direct-direct[4])/fs
        mask=np.arange(len(x))!=4
        for lo in (10,20,30,40,50):
            second=np.array([bounded(tag,t,lo,lo+9) for t in direct])
            dt=(second-direct)/60
            ratio=db(e[second],e[direct])
            slope,est=np.polyfit(x[mask],dt[mask],1)
            err=dt-slope*x-est
            guess=direct[4]+samples(est)
            fit.append([group,tag,lo,round(slope,4),round(est,4),round(dt[4],4),round(err[4],4),
                        round(np.sqrt(np.mean(err[mask]**2)),4),round(np.median(ratio[mask]),3),
                        round(ratio[4],3),round(guess/fs,7),round((late-guess)/60,4) if tag=='b' else ''])
            for k,(d,s,delay,level) in enumerate(zip(direct,second,dt,ratio),1):
                control.append([group,tag,k,lo,int(s),round(delay,4),round(level,3)])
            if lo!=30: continue
            coords[group,tag]=direct,second
            for k,(d,s) in enumerate(zip(direct,second)):
                third=bounded(tag,s,2.7,3.9)
                fourth=bounded(tag,s,5.9,7.3)
                traj.append([group,tag,k+1,initial[k],d,s,f'{d/fs:.7f}',f'{s/fs:.7f}',f'{dt[k]:.4f}',
                     f'{err[k]:.4f}',f'{e[d]:.6f}',f'{e[s]:.6f}',f'{ratio[k]:.3f}',
                     f'{local_rms(tag,d):.6f}',f'{local_rms(tag,s):.6f}',f'{(third-s)/60:.4f}',
                     f'{db(e[third],e[s]):.3f}',f'{(fourth-s)/60:.4f}',f'{db(e[fourth],e[s]):.3f}'])
write('tracks','series tag click reference_sample main_sample return_sample main_s return_s delay_ms residual_ms main_env return_env ratio_dB main_rms return_rms next_ms next_dB third_ms third_dB',traj)
write('fit','series tag lo_ms slope_ms_s prediction_ms observed_ms error_ms train_rmse_ms train_median_ratio_dB observed_ratio_dB predicted_time_s B_mark_minus_prediction_ms',fit)
write('controls','series tag click lo_ms sample delay_ms ratio_dB',control)
joint=[]
for group in groups:
    (a,c),(b,d)=[coords[group,tag] for tag in 'ab']
    for k in range(len(a)):
        v=(b[k]-a[k])/60
        w=(d[k]-c[k])/60
        joint.append([group,k+1,round(v,4),round(w,4),round(w-v,4)])
write('intertag','series click main_lag_B_minus_A_ms return_lag_B_minus_A_ms change_ms',joint)

# Compare other focal events with focal-series trend extrapolation.
neighbors=[]
for tag,group,indices in [('a','five',[9,10,14,16]),('b','seven',[7,9,12,13])]:
    e=env[tag]
    d,s=coords[group,tag]
    x=(d-d[4])/fs
    mask=np.arange(len(d))!=4
    m,b=np.polyfit(x[mask],((s-d)/60)[mask],1)
    for row in indices:
        for i,t in enumerate(marks[tag,row],1):
            main=peak(e,t,120)
            pred=m*(main-d[4])/fs+b
            p=main+samples(pred)
            q=[peak(e,p+samples(h),120) for h in [-8,0,8]]
            z=e[q]
            neighbors.append([tag,row,i,round(main/fs,6),round(pred,4),round((q[1]-main)/60,4),
               round((q[1]-p)/60,4),*(round(v,3) for v in db(z,e[main])),int(z[1]>max(z[0],z[2]))])
write('neighbors','tag row click main_time_s predicted_ms actual_ms residual_ms early_db center_db late_db beats_both',neighbors)
for tag,row in sorted(set((r[0],r[1]) for r in neighbors)):
    rows=np.array([r[2:] for r in neighbors if r[:2]==[tag,row]])
    print('outside',tag,row,len(rows),int(sum(rows[:,-1])),np.median(rows[:,4:-1],axis=0))

hyp=[]
for tag in 'ab':
    e=env[tag]
    d,s=coords['five',tag]
    for i,origin in enumerate(d,1):
        for lag,h in [(15.45,1),(34,2),(49.45,2)]:
            p=peak(e,origin+samples(lag),samples(h))
            hyp.append([tag,i,lag,round(p/fs,7),round((p-origin)/60,4),round(e[p],6),
                        round(db(e[p],e[origin]),3),round(local_rms(tag,p),6)])
write('alternative','tag click center_ms peak_time_s actual_ms peak_env rel_dB rms',hyp)

d,r=coords['seven','b']
dt=(r-d)/60
print('interp 4 to 6',np.interp(d[4],d[[3,5]],dt[[3,5]]),'observed',dt[4])
print('maxima with subsequent pulses B')
for k,t in enumerate(d,1):
    print(k,' '.join(f'{(p-t)/60:.3f}:{env["b"][p]:.4f}' for p in spikes('b',t,30,44,.45,10)))
residual=[]
for tag in 'ab':
    e=env[tag]
    d=coords['five',tag][0]
    clips=np.array([signal[tag][u:u+1500]/e[u] for u in d])
    for i,rr in enumerate(clips):
        ref=np.median(np.delete(clips,i,axis=0),axis=0)
        rz=abs(hilbert(rr-ref))
        p=np.argmax(rz[14*60:18*60])+14*60
        residual.append([tag,i+1,int(d[i]+p),round((d[i]+p)/fs,7),round(p/60,4),
            round(rz[p],6),round(20*np.log10(rz[p]),4),round(rz[p]*e[d[i]],6)])
write('residuals','tag click sample time_s offset_ms residual_fraction rel_db residual_env',residual)
y=[row[2] for row in joint]
print('A15 counterpart at observed direct lags',late/fs-max(y)/1000,late/fs-min(y)/1000)
print('possible extra path distance at 1500 m/s',1.5*dt[4])
