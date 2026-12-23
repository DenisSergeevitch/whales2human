"""Recompute #1729 from raw clips and previously exported anchors."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.special import expit
import csv

import sys
root=Path(sys.argv[1])
rows=list(csv.DictReader(Path(__file__).with_name('id-coloration-anchors.csv').open()))
ids=range(len(rows))
assert len(ids)==50
t=np.array([r['day'] for r in rows])
dates=set(t)
y=np.array([r['label']=='5561' for r in rows])
rhythm=np.array([list(map(float,r['rhythm'].split())) for r in rows])
samples=[]
lags=np.arange(89,221)
group=np.floor(lags/4.41).astype(int)-20
audio=[]
for i in ids:
    fs,signal=wavfile.read(root/'S07'/(rows[i]['clip']+'.wav'))
    assert fs==44100
    audio.append(signal)
    starts=np.array(rows[i]['anchors'].split(),int)-88
    cond=[]
    for c,offset in [(0.,1),(-.5,0),(1/3,1),(-1/3,1),(.5,44)]:
        k=starts[:,None]+np.arange(441)
        X=signal[k]+c*signal[k-offset]
        X-=X.mean(1,keepdims=True)
        fft=abs(np.fft.fft(X,n=1024,axis=1))
        ac=np.fft.ifft(fft**2).real
        ac=abs(ac/ac[:,:1])
        ce=np.fft.ifft(np.log(np.maximum(fft,fft.max(1,keepdims=True)*1.e-6))).real
        feat=np.array([v.mean(0)[lags] for v in [ac,ce]])
        agg=np.stack([feat[:,group==g].max(1) for g in range(30)],axis=1)
        cond.append(np.column_stack([np.tile(rhythm[i],(2,1)),agg]))
    samples.append(cond)
X=np.array(samples)

shared=set()
for i,signal in enumerate(audio):
    energy=np.r_[0,np.cumsum(signal.astype('int64')**2)]
    diff=energy[1102:]-energy[:-1102]
    for j,wave in enumerate(audio):
        if i==j: continue
        chunks=wave[:len(wave)//1102*1102].reshape(-1,1102).astype('int64')
        sq=(chunks**2).sum(1)
        for k in np.flatnonzero(np.isin(diff,sq)):
            for h in np.flatnonzero(sq==diff[k]):
                if np.ptp(chunks[h]) and np.array_equal(signal[k:k+1102],chunks[h]):
                    shared.update([i,j])
assert len(shared)==24
print('shared',len(shared))
for use in [np.ones(len(t),bool),~np.isin(np.arange(len(t)),list(shared))]:
    for j in range(2):
        metrics=[]
        for d in sorted(dates):
            train=(t!=d)&use
            test=(t==d)&use
            labels=y[train]
            a=X[train,0,j]
            mu,sd=a.mean(0),a.std(0)
            sd[sd==0]=1
            A=np.column_stack([np.ones(len(a)),(a-mu)/sd])
            w=np.array([len(a)/4/np.sum(train&(t==day)&(y==label)) for day,label in zip(t[train],labels)])
            b=np.zeros(A.shape[1])
            for step in range(100):
                p=expit(A@b)
                grad=A.T@(w*(p-labels))+b
                if max(abs(grad))<1e-8: break
                H=A.T@((w*p*(1-p))[:,None]*A)+np.eye(len(b))
                b-=np.linalg.solve(H,grad)
            assert step<99
            pred=(((X[test,:,j]-mu)/sd)@b[1:]+b[0])>0
            good=pred==y[test,None]
            changed=good!=good[:,:1]
            score=np.mean([good[y[test]==s].mean(0) for s in (True,False)],axis=0)
            metrics.append([score,changed.sum(0),(changed&good).sum(0),(changed&~good).sum(0)])
        data=np.array(metrics)
        print(use.sum(),j,'score',data[:,0].mean(0),'flip/win/loss',data[:,1:].sum(0))
