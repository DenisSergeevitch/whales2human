from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def files(root, directory):
    pins = {}
    for source in ("inputs.sha256", "may-audio.sha256"):
        for line in (directory/source).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = digest
    names = sorted(k[:-5] for k in pins if k.endswith(".flac"))
    assert len(names) == 27
    table, repeat = {}, set()
    for name in names:
        for ext in (".xls", ".flac"):
            path = root/(name+ext)
            if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError("Wrong S04 version for "+path.name)
        sheet = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        for row in range(1, sheet.nrows):
            r = sheet.row_values(row)
            marks = [round(v*60000) for v in r[4:] if v != ""]
            if marks:
                assert len(marks) == r[0] and np.all(np.diff(marks) > 0)
                table[name, row+1] = np.array(marks)
    by = defaultdict(list)
    for key, t in table.items():
        name = key[0]
        for other, gaps in by[name[:5], len(t)]:
            if name[5] != other[0][5] and np.all(abs(np.diff(t)-gaps) <= 120):
                repeat.update([key, other])
        by[name[:5], len(t)].append((key, np.diff(t)))
    for name in names:
        x, rate = sf.read(root/(name+".flac"), dtype="int16")
        assert rate == 60000 and x.ndim == 1
        marks = [(i, int(t), (n, i) in repeat)
                 for (n, i), times in table.items() if n == name for t in times]
        yield int(name[3:5])-20, name, x.astype(float), marks



import subprocess
from scipy.signal import resample, resample_poly


def blocks(x,marks):
    times=np.array([v for _,v,_ in marks])
    chosen=[]
    for i in range(len(x)//4096):
        t=i*4096
        v=x[t:t+4096]
        if np.any((times>=t-1200)&(times<t+5296)):
            continue
        if abs(v).max()>=32735 or not np.ptp(v) or bytes(64) in (v!=0).astype('u1').tobytes():
            continue
        chosen.append((i,(v-v.mean())/v.std()))
        if len(chosen)==40:
            break
    return chosen


def codec(bg,rate):
    t=np.arange(64)
    onset=np.cos(2*np.pi*t/6)*np.exp(-t/9)
    background=resample_poly(bg,4,5,axis=1)
    v=np.zeros((1+2*len(bg),4096))
    v[0,1536:1600]=20*onset
    v[1:,:background.shape[1]]=np.repeat(background,2,axis=0)
    v[1:,1536:1600]+=15*onset
    v[2::2,1464:1528]+=1.8*onset
    assert abs(v).max()<128
    stream=np.asarray(v/128,dtype="<f4").tobytes()
    if rate:
        def codec_call(args,data):
            return subprocess.run(["ffmpeg","-hide_banner","-loglevel","error",*args,"pipe:1"],
                                  input=data,stdout=subprocess.PIPE,check=True).stdout
        coded=codec_call(["-f","f32le","-ar","48000","-ac","1","-i","pipe:0",
                          "-c:a","aac","-b:a",str(rate)+"k","-f","adts"],stream)
        stream=codec_call(["-f","aac","-i","pipe:0","-f","f32le"],coded)
    samples=np.frombuffer(stream,"<f4").astype(float)*128
    lag=int(abs(samples[:4096]).argmax())-1536
    assert lag>=0 and len(samples)>=lag+v.size
    return samples[lag:lag+v.size].reshape(v.shape)[1:].reshape(len(bg),2,-1),lag


def measures(x,rng):
    t=np.arange(512)
    phase=rng.uniform(-np.pi,np.pi,3)
    u=5*np.cos(2*np.pi*43*t/512+phase[0])+5*np.cos(2*np.pi*71*t/512+phase[1])
    z=np.array([x+u+np.cos(2*np.pi*114*t/512+phase[2]),x+u+.04*u*u])
    y=np.fft.rfft(z)
    angles=np.angle(y)
    mixing=np.array([np.cos(angles[:,43]+angles[:,71]-angles[:,114]),abs(y[:,114])])
    idx=t*32+rng.choice([-1,1],len(x))
    error=resample(x,len(x)*32)[idx]-x
    shifted=np.roll(error,173)
    slope=abs(np.roll(x,1)-np.roll(x,-1))
    def stats(r):
        p=abs(np.fft.rfft(r))**2
        return np.corrcoef(abs(r),slope)[0,1],p[129:].sum()/p.sum()
    diff=np.subtract(stats(error),stats(shifted))
    ranks=np.where(abs(diff)<=1e-10,.5,(diff>0).astype(float))
    h=15*np.cos(2*np.pi*8000*np.arange(64)/60000)*np.exp(-np.arange(64)/9)
    wave=np.stack([x,x])
    wave[:,256:320]+=h
    wave[1,304:368]+=h
    cut=np.lib.stride_tricks.sliding_window_view(np.pad(wave,((0,0),(12,11))),24,axis=1)
    power=np.sum((cut*np.hanning(24))**2,axis=2)
    display=[]
    for width in (4,64):
        bins=power.reshape(2,-1,width).max(axis=2)
        def score(r):
            local=r[1:-1][(r[1:-1]>r[:-2])&(r[1:-1]>r[2:])]
            return np.sort(local)[-2]/local.max() if len(local)>=2 else 0.
        display.append([score(row) for row in bins])
    return mixing,ranks,np.array(display)


def cuts(scores):
    flags=[]
    for blank,added in scores:
        k=np.argsort(-blank,kind="stable")[len(blank)//10-1]
        def passed(v):
            return (v>blank[k])|((v==blank[k])&(np.arange(len(v))<=k))
        assert passed(blank).sum()==len(blank)//10
        flags.append(passed(added))
    return np.array(flags)


def energy(x):
    return (x[:,:,1464:1528]**2).sum(axis=2)


def run(measure,choose,score):
    src=Path(sys.argv[1])
    here=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    days=defaultdict(list)
    print(subprocess.check_output(["ffmpeg","-version"]).decode().splitlines()[0])
    for k,(day,name,x,marks) in enumerate(files(src,here),1):
        chosen=blocks(x,marks)
        if len(chosen)<20:
            print("excluded",name,len(chosen))
            continue
        bg=np.array([v for i,v in chosen])
        tests=[measure(v[:512],np.random.default_rng(k*100000+i)) for i,v in chosen]
        mix,jitter,display=map(np.stack,zip(*tests))
        energies=[]
        delays=[]
        for rate in (0,64,128):
            wave,lag=codec(bg,rate)
            delays.append(lag)
            energies.append(score(wave))
        scores=np.concatenate([mix.transpose(1,2,0),np.stack(energies).transpose(0,2,1),
                               display.transpose(1,2,0)])
        passed=choose(scores)
        performance=np.vstack([passed,jitter.T])
        print("file",name,len(chosen),delays,performance.sum(axis=1))
        days[day].append((performance,np.array(energies)))
    for day,rows in days.items():
        perf,eng=zip(*rows)
        avg=np.stack([a.mean(axis=1) for a in perf])
        combined=np.concatenate(perf,axis=1)
        print("date",day,len(rows),combined.shape[1],"alarms",sum(a.shape[1]//10 for a in perf))
        print("hits",combined.sum(axis=1),"means",np.round(avg.mean(axis=0),6))
        print("energy medians",np.round(np.median(np.concatenate(eng,axis=1),axis=1),6))
        diff=avg[:,[0,2,5,7]]-avg[:,[1,3,6,8]]
        drop=(diff.sum(axis=0)-diff)/(len(rows)-1)
        print("gains",np.round(diff.mean(axis=0),6),"omission",np.round(drop.min(axis=0),6),np.round(drop.max(axis=0),6))


if __name__=="__main__":
    run(measures,cuts,energy)
