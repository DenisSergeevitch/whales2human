"""Choose a better score for ideas 3 and 4 on made-up answers only (others turned round first, so the real timing is never read)."""
import main as M;from main import *
def init2():
    M.init();global G,V;G=M.GG;x,w,d=G['x'],G['w'],G['down'];ub=np.searchsorted(G['ulo'],x,'right')-1;inn=(ub>=0)&(x<=G['ulo'][np.clip(ub,0,None)]+G['uL'][np.clip(ub,0,None)]);cnt=np.bincount(G['bo'],minlength=G['nb']);G['el']=inn&(cnt[np.clip(ub,0,None)]>=5)
    V={}
    for mn in(5,10):
        for sel in('all','company'):
            e=G['el'] if sel=='company' else np.ones(len(w),bool);ks=[k for k in np.unique(w) if (d&e&(w==k)).sum()>=mn and (~d&e&(w==k)).sum()>=mn];A=weights(d&e,~d&e,w,ks);n=np.array([1/(1/(d&e&(w==k)).sum()+1/(~d&e&(w==k)).sum()) for k in ks])
            for wt in('equal','root'):v=np.ones(len(ks)) if wt=='equal' else np.sqrt(n);V[(mn,sel,wt)]=(A,v/v.sum())
def add(ox,q,fade,g,G):
    nw=len(G['wn']);x=G['x']
    if fade:
        i=np.maximum(np.searchsorted(G['des'][:,0],ox,'right')-1,0);t=ox-G['des'][i,0];inn=(t>=0)&(ox<G['des'][i,1]);ox=ox[~(inn&(g.random(len(ox))<1-np.exp(-t/150)))]
    b=np.clip(g.normal(.1,.05,nw),0,1)[G['w']];m=(np.clip(g.normal(q,.5*q,nw),0,1) if q<1 else np.ones(nw))[G['w']];hit=g.random(len(x))<b;h2=G['down']&(g.random(len(x))<m)
    f=lambda h:x[h]+np.clip(g.lognormal(np.log(3),.5,h.sum()),1,8);return np.sort(np.r_[ox,f(hit),f(h2)])
def world2(a):
    q,fade,seed=a;g=np.random.default_rng(seed);ox=add(turn(G['ox'],G,g),q,fade,g,G);bo=np.clip(np.searchsorted(G['ulo'],ox,'right')-1,0,None);G2=dict(G,bo=bo,lo=G['ulo'][bo],L=G['uL'][bo]);T=[turn(ox,G2,g) for _ in range(150)];out={}
    for z in(4.,6.,10.):
        c=[diff(G['x'],o,0.,z) for o in [ox]+T]
        for how in('after','after-before'):
            Y=np.stack([p if how=='after' else p-r for p,r in c]).astype(float)
            for k,(A,v) in V.items():
                S=Y@A.T;e=S[0]-S[1:].mean(0);t=S[1:]@v;p=(1+(t>=S[0]@v).sum())/151;lo=[(e@v-e[i]*v[i])/(1-v[i]) for i in range(len(e))];out[(how,z)+k]=p<=.05 and min(lo)>0
    return q,fade,out
if __name__=='__main__':
    init2();print({k:(len(v[1]),round(v[1].max(),2)) for k,v in V.items()},'calls with company',G['el'].sum(),'diving',(G['el']&G['down']).sum())
    J=[(0.,f,i) for f in(0,1) for i in range(150)]+[(q,f,1000+i) for q in(.1,.25,.5,1.) for f in(0,1) for i in range(100)]
    with Pool(4,init2) as p:R_=p.map(world2,J,chunksize=5)
    r=pd.DataFrame([dict(q=q,fade=f,score=k,ok=v) for q,f,o in R_ for k,v in o.items()]);print(r.pivot_table(index='score',columns=['q','fade'],values='ok').round(2).to_string())
