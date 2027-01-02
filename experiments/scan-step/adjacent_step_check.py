"""Independent direct-loop recount of adjacent_step.py; imports no project code."""
import csv, hashlib, sys
from pathlib import Path
import numpy as np
import scipy.io
import scipy.signal as sig

CLICK_HASH="266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PIN={
"sw14_106aprh10.mat":"22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
"sw14_114aprh10.mat":"f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
"sw14_119aprh10.mat":"1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
"sw15_061bprh10.mat":"3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
"sw15_078aprh10.mat":"d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
"sw15_078bprh10.mat":"d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
"sw15_078cprh10.mat":"88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
"sw15_085aprh10.mat":"4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
"sw15_090aprh10.mat":"3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
"sw15_090bprh10.mat":"277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
"sw15_091aprh10.mat":"f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
"sw15_091bprh10.mat":"b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
"sw15_097aprh10.mat":"10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
"sw15_100aprh10.mat":"7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
"sw15_100bprh10.mat":"4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
"sw16_103aprh10.mat":"5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
"sw16_115bprh10.mat":"e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
"sw16_133aprh10.mat":"06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"}

# Direct recount helpers use explicit loops and no adjacent_step import.
def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        while True:
            b=f.read(1048576)
            if not b: break
            h.update(b)
    return h.hexdigest()

def angular(v1,v2):
    az1=np.arctan2(v1[1],v1[0]); az2=np.arctan2(v2[1],v2[0])
    da=(az2-az1+np.pi)%(2*np.pi)-np.pi
    q1=np.arcsin(np.clip(v1[2],-1,1)); q2=np.arcsin(np.clip(v2[2],-1,1))
    return np.degrees(abs(da))*np.cos((q1+q2)/2)

def center(vals, ids):
    out=np.asarray(vals,float).copy()
    for d in np.unique(ids):
        ix=np.flatnonzero(ids==d)
        out[ix]-=out[ix].mean()
    return out

def ctrl_resid(y, w, tilt, abs_tilt):
    ids=w[:,0]; phase=w[:,1]
    X=np.column_stack([center(w[:,2],ids),center(phase,ids),center(phase**2,ids),center(tilt,ids),center(abs_tilt,ids)])
    yc=center(y,ids)
    return yc-X@np.linalg.lstsq(X,yc,rcond=None)[0]

def calc(clpath, folder):
    if digest(clpath)!=CLICK_HASH: raise SystemExit('bad S429C hash')
    tags={}
    with open(clpath,encoding='utf-8-sig') as f:
        names=[z.strip('"') for z in f.readline().split()]
        ti=names.index('sss'); ki=names.index('tag')
        for line in f:
            z=line.split()
            # Data lines have an unlabelled leading ordinal not present in header.
            offset=len(z)-len(names)
            if offset in (0,1) and len(z)>max(ti+offset,ki+offset):
                tags.setdefault(z[ki+offset].strip('"'),[]).append(float(z[ti+offset].strip('"')))
    files={p.name:p for p in Path(folder).glob('*.mat')}
    extras={"sw14_106bprh10.mat","sw14_114bprh10.mat","sw14_119bprh10.mat","sw16_134aprh13.mat"}
    if set(files)!=(set(PIN)|extras): raise SystemExit('bad roster')
    if any(digest(files[n])!=h for n,h in PIN.items()): raise SystemExit('bad S06 hash')
    data=[]; ineligible=[]
    for name in sorted(PIN):
        tag=name.split('prh')[0]
        tt=np.sort(np.asarray(tags[tag],float))
        m=scipy.io.loadmat(files[name],variable_names=['Aw','Mw','p','fs'])
        fs=float(np.squeeze(m['fs']))
        sos=sig.butter(2,.08,fs=fs,output='sos')
        ga=sig.sosfiltfilt(sos,np.nan_to_num(m['Aw'].astype(float)),axis=0)
        gm=sig.sosfiltfilt(sos,np.nan_to_num(m['Mw'].astype(float)),axis=0)
        up=ga/np.maximum(np.sqrt((ga*ga).sum(axis=1))[:,None],1e-9)
        north=gm-(gm*up).sum(axis=1)[:,None]*up
        north=north/np.maximum(np.sqrt((north*north).sum(axis=1))[:,None],1e-9)
        east=np.cross(north,up)
        v=np.stack((north[:,0],east[:,0],up[:,0]),axis=1)
        v=v/np.maximum(np.sqrt((v*v).sum(axis=1))[:,None],1e-9)
        ix=(np.arange(int(len(v)/fs))*fs).astype(int)
        v1=v[ix]; depth=np.nan_to_num(m['p'].ravel())[ix]
        div=[]; k=0
        while k<len(depth):
            if depth[k]<=200: k+=1; continue
            j=k+1
            while j<len(depth) and depth[j]>200: j+=1
            div.append((k,j)); k=j
        windows=[]; aux=[]
        for dn,(start,end) in enumerate(div):
            bottom=[q for q in range(start,end) if depth[q]>.7*np.max(depth[start:end])]
            if len(bottom)<300: continue
            s=bottom[0]
            while s<bottom[-1]-20:
                lo=0
                while lo<len(tt) and tt[lo]<s: lo+=1
                hi=lo
                while hi<len(tt) and tt[hi]<s+20: hi+=1
                bad=False
                for j in range(len(tt)-1):
                    if tt[j+1]-tt[j]<.25 or tt[j+1]-tt[j]>4:
                        if s-20<=tt[j]<s+40: bad=True; break
                if not bad and hi-lo>=8:
                    gaps=tt[lo+1:hi]-tt[lo:hi-1]
                    # independent explicit median via sorting
                    mg=float(np.sort(gaps)[(len(gaps)-1)//2]) if len(gaps)%2 else float((np.sort(gaps)[len(gaps)//2-1]+np.sort(gaps)[len(gaps)//2])/2)
                    # direct exact-time vector interpolation via adjacent samples and scalar weights
                    inc=[]; tiltvals=[]
                    for q in range(lo,hi-1):
                        pair=[]
                        for when in (tt[q],tt[q+1]):
                            pos=when*fs; ii=int(np.floor(pos)); frac=pos-ii
                            if ii<0 or ii+1>=len(v): pair=[]; break
                            u=(1-frac)*v[ii]+frac*v[ii+1]
                            u=u/max(np.linalg.norm(u),1e-9); pair.append(u)
                        if len(pair)==2: inc.append(angular(pair[0],pair[1]))
                    if inc:
                        A=float(np.median(np.asarray(inc)))
                        side=[]
                        for q in range(s,s+20): side.append(angular(v1[q],v1[q+1]))
                        P=float(np.mean(side)*mg)
                        til=np.arcsin(np.clip(v1[s:s+20,2],-1,1))
                        if np.isfinite(A) and np.isfinite(P) and A>0 and P>0:
                            windows.append((dn,(s-bottom[0])/(bottom[-1]-bottom[0]),float(np.mean(depth[s:s+20])),float(np.log(mg)),float(np.log(P/mg))))
                            aux.append((A,P,float(np.mean(til)),float(np.mean(np.abs(til))),len(inc)))
                s+=20
        if len(windows)<40:
            ineligible.append((tag,len(windows)))
            continue
        w=np.asarray(windows,float); a=np.asarray(aux,float)
        # New audit residual dispersion
        ra=ctrl_resid(np.log(a[:,0]),w,a[:,2],a[:,3]); rp=ctrl_resid(np.log(a[:,1]),w,a[:,2],a[:,3])
        rmsA=float(np.sqrt(np.mean(ra*ra))); rmsP=float(np.sqrt(np.mean(rp*rp)))
        # Original sideways.fit slope on same eligible paired windows
        gx=center(w[:,3],w[:,0]); gy=center(w[:,4],w[:,0])
        base=np.column_stack((center(w[:,2],w[:,0]),center(w[:,1],w[:,0]),center(w[:,1]**2,w[:,0])))
        xr=gx-base@np.linalg.lstsq(base,gx,rcond=None)[0]
        yr=gy-base@np.linalg.lstsq(base,gy,rcond=None)[0]
        tr=center(a[:,2],w[:,0]); atr=center(a[:,3],w[:,0])
        tr=tr-base@np.linalg.lstsq(base,tr,rcond=None)[0]; atr=atr-base@np.linalg.lstsq(base,atr,rcond=None)[0]
        slope=float(np.linalg.lstsq(np.column_stack((xr,tr,atr)),yr,rcond=None)[0][0])
        data.append((tag,w,a,rmsA,rmsP,ra,rp,slope))
    dates=sorted(set(x[0][:-1] for x in data)); by={d:[x for x in data if x[0][:-1]==d] for d in dates}
    short_dive_count=sum(sum(np.sum(x[1][:,0]==d)<5 for d in np.unique(x[1][:,0])) for x in data)
    D=float(np.mean([x[3]-x[4] for x in data])); rng=np.random.default_rng(8); boot=[]
    for _ in range(10000):
        vals=[]
        for date in rng.choice(dates,size=len(dates),replace=True): vals.extend([x[3]-x[4] for x in by[date]])
        boot.append(np.mean(vals))
    al=np.concatenate([x[5] for x in data]); pl=np.concatenate([x[6] for x in data]); obs=float(np.corrcoef(al,pl)[0,1])
    rng=np.random.default_rng(9); planned=[]; deviation=[]
    for _ in range(999):
        refitted=[]; rotated_residuals=[]
        for tag,w,a,rmsA,rmsP,ra,rp,slope in data:
            loga=np.log(a[:,0])
            shifted_log=loga.copy(); shifted_ra=ra.copy()
            for d in np.unique(w[:,0]):
                ids=np.flatnonzero(w[:,0]==d)
                if len(ids)>=5:
                    offset=int(rng.integers(2,len(ids)-1))
                    for dest, src in enumerate(np.roll(ids, offset)):
                        shifted_log[ids[dest]]=loga[src]
                        shifted_ra[ids[dest]]=ra[src]
            refitted.extend(ctrl_resid(shifted_log,w,a[:,2],a[:,3]))
            rotated_residuals.extend(shifted_ra)
        planned.append(float(np.corrcoef(refitted,pl)[0,1]))
        deviation.append(float(np.corrcoef(rotated_residuals,pl)[0,1]))
    print(f"CHECK: {len(data)} tags; {len(dates)} deployment groups; {sum(x[1].shape[0] for x in data)} paired windows; {sum(int(x[2][:,4].sum()) for x in data)} adjacent intervals")
    print("CHECK: below 40-window gate: "+(", ".join(f"{t} ({n})" for t,n in ineligible) if ineligible else "none"))
    print(f"CHECK: D {D:+.6f}; date bootstrap {np.quantile(boot,.025):+.6f} to {np.quantile(boot,.975):+.6f}; r {obs:+.6f}")
    for label, values in [("planned log(A) rotation before refitting", planned),
                          ("original residual rotation (plan deviation)", deviation)]:
        pv=(1+sum(x>=obs for x in values))/1000
        lo,hi=np.quantile(values,[.025,.975])
        print(f"CHECK: {label}: p={pv:.4f}; full null range {min(values):+.6f} to {max(values):+.6f}; "
              f"central 95% {lo:+.6f} to {hi:+.6f} (999 shifts).")
    print(f"CHECK: eligible dives with fewer than 5 paired windows left unshifted: {short_dive_count}")
    print(f"CHECK: exact T-1894 sideways.fit mean slope {np.mean([x[7] for x in data]):+.6f}; negative on {sum(x[7]<0 for x in data)}/{len(data)}")

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('usage: adjacent_step_check.py clall.txt S06_DIR')
    calc(sys.argv[1],sys.argv[2])
