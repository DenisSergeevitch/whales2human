"""Ideas 3 and 4: do others call more in the 10 s after than in the 10 s before a diving call, compared with the same whale's other calls?
python main.py power | real     Rules in PLAN.md. power never reads the real timing between a whale and the others: it first turns the others round."""
from tabs import *
from multiprocessing import Pool
W=10.;GAP=60.;MIN=5;Q=(.1,.25,.5)
def setup():
    d,o,al,b,n=tables();tags=sorted(d.tag.unique());K={t:i*1e6 for i,t in enumerate(tags)}
    d['x']=d.TsTo+d.tag.map(K);o['x']=o.TsTo+o.tag.map(K);al=al[al.tag.isin(tags)];ax=np.sort((al.TsTo+al.tag.map(K)).to_numpy())
    cut=np.r_[0,np.flatnonzero(np.diff(ax)>GAP)+1];lo=ax[cut];hi=ax[np.r_[cut[1:]-1,len(ax)-1]]
    ox=np.sort(o.x.to_numpy());bo=np.searchsorted(lo,ox,'right')-1
    des=[(r.start_s+K[r.tag],r.end_s+K[r.tag]) for r in b.itertuples() if r.phase in('descent','bottom') and r.tag in K]
    w,wn=pd.factorize(d.whale,sort=True);return dict(x=d.x.to_numpy(),fast=d.fast.to_numpy(),down=d.down.to_numpy(),w=w,wn=wn,enc=pd.factorize(d.enc)[0],en=pd.factorize(d.enc)[1],ox=ox,lo=lo[bo],L=(hi-lo)[bo]+4.,bo=bo,nb=len(lo),des=np.array(sorted(des)),d=d)
def turn(ox,G,g): return np.sort(G['lo']+(ox-G['lo']+(g.random(G['nb'])*1e5)[G['bo']])%G['L'])
def diff(x,ox,a=0.,z=W):
    f=lambda u,s:np.searchsorted(ox,u,s)
    after=f(x+z,'right')-f(x+a,'right');before=f(x-a,'left')-f(x-z,'left');return after,before
def groups(yes,no,w): return [k for k in np.unique(w) if (yes&(w==k)).sum()>=MIN and (no&(w==k)).sum()>=MIN]
def weights(yes,no,w,ks):
    A=np.zeros((len(ks),len(w)))
    for i,k in enumerate(ks): a,c=yes&(w==k),no&(w==k);A[i,a]=1/a.sum();A[i,c]=-1/c.sum()
    return A
def test(x,ox,A,G,g,n):
    s=A@np.subtract(*diff(x,ox));N=np.stack([A@np.subtract(*diff(x,turn(ox,G,g))) for _ in range(n)]);e=s-N.mean(0);m=N.mean(1);return e,s,N
def rule(e,N):
    """passed: mean over whales above chance (one-sided p .05) and still above 0 without each whale"""
    k=len(e);p=(1+(N.mean(1)>=(e+N.mean(0)).mean()).sum())/(len(N)+1);return p<=.05 and all((e.sum()-v)/(k-1)>0 for v in e),p
def world(a):
    """others turned round, then ordinary answers to every kind of call (20%, whales differ), others lost on the way down, and q more answers to diving calls"""
    kind,q,fade,seed=a;G=GG;g=np.random.default_rng(seed);ox=turn(G['ox'],G,g);nw=len(G['wn'])
    if fade:
        i=np.searchsorted(G['des'][:,0],ox,'right')-1;t=ox-G['des'][np.maximum(i,0),0];inn=(i>=0)&(ox<G['des'][np.maximum(i,0),1]);gone=inn&(g.random(len(ox))<1-np.exp(-t/150));ox0=ox.copy();ox0[gone]=-1e5-g.random(gone.sum())*1e4;ox=ox0
    base=np.clip(g.normal(.2,.1,nw),0,1);more=np.clip(g.normal(q,.5*q,nw),0,1) if q<1 else np.ones(nw)
    pr=base[G['w']]+(1-base[G['w']])*np.where(G['down'],more[G['w']],0) if q<1 else np.where(G['down'],1.,0.);hit=g.random(len(pr))<pr;ox=ox.copy()
    free=np.ones(len(ox),bool)
    for j in g.permutation(np.flatnonzero(hit)):       # an answer is an existing call within 30 s that comes 1 to 8 s after the start instead
        c=np.flatnonzero(free&(np.abs(ox-G['x'][j])<30))
        if len(c): i=g.choice(c);ox[i]=G['x'][j]+np.clip(g.lognormal(np.log(3),.5),1,8);free[i]=False
    G2=dict(G);keep=ox>0;s=np.argsort(ox[keep]);ox=ox[keep][s]
    bo=np.clip(np.searchsorted(G['ulo'],ox,'right')-1,0,None);G2.update(bo=bo,lo=G['ulo'][bo],L=G['uL'][bo])
    e,_,N=test(G['x'],ox,A,G2,g,200);ok,p=rule(e,N);e2,_,N2=test(G['x'],ox,B,G2,g,200);ok2,_=rule(e2,N2);return kind,q,fade,ok,ok2,e.mean(),e2.mean()
def init():
    global GG,A,B,ka,kb
    GG=setup();u=np.unique(GG['bo'],return_index=True)[1];ulo=np.full(GG['nb'],np.nan);uL=np.full(GG['nb'],np.nan);ax=GG
    ulo[GG['bo'][u]]=GG['lo'][u];uL[GG['bo'][u]]=GG['L'][u];ok=~np.isnan(ulo);m=np.cumsum(ok)-1;GG['bo']=m[GG['bo']];GG['nb']=ok.sum();GG['ulo']=ulo[ok];GG['uL']=uL[ok]
    d,f,w=GG['down'],GG['fast'],GG['w'];ka=groups(d,~d,w);kb=groups(d&f,d&~f,w);A=weights(d,~d,w,ka);B=weights(d&f,d&~f,w,kb)
if __name__=='__main__':
    init();G=GG;wn=G['wn'];print('diving against other calls:',[(wn[k],int((G['down']&(G['w']==k)).sum()),int((~G['down']&(G['w']==k)).sum())) for k in ka]);print('fast against slow on the way down:',[wn[k] for k in kb],'| stretches of calling',G['nb'])
    if sys.argv[1]=='power':
        J=[('nothing',0.,f,i) for f in(0,1) for i in range(400)]+[('real',q,f,1000+i) for q in Q for f in(0,1) for i in range(300)]+[('perfect',1.,0,5000+i) for i in range(200)]
        with Pool(4,init) as p:r=pd.DataFrame(p.map(world,J,chunksize=10),columns='kind q fade passed passed_fast mean mean_fast'.split())
        print(r.groupby(['kind','q','fade'])[['passed','passed_fast','mean','mean_fast']].mean().round(3).to_string());print('spread of the mean between worlds with nothing',r[r.kind=='nothing'].groupby('fade')[['mean','mean_fast']].std().round(3).to_string())
    if sys.argv[1]=='real':
        g=np.random.default_rng(1);x,ox=G['x'],G['ox']
        def show(name,M,ks,x=x):
            e,s,N=test(x,ox,M,G,g,4000);ok,p=rule(e,N);bs=np.array([e[g.integers(len(e),size=len(e))].mean() for _ in range(4000)]);two=(1+(np.abs(N.mean(1)-N.mean())>=abs(e.mean())).sum())/4001
            print(f"\n{name}: mean {s.mean():+.3f}, turned {N.mean():+.3f}, above chance {e.mean():+.3f} (whales drawn anew {np.quantile(bs,.025):+.3f} to {np.quantile(bs,.975):+.3f}); chance spread {N.mean(1).std():.3f}; one-sided p {p:.4f}, two-sided {two:.4f}; passed {ok}");print('  by whale',{wn[k]:round(v,2) for k,v in zip(ks,e)});print('  without each whale',{wn[k]:round((e.sum()-v)/(len(e)-1),3) for k,v in zip(ks,e)});return e
        show('MAIN diving minus other calls',A,ka);show('fast minus slow on the way down',B,kb)
        d,f,w,E=G['down'],G['fast'],G['w'],G['enc']
        print('\nwithout each day');[print('  ',G['en'][k],len(kk),round(test(x,ox,weights(d&(E!=k),~d&(E!=k),w,kk),G,g,500)[0].mean(),3)) for k in np.unique(E) for kk in [groups(d&(E!=k),~d&(E!=k),w)]]
        a,c=diff(x,ox);print('\nothers per call, before and after, whales once');[print(f'  {nm:10s} before {np.mean([c[m&(w==k)].mean() for k in ka if (m&(w==k)).any()]):.2f} after {np.mean([a[m&(w==k)].mean() for k in ka if (m&(w==k)).any()]):.2f}') for nm,m in(('diving',d),('other',~d))]
        a2,c2=diff(x,ox,10.,30.);v=A@((a-c)-(a2-c2)/8.);print(f'\ntrend taken off (counts at 10 to 30 s, divided by 8): {v.mean():+.3f}, whales up {(v>0).sum()} of {len(v)}')
        for z in(5.,20.):aa,cc=diff(x,ox,0.,z);v=A@(aa-cc);print(f'window {z:.0f} s: raw {v.mean():+.3f}, whales up {(v>0).sum()} of {len(v)}')
