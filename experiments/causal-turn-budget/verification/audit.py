"""Independent implementation from SHA-pinned plan only. Python3+NumPy; no upstream code."""
import os, json, hashlib, warnings, sys
import numpy as np
from pathlib import Path
warnings.filterwarnings("ignore",message="All-NaN slice encountered")
time = np.arange(-90,121,dtype=int)
P={"TF":(False,False),"TS":(False,True),"MF":(True,False),"MS":(True,True)}
M={"A":(12,3),"B":(60,3),"C":(60,30)}
variants=[(0,0)]+[(s,d) for d in (15,30,60) for s in (-1,1)]
labels=["abstain","no alarm","early","on-time correct","on-time wrong","late"]
def rng(split,reg,i,stream):
    seq=np.random.SeedSequence([20270102,4566,split,reg,i,stream])
    return np.random.Generator(np.random.PCG64(seq))
def tent(t,start,d):
    return np.maximum(0.,1.-np.abs(2.*(t-start)/d-1.))
def scene(split,reg,i,nv):
    r=lambda j:rng(split,reg,i,j)
    u=r(0).random(8)
    z=r(1).normal(size=len(time))
    v=r(2).normal(size=len(time))
    correlated=v.copy()
    for k in range(1,len(time)):
        correlated[k]=.8*correlated[k-1]+.6*v[k]
    noise=(.35*z+.15*correlated) if reg==0 else (z+.5*correlated)
    track=.012*(2*u[0]-1)*time+.45*np.sin(2*np.pi*time/96+2*np.pi*u[1])
    if u[3]<.15:track=track+(-1 if u[2]>=.5 else 1)*1.5*tent(time,-25+int(96*u[4]),36)
    sel=r(3).random(len(time))<((.7 if reg else .9)-.25*(np.abs(z)>1.5))
    if reg:
        st=int(60*r(4).random())-15
        sel[(time>=st)&(time<st+18)]=False
    onset=2+int(13*u[5])
    directions=np.stack([track if not s else track+s*2*tent(time,onset,d) for s,d in variants[:nv]])
    return directions,noise,sel,onset,int(3*u[6]),int(30*u[7])
def assemble(dirs,noises,masks,path):
    measured,selected=P[path]
    fused=dirs+noises[:,None,:] if measured else dirs
    return np.where(masks[:,None,:],fused,np.nan) if selected else fused
def scores(data,phase,win,step):
    # N x V x 211. Form trailing windows by explicit integer gather; no stride model helper.
    ticks=phase[:,None]+step*np.arange(90//step+1)[None,:]
    rows=np.arange(len(ticks))[:,None,None]
    source=(ticks[:,:,None]+90-np.arange(win)[None,None,:])
    # Some phase>0 final ticks >90; indexes remain within t<=120.
    panels=data.transpose(0,2,1)[rows,source,:]
    baseline=data[:,:,42:90]
    baseline=np.where(np.sum(np.isfinite(baseline),axis=-1)>=24,np.nanmedian(baseline,axis=-1),np.nan)
    meds=np.nanmedian(panels,axis=2)
    meds[np.sum(np.isfinite(panels),axis=2)<(win//2)]=np.nan
    contrast=(meds-baseline[:,None,:]).transpose(0,2,1)
    return ticks,np.where(ticks[:,None,:]<=90,contrast,np.nan)
def first(contrasts,times,cut,onsets,durs,signs):
    available=np.isfinite(contrasts)
    alarm=available & (np.abs(contrasts)>cut)
    hit=alarm.any(axis=2)
    index=alarm.argmax(axis=2)
    first_t=np.where(hit,np.take_along_axis(times,index,axis=1),999)
    first_v=np.take_along_axis(contrasts,index[:,:,None],axis=-1)[:,:,0]
    early=first_t<onsets[:,None]
    within=first_t<=onsets[:,None]+durs
    right_sign=np.sign(first_v)==signs
    correctly=hit & ~early & within & right_sign
    code=np.select([~available.any(axis=2),~hit,early,correctly,within],[0,1,2,3,4],5)
    valid_in_event=(available & (times[:,None,:]>=onsets[:,None,None])&(times[:,None,:]<=onsets[:,None,None]+durs[None,:,None])).any(axis=2)
    return hit,first_t,code,valid_in_event
def groups(split,reg,n,nv,chunk=32):
    for lo in range(0,n,chunk):
        rr=range(lo,min(lo+chunk,n))
        entries=[scene(split,reg,i,nv) for i in rr]
        dirs,noise,mask,s,on3,on30=map(np.stack,zip(*entries))
        for p in P:
            data=assemble(dirs,noise,mask,p)
            for m,(w,step) in M.items():
                ticks,c=scores(data,on30 if step==30 else on3,w,step)
                yield list(rr),p,m,ticks,c,s
def checks():
    ds=np.zeros((1,1,211))
    for k in M:
        w,st=M[k]; tt,yy=scores(ds,np.array([0]),w,st); assert np.all(yy==0)
        assert not first(yy,tt,0.,np.array([6]),np.array([30]),np.array([1]))[0].any()
        assert np.isnan(scores(np.full_like(ds,np.nan),np.array([0]),w,st)[1]).all()
    for sig in (-1,1):
        ss=(sig*2*tent(time,6,30))[None,None,:]
        for m in ['A','B']:
            w,st=M[m];tt,yy=scores(ss,np.array([0]),w,st)
            out=first(yy,tt,.8,np.array([6]),np.array([30]),np.array([sig]))
            assert (out[2].item()==3)==(m=='A')
    ss,noise,mask,*rest=scene(0,0,9,7)
    for m,(w,st) in M.items():
        data=ss[None,:,:]+noise;phase=np.array([0])
        tt,c=scores(data,phase,w,st)
        new=data.copy();new[:,:,time>12]=777
        assert np.array_equal(c[:,:,tt[0]<=12],scores(new,phase,w,st)[1][:,:,tt[0]<=12],equal_nan=True)
        assert np.nanmax(abs(c-scores(data+25,phase,w,st)[1]))<1e-10
    for p in P:assert np.array_equal(assemble(ss[None,:,:],np.zeros((1,211)),np.ones((1,211),bool),p),ss[None,:,:])
    # Forced first wrong/early, later correct; forced late.
    yy=np.array([[[0,-2,2],[2,2,2],[0,0,2]]],float);tt=np.array([[0,6,60]])
    assert first(yy,tt,1.,np.array([6]),np.array([30]*3),np.array([1]*3))[2].tolist()==[[4,2,5]]
    assert rng(0,0,0,1).random()!=rng(1,0,0,1).random()
def wup(k,n):
    r=k/n;z=1.6448536269514722;q=z*z/n
    return float((r+q/2+z*np.sqrt(r*(1-r)/n+q/4/n))/(1+q))
def ci(x,idx):
    return np.quantile(x[idx].mean(axis=1),[.025,.975]).tolist()
def calc():
    out={};full={};nv=7; n=900
    for reg in (0,1):
        keys=[p+m for p in P for m in M]
        maxima={k:np.full(600,-np.inf) for k in keys}
        for rr,p,m,t,c,s in groups(0,reg,600,1):
            maxima[p+m][rr]=np.max(np.where(np.isfinite(c[:,0]),np.abs(c[:,0]),-np.inf),axis=-1)
        cut={k:float(np.sort(maxima[k])[570]) for k in keys}
        assert all(np.isfinite(list(cut.values())))
        keys+=['common_'+p+m for p in P for m in M]
        codes={k:np.full((n,nv),-1,dtype=np.int8) for k in keys}
        clocks={k:np.full((n,nv),999,dtype=np.int16) for k in keys}
        eligibility={k:np.zeros((n,nv),dtype=bool) for k in keys}
        nts={k:np.zeros(n,dtype=np.int16) for k in keys}
        nvalid={k:np.zeros(n,dtype=np.int16) for k in keys}
        on=np.zeros(n,int);sg,d=np.array(variants).T
        for rr,p,m,t,c,s in groups(1,reg,n,nv):
            on[rr]=s
            for key,threshold in [(p+m,cut[p+m]),('common_'+p+m,cut['MS'+m])]:
                hit,tf,code,val=first(c,t,threshold,s,d,sg)
                # Sham code: 0 abstain, 1 valid no alarm, 6 any first alarm.
                code[:,0]=np.where(hit[:,0],6,code[:,0])
                codes[key][rr]=code;clocks[key][rr]=tf;eligibility[key][rr]=val
                nts[key][rr]=(t<=90).sum(axis=-1);nvalid[key][rr]=np.isfinite(c[:,0]).sum(axis=-1)
        for k in keys:assert np.all(codes[k]>=0)
        idx=rng(2,reg,0,9).integers(0,n,size=(2000,n))
        entries={}
        for k in keys:
            code=codes[k]; tt=clocks[k]; cov=eligibility[k];am=code[:,0]==6;sc=slice(None)
            rec={'sham_counts':np.bincount(code[:,0],minlength=7).tolist(),'effective_training_threshold':cut[k] if k in cut else cut['MS'+k[-1]],'all_ticks':[int(nvalid[k].sum()),int(nts[k].sum())],'variants':{}}
            for h,(sgn,dura) in enumerate(variants[1:],1):
                cc=code[:,h];plant=cc>=2;z=cc==3;lat=(tt[:,h]-on)[z]
                rec['variants'][f'{dura}/{sgn}']={'class_counts':np.bincount(cc,minlength=6).tolist(),'eligible':int(cov[:,h].sum()),'positive_on_valid_scans':int(np.sum(z&cov[:,h])),'both_onlyplant_onlysham_neither':[int(x.sum()) for x in (plant&am,plant&~am,~plant&am,~plant&~am)],'latency_med_q90':np.quantile(lat,[.5,.9]).tolist() if len(lat) else None}
            entries[k]=rec
        comps={}
        for da in (15,30,60):
            jj=[i for i,(_,du) in enumerate(variants) if du==da]
            for a,b in [('A','B'),('B','C')]:
                x,y=codes['MS'+a],codes['MS'+b]
                ds=(x[:,jj]==3).mean(axis=1)-(y[:,jj]==3).mean(axis=1)
                fs=(x[:,0]==6)*1.-(y[:,0]==6)*1.
                comps[f'{da}/{a}-{b}']={'sens_diff':ds.mean().item(),'sens_ci':ci(ds,idx),'fa_diff':fs.mean().item(),'fa_ci':ci(fs,idx),'sens_halves':[ds[:450].mean().item(),ds[450:].mean().item()]}
        jj=[i for i,(_,du) in enumerate(variants) if du==30]
        primary={}
        for m in ('A','B'):
            key='MS'+m;cc=codes[key]; z=int(np.sum(cc[:,jj]==3));f=int(np.sum(cc[:,0]==6));valid=int(eligibility[key][:,jj].sum())
            primary[m]={'hits':z,'false':f,'false_upper':wup(f,n),'eligible':valid,'hit_fraction':z/(2*n),'coverage':valid/(2*n)}
        out[str(reg)]={'training_cutoffs':cut,'entries':entries,'ms_comparisons':comps,'d30':primary}
        for k in keys:
            for tag,arr in [('code',codes),('time',clocks),('eligible',eligibility),('valid_ticks',nvalid),('all_ticks',nts)]:
                full[f'{reg}/{k}/{tag}']=arr[k]
        full[f'{reg}/onset']=on
        print(reg,primary,comps['30/A-B'],flush=True)
    Path('out.json').write_text(json.dumps(out,indent=2))
    np.savez_compressed('by_scene.npz',**full)
if __name__=='__main__':
    checks()
    if '--run' in sys.argv:calc()
    else: print('blind controls passed')
