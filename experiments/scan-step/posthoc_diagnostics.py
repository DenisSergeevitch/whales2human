"""Post hoc aggregation, clock and roster diagnostics using the original residual rotation."""
import argparse
from pathlib import Path
import runpy
from types import SimpleNamespace
import numpy as np
base = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name('adjacent_step.py'))))

EXTRA={"sw15_061a","sw15_061c","sw15_090c"}

def read_manifest():
    p=Path(__file__).resolve().parents[2]/"experiments"/"called-off-dives.sha256"
    return {Path(x.split()[1]).name:x.split()[0].lower() for x in p.read_text().splitlines() if len(x.split())==2}

def at(raw,fs,t):
    q=np.asarray(t)*fs; i=q.astype(int); f=(q-i)[:,None]
    v=raw[i]+f*(raw[i+1]-raw[i])
    return v/np.maximum(np.linalg.norm(v,axis=1)[:,None],1e-9)

def rows(clall, folder, extra=None, clock=False):
    if base.sha(clall)!=base.CLALL_SHA: raise SystemExit('S429C hash mismatch')
    clicks=base.read_clicks(clall); files={p.name:p for p in Path(folder).glob('*.mat')}
    excluded={'sw14_106bprh10.mat','sw14_114bprh10.mat','sw14_119bprh10.mat','sw16_134aprh13.mat'}
    if set(files)!=set(base.PINS)|excluded: raise SystemExit('base roster mismatch')
    for n,h in base.PINS.items():
        if base.sha(files[n])!=h: raise SystemExit('S06 hash mismatch: '+n)
    if extra:
        ef={p.name:p for p in Path(extra).glob('*.mat')}
        if set(ef)!={t+'prh10.mat' for t in EXTRA}: raise SystemExit('extra roster mismatch')
        pins=read_manifest()
        for n,p in ef.items():
            if n not in pins or base.sha(p)!=pins[n]: raise SystemExit('extra source pin mismatch: '+n)
        files.update(ef)
    out=[]; short=[]
    keep=set(base.PINS)|({t+'prh10.mat' for t in EXTRA} if extra else set())
    for name in sorted(keep):
        tag=name.split('prh')[0]; t=clicks[tag].copy()
        if clock and tag=='sw15_091a':
            t[t>6432]-=11.23
            t.sort()
        p,one,raw,fs=base.frame(files[name]); w,starts=base.original_windows(p,one,t)
        if len(w)<40: short.append((tag,len(w))); continue
        sec=base.side_steps(one); vals={k:[] for k in ('med','mean','rate','grid','P')}; used=[]; tilt=[]; abstilt=[]; nints=[]; mgaps=[]; pairrate=[]; zeros=0
        for wi,(s,lo,hi) in enumerate(starts):
            ts=t[lo:hi]; gaps=np.diff(ts)
            if len(gaps)<7 or ts[0]<0 or ts[-1]>(len(raw)-1)/fs: raise SystemExit('unexpected short/out-of-range original window: '+tag)
            mg=float(np.median(gaps)); vv=at(raw,fs,ts); inc=base.side_steps(vv)
            grid=s+np.arange(0,20,mg); gv=at(raw,fs,grid); gi=base.side_steps(gv)
            if not len(gi) or not np.all(np.isfinite(inc)) or not np.all(np.isfinite(gi)): raise SystemExit('nonfinite/empty diagnostic window: '+tag)
            zeros+=int(np.count_nonzero(inc==0))
            rate=float(np.mean(inc/gaps)); p=rate*mg; p_orig=float(np.mean(sec[s:s+20])*mg)
            for k,v in [('med',np.median(inc)),('mean',np.mean(inc)),('rate',p),('grid',np.median(gi)),('P',p_orig)]: vals[k].append(float(v))
            q=np.arcsin(np.clip(one[s:s+20,2],-1,1)); tilt.append(float(np.mean(q))); abstilt.append(float(np.mean(abs(q))))
            used.append(w[wi]); nints.append(len(inc)); mgaps.append(mg); pairrate.append(rate)
        if not used: continue
        d={'tag':tag,'w':np.asarray(used),'tilt':np.asarray(tilt),'abstilt':np.asarray(abstilt),'nints':np.asarray(nints),'mg':np.asarray(mgaps),'rate':np.asarray(pairrate),'zeros':zeros}
        d.update({k:np.asarray(v) for k,v in vals.items()})
        d['slope']=base.old_side_slope(d['w'],np.log(d['P']/d['mg']),d['tilt'],d['abstilt'])
        out.append(d)
    return out,short

def stat(data,a,p,with_shift=False):
    rr=[]
    for d in data:
        ra=base.residual(np.log(d[a]),d['w'],d['tilt'],d['abstilt']); rp=base.residual(np.log(d[p]),d['w'],d['tilt'],d['abstilt'])
        rr.append((d,float(np.sqrt(np.mean(ra**2))),float(np.sqrt(np.mean(rp**2))),ra,rp))
    dates=sorted({x[0]['tag'][:-1] for x in rr}); by={x:[r for r in rr if r[0]['tag'][:-1]==x] for x in dates}
    D=float(np.mean([x[1]-x[2] for x in rr])); rng=np.random.default_rng(8); b=[]
    for _ in range(10000):
        z=[]
        for date in rng.choice(dates,len(dates),replace=True): z.extend([r[1]-r[2] for r in by[date]])
        b.append(np.mean(z))
    ares=np.concatenate([x[3] for x in rr]); pres=np.concatenate([x[4] for x in rr]); r=float(np.corrcoef(ares,pres)[0,1])
    if not with_shift: return D,float(np.quantile(b,.025)),float(np.quantile(b,.975)),r,None,None,None
    rng=np.random.default_rng(9); null=[]
    for _ in range(999):
        shifted=[]
        for d,_,_,ra,_ in rr:
            v=ra.copy()
            for dive in np.unique(d['w'][:,0]):
                ix=np.flatnonzero(d['w'][:,0]==dive)
                if len(ix)>=5: v[ix]=np.roll(v[ix],int(rng.integers(2,len(ix)-1)))
            shifted.append(v)
        null.append(float(np.corrcoef(np.concatenate(shifted),pres)[0,1]))
    return D,float(np.quantile(b,.025)),float(np.quantile(b,.975)),r,(1+sum(x>=r for x in null))/1000,min(null),max(null)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('clall'); ap.add_argument('S06'); ap.add_argument('--expanded',metavar='S06_EXTRA'); ap.add_argument('--clock-091a',action='store_true'); a=ap.parse_args()
    data,short=rows(a.clall,a.S06,a.expanded,a.clock_091a)
    print('Post hoc; same 0.08-Hz zero-phase smoothing. A_mean is arithmetic mean absolute actual adjacent-click increments. R is mean(|increment|/gap) times median gap. Grid uses left-edge times s+arange(0,20,median_gap), median adjacent grid increment. P is original mean of 20 1-Hz absolute sideways rates times median gap.')
    print(f'{len(data)} tags, {len(set(d["tag"][:-1] for d in data))} deployment groups, {sum(len(d["w"]) for d in data)} windows; short tags {short}; zero increments {sum(d["zeros"] for d in data)}; min intervals/window {min(int(d["nints"].min()) for d in data)}.')
    for name,x,y in [('median', 'med','P'),('mean increments','mean','P'),('mean pair rate × median gap','rate','P'),('left-edge even grid','grid','P')]:
        if (a.expanded or a.clock_091a) and name!='median': continue
        D,lo,hi,r,p,nlo,nhi=stat(data,x,y,name=='median')
        suffix=f', residual rotation (plan deviation) p={p:.3f}, full null range [{nlo:+.6f},{nhi:+.6f}]' if p is not None else ''
        print(f'{name}: D={D:+.6f} [{lo:+.6f},{hi:+.6f}], r={r:+.6f}{suffix}')
    print(f'Original-code comparator mean slope {np.mean([d["slope"] for d in data]):+.6f}, negative {sum(d["slope"]<0 for d in data)}/{len(data)}.')
    from scipy.signal import butter,sosfreqz
    _,h=sosfreqz(butter(2,.08,fs=10,output='sos'),worN=np.array([.2,.5]),fs=10)
    print(f'Zero-phase two-pass amplitude response: 0.2 Hz {abs(h[0])**2*100:.4f}%; 0.5 Hz {abs(h[1])**2*100:.4f}%.')
    if a.clock_091a:
        d=next(x for x in data if x['tag']=='sw15_091a'); print(f'sw15_091a click times after 6432 s corrected by −11.23 s; eligible windows {len(d["w"])}, original slope {d["slope"]:+.6f}. Depth does not independently calibrate this clock.')
if __name__=='__main__':
    main()
