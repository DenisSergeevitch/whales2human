"""the chain on the made-up recordings. usage: made.py dir seed   prints whales found, bearing errors, score, and how pairs 12 to 20 degrees apart fare"""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,track,twins
from chain import turn
def one(f,U=None):
    z=dict(np.load(f)); return z
def day(i): return f'day{i//3:02d}'
if __name__=='__main__':
    d=sys.argv[1]; kinds=sys.argv[2].split(',')
    for kind in kinds:
        fs=sorted(glob.glob(f'{d}/{kind}-*.npz')); T=[];M=[];C={}; lost=[]; close=[]; err=[]; nt=nf=0; turns={}
        for i,f in enumerate(fs):
            z=dict(np.load(f)); S,up,info=chain.array([z]) if False else (track.S0*1.,np.array([1.,0,0]),{})  # shape from all below
            M.append(z)
        G=[M[k::3] for k in range(3)]; ARR=[chain.array(M[k*len(M)//2:(k+1)*len(M)//2])[:2] for k in range(0)]
        for i,(f,z) in enumerate(zip(fs,M)):
            S,up,_=chain.array([z]); R,c=chain.whales(z,S,up); rec=f'{kind}{i:03d}'; turns[rec]=float(z['turn']); T+=[(rec,day(i),*x) for x in R]; C.update({f'{rec}|{w}':x for w,x in c.items()})
            q=pd.DataFrame(z['truth'],columns='k second b n'.split()); mine=pd.DataFrame(R,columns='w second b n'.split()); mm=q.merge(mine,on='second',suffixes=('','_m'))
            # one turn for the recording (its axes are not known), from all windows; mirror cannot arise here
            if not len(mm): continue
            rots=np.arange(-180,180.); sc=[np.clip(1-np.abs(turn(mm.b-mm.b_m-r))/6,0,1).sum() for r in rots]; r0=rots[int(np.argmax(sc))]; e=turn(mm.b-mm.b_m-r0); r0+=np.median(e[np.abs(e)<5]); mine['b']+=r0
            for k,g in q[q.n>=12].groupby('k'):
                if len(g)<5 or g.second.max()-g.second.min()<120: continue
                nt+=1; h=g.merge(mine,on='second',suffixes=('','_m')); h['e']=turn(h.b_m-h.b); h=h[np.abs(h.e)<4]; got=h.groupby('w').size(); ok=len(got) and got.max()>=.5*len(g); nf+=ok
                if ok: err+=list(h.e[h.w==got.idxmax()])
            if kind=='close':
                a,b=[q[(q.k==k)&(q.n>=12)] for k in (0,1)]; j=a.merge(b,on='second')
                if len(j)>=5:
                    ap=abs(float(np.median(turn(j.b_x-j.b_y)))); w=[]
                    for g in (a,b): h=g[g.second.isin(j.second)].merge(mine,on='second',suffixes=('','_m')); h['e']=np.abs(turn(h.b_m-h.b)); h=h[h.e<4]; w.append(h.groupby('w').size().idxmax() if len(h)>=.5*len(j) else None)
                    close.append((ap,w[0] is not None,w[1] is not None,w[0]!=w[1]))
        T=pd.DataFrame(T,columns='recording station_day whale second bearing n'.split()); P=chain.pairs(T); s=lambda P:P.v.sum()/P.v.abs().sum() if len(P) else np.nan; e=np.abs(err)
        a=[]
        for _ in range(500): dd=np.random.default_rng(_).choice(P.station_day.unique() if 'station_day' in P else P.day.unique(),P.day.nunique()); g=P.groupby('day').v.agg(['sum',lambda x:x.abs().sum()]); g=g.loc[dd].sum(); a.append(g.iloc[0]/g.iloc[1])
        n=P.apart.abs(); print(f"{kind}: {len(fs)} recordings, whales {nt}, found {nf} ({nf/max(nt,1):.0%}), tracks {T.groupby(['recording','whale']).ngroups}, bearing error half within {np.median(e):.2f}, 95% within {np.quantile(e,.95):.1f} deg | score {s(P):+.2f} ({np.quantile(a,.025):+.2f} to {np.quantile(a,.975):+.2f}) {len(P)} pairs; 12-20 deg {s(P[n<20]):+.2f} ({(n<20).sum()}), 20+ {s(P[n>=20]):+.2f}; plain product same side {(P.za*P.zb)[n<90].sum()/(P.za*P.zb)[n<90].abs().sum():+.2f}, across {(P.za*P.zb)[n>90].sum()/max((P.za*P.zb)[n>90].abs().sum(),1e-9):+.2f} ({(n>90).sum()})")
        far=P[(P.ka-P.kb).abs()>2*np.hypot(P.ea,P.eb)]; print(f"   rates differ by over two errors in {len(far)/len(P):.0%} of pairs; rests go together r {P.ruv.sum()/np.sqrt(P.ruu.sum()*P.rvv.sum()):+.2f}")
        if kind in ('twice','none'):
            t=pd.Series([twins.told(*twins.tie(C[f'{r.recording}|{r.a}'][:,0],C[f'{r.recording}|{r.b}'][:,0])) for r in P.itertuples()]); print('   told:',t.value_counts().to_dict())
        if close: c=pd.DataFrame(close,columns='apart one two apart_tracks'.split()); print(f"   pairs 12 to 20 degrees apart: {len(c)}, both found {(c.one&c.two).sum()}, as two tracks {(c.one&c.two&c.apart_tracks).sum()}")
