"""T-1148 check by direct tone projections, Fourier padding and spectrograms."""
from pathlib import Path
from runpy import run_path
import numpy as np

archive = run_path(str(Path(__file__).with_name("main.py" if Path(__file__).name=="check.py" else "coda_1148.py")))
j=np.arange(512)
bins=np.array([43,71,114])
angles=np.outer(bins,j)*np.pi/256
project=np.exp(-1j*angles)


def paired(x,rand):
    p=rand.uniform(-np.pi,np.pi,size=3)
    tones=np.cos(angles+p[:,None])
    y=5*(tones[0]+tones[1])
    coefficients=project@np.column_stack([x+y+tones[2],x+y+y*y/25])
    closure=coefficients[0]*coefficients[1]*coefficients[2].conjugate()
    phase=[closure.real/abs(closure),abs(coefficients[2])]
    padded=np.zeros(8193,complex)
    padded[:257]=np.fft.fft(x)[:257]*32
    padded[256]/=2
    expanded=np.fft.irfft(padded)
    delta=expanded[32*j+rand.choice([-1,1],512)]-x
    slope=abs(x[(j+1)%512]-x[j-1])
    alt=delta[(j-173)%512]
    def stats(v):
        t=abs(v)-abs(v).mean()
        u=slope-slope.mean()
        power=abs(np.fft.fft(v)[:257])**2
        return np.array([(t@u)/np.sqrt((t@t)*(u@u)),sum(power[129:])/sum(power)])
    z=stats(delta)-stats(alt)
    rank=np.where(abs(z)<=1e-10,.5,z>0)
    pulse=15*np.exp(-np.arange(64)/9)*np.cos((4/15)*np.pi*np.arange(64))
    ratios=[]
    for k in (0,1):
        sample=np.pad(x,(12,11))
        sample[268:332]+=pulse
        sample[316:380]+=k*pulse
        windows=sample[j[:,None]+np.arange(24)]*np.hanning(24)
        power=(abs(np.fft.fft(windows))**2).sum(axis=1)
        scores=[]
        for width in (4,64):
            values=np.max(power.reshape(-1,width),axis=1)
            peaks=sorted([b for a,b,c in zip(values,values[1:],values[2:]) if b>max(a,c)])
            scores.append(peaks[-2]/peaks[-1] if len(peaks)>=2 else 0.)
        ratios.append(scores)
    return np.array(phase),rank,np.array(ratios).T


def classify(scores):
    results=[]
    for blank,treated in scores:
        key=sorted((v,-i) for i,v in enumerate(blank))[-(len(blank)//10)]
        results.append([(v,-i)>=key for i,v in enumerate(treated)])
    return np.array(results)


def preceding(wave):
    return np.linalg.norm(wave[:,:,1536-72:1536-8],axis=2)**2


if __name__=="__main__":
    archive["run"](paired,classify,preceding)
