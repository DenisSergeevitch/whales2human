"""gate 2: made-up seasons through the whole of my program. usage: gate_world.py kind first last out.csv"""
import sys,time,json,warnings; import numpy as np,pandas as pd,pipeline as P,world,score,geom,widen
warnings.simplefilter('ignore',RuntimeWarning)
def names():
    B=pd.read_csv('../data/blake-files.csv'); return [f.split('/')[-1] for f in B.file],[298. if b<13e6 else 538. for b in B.bytes]
def make(kind,seed):
    N,dur=names(); kind,_,tilt=kind.partition('+'); bent=tilt=='bent'; stay=tilt=='stay'; tilt='' if bent or stay else tilt; W,tru=world.season(N,dur,kind,seed,stay); S,sh,n=P.shape([w[0] for w in W.values()]); Z={k:P.good(*w[0][:3],S) for k,w in W.items()}
    big=[k for k in W if len(Z[k][0])>=100]; up,A,h=P.vertical([Z[k] for k in big[::max(1,len(big)//60)]],868.); D=[]
    if tilt: F=geom.frame(up); a=np.random.default_rng(seed).uniform(0,2*np.pi); up=F[2]+np.tan(np.radians(float(tilt)))*(np.cos(a)*F[0]+np.sin(a)*F[1]); up/=np.linalg.norm(up)   # upright wrong by so many degrees
    for k,du in zip(N,dur):
        t,u=Z[k]
        if len(t)<=50: continue
        r=P.recording(t,u,up,868.,du,bent=bent)
        if len(r['W']): D.append({**P.tag(k),**r,'truth':W[k]})
    return P.join(D,N),W,up,h,tru
def true_score(D,R):
    """the same pair-minutes with the places and the course that were made up; and the error of each measured place"""
    o=[];w=[];e=[]
    for n,a,b,k,p,q in R:
        f=D[n]; c,tr,(G,_),who=f['truth']; z=[]
        for x,m in ((a,p),(b,q)):
            i=np.searchsorted(c[0],f['tracks'][x]); i=np.clip(i,0,len(who)-1); v=who[i]; v=v[v>=0]
            if len(v)==0: break
            j=np.bincount(v).argmax(); X=tr[j][0](30.*k+15); z.append(X[0]+1j*X[1]); e.append((abs(m),abs(z[-1]),X[2],f['W'][x][k,4],(v==j).mean()))
        if len(z)<2: continue
        g=G[0]+1j*G[1]; o.append(float(score.c2(np.array([(z[0]-z[1])*np.conj(g)/abs(g)]))[0])); w.append(abs(g)**2)
    o,w=np.array(o),np.array(w); return (o*w).sum()/w.sum(),np.array(e)
if __name__=='__main__':
    kind,a,b,dst=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; out=[]
    for seed in range(a,b):
        t0=time.time(); D,W,up,h,tru=make(kind,seed); R=score.rows(D); r=dict(kind=kind,seed=seed,recordings=len(D),whales=sum(len(d['W']) for d in D),pairs=int(sum(np.triu(d['apart']).sum() for d in D)),minutes=len(R),lean=h[-1][5]); ts,e=true_score(D,R); r['true']=ts; x=np.log(e[:,0]/e[:,1]); r.update(range_bias=np.median(x),range_sd=1.4826*np.median(np.abs(x-np.median(x))),range_far=np.mean(np.abs(x)>.3),depth_bias=np.nanmedian(e[:,3]-e[:,2]),depth_sd=1.4826*np.nanmedian(np.abs(e[:,3]-e[:,2]-np.nanmedian(e[:,3]-e[:,2]))),mixed=np.mean(e[:,4]<.8))
        for q,how in zip(('all','others','other_recs'),score.HOW):
            o=score.rank(D,how,R,B=1000)
            if o is None: continue
            for m in ('real','turned','beyond','strangers','less'): r.update({f'{q}_{m}':o[m]['value'],f'{q}_{m}_lo':o[m]['lo'],f'{q}_{m}_hi':o[m]['hi'],f'{q}_{m}_f':fw}) if m!='real' else (fw:=widen.wide(o['real'],o['day'],o['w'])[2],r.update({f'{q}_{m}':o[m]['value'],f'{q}_{m}_lo':o[m]['lo'],f'{q}_{m}_hi':o[m]['hi'],f'{q}_{m}_f':fw,f'{q}_eff':o['real']['eff']}))
        s=score.shared(D,B=1000)
        fw=widen.wide(s['real'],s['day'],np.ones(s['n']))[2]
        for m in ('real','free','less'): r.update({f'depth_{m}':s[m]['value'],f'depth_{m}_lo':s[m]['lo'],f'depth_{m}_hi':s[m]['hi'],f'depth_{m}_f':fw})
        v=np.concatenate([w for d in D for w in d['W']]); r.update(speed_error=np.nanmedian(v[:,1]),range_25=np.nanpercentile(v[:,3],25),range_50=np.nanmedian(v[:,3]),range_75=np.nanpercentile(v[:,3],75))
        r['sec']=time.time()-t0; out.append(r); pd.DataFrame(out).to_csv(dst,index=False)
