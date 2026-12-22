"""T-1150 check. Share trials and final report, reimplement the numerical tests."""
from pathlib import Path
from runpy import run_path
from itertools import product,combinations

import numpy as np

main=run_path(str(Path(__file__).with_name("main.py" if Path(__file__).name=="check.py" else "coda_1150.py")))


def signs(w,s,y):
    pairs=list(combinations(range(6),2))
    choices=np.array([[1]+list(k) for k in product([-1,1],repeat=5)])
    links=np.array([choices[:,a]*choices[:,b] for a,b in pairs])
    results=[]
    expected=s*s[:,0,None]
    for sd in [6,1]:
        v=w[:,None,:]*s[:,:,None]+y*np.array([sd]+[1]*5)[None,:,None]
        observed=np.column_stack([np.sum(v[:,a]*v[:,b],axis=1) for a,b in pairs])
        anchor=np.where(observed[:,:5]<0,-1,1)
        results.extend([np.all(anchor==expected[:,1:],axis=1),
                        np.all(choices[np.argmax(observed@links,axis=1)]==expected,axis=1)])
    return np.column_stack(results)


def single(x,angles,bad,amp,noise):
    fits=[]
    for j in range(-1,6):
        keep=np.arange(6)!=j
        design=np.column_stack([np.ones(6),x])
        fit=np.zeros(6)
        fit[keep]=np.linalg.pinv(design[keep])[1]
        fits.append(fit)
    base=np.rint(np.outer(np.sin(np.pi*angles/180),x/1500)*500000)
    flag=np.arange(6)==bad[:,None]
    outs=[]
    for case in (0,1,2):
        height=np.where(flag & (case==0),1.3,amp)
        t=base+200*(flag if case==0 else float(case==1))
        y=t[:,None,:]+noise*np.where(flag[:,None,:] & (case==2),30,1)
        estimates=y@np.asarray(fits).T
        k=np.argmax(abs(estimates[:,0,1:]-estimates[:,0,:1]),axis=1)
        for index in [height.argmin(axis=1),k]:
            slopes=estimates[np.arange(len(angles)),1,index+1]
            answer=180*np.arcsin(np.clip(slopes*.003,-1,1))/np.pi
            outs.extend([(bad==index)&(case!=1),abs(angles-answer)])
    return np.column_stack(outs)


def array(x,angles,f=3):
    phase=(2*np.pi/1.5)*np.sin(np.radians(angles))[:,None,None]*np.arange(f,f+16)[None,:,None]*x
    return np.cos(phase)+1j*np.sin(phase)


def reject(x,angles,phasors,noise,choose):
    beam=array(x,angles)
    bg=noise+beam*phasors[:,0,:,None]
    results=[]
    for delta in (.01,10):
        target=array(x,angles+delta)
        signal=target*.35*phasors[:,1,:,None]
        perp=target-beam*(np.sum(target*beam.conj(),axis=2,keepdims=True)/6)
        for weight in [target,perp]:
            def power(t):
                return np.mean(abs(np.sum(t*weight.conj(),axis=2))**2,axis=1)
            results.append(choose(power(bg),power(bg+signal)))
    return np.column_stack(results)


def detect(z,directions):
    choices=1+np.flatnonzero(z[1:-1]>np.maximum(z[:-2],z[2:]))
    if len(choices)<2:
        return 0,(-100,-100)
    i,j=sorted(choices,key=lambda k:-z[k])[:2]
    return z[j]/z[i],(directions[min(i,j)],directions[max(i,j)])


def layout(x,angles,phasors,noise,choose,steps=1):
    directions=np.array([i/steps for i in range(-30*steps,30*steps+1)])
    results=[]
    audit=[]
    for f in (3,4):
        for axis in [np.linspace(0,x[-1],4),np.array([0,.17,.58,1])*x[-1]]:
            bank=array(axis,directions,f).conj()
            bg=noise[:,:,:4]+array(axis,angles,f)*phasors[:,0,:,None]
            for delta in (0,2,4,8):
                v=bg+array(axis,angles+delta,f)*phasors[:,1,:,None] if delta else bg
                power=sum(abs(v[:,j]@bank[:,j].T)**2 for j in range(16))
                ratios,loc=zip(*(detect(row,directions) for row in power))
                if delta:
                    e=np.array(loc)-angles[:,None]-[0,delta]
                    accepted=choose(blank,ratios)
                    aligned=np.all(abs(e)<=1,axis=1)
                    results.append(accepted&aligned)
                    audit.append((int(accepted.sum()),int(aligned.sum())))
                else:
                    blank=ratios
                    assert choose(blank,blank).sum()==12
    if steps==1 and angles[0]%1:
        print("off-grid passed, located",audit)
    return np.column_stack(results)


def top12(a,b):
    k=sorted((x,-i) for i,x in enumerate(a))[-12]
    return np.array([(x,-i)>=k for i,x in enumerate(b)])


if __name__=="__main__":
    main["run"]((signs,single,reject,layout,top12))
