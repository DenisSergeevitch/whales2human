"""Ideas 3 and 4, the score that counts (rules in PLAN.md).   python final.py power | real
Gate 1: other whales' call starts in the 4 s AFTER a diving call against the same whale's other calls, each less its own chance (others turned round inside their stretch of calling).
Gate 2: the same with after minus before, 10 s. Only both together are called an answer."""
import main as M;from main import *;from choose import add
MIN=5
def init2():
    M.init();global G,A,v,ks;G=M.GG;w,d=G['w'],G['down'];ks=groups(d,~d,w);A=weights(d,~d,w,ks);v=np.sqrt([1/(1/(d&(w==k)).sum()+1/(~d&(w==k)).sum()) for k in ks]);v=v/v.sum()
def gate(c,how,A=None,v=None):
    A=globals()['A'] if A is None else A;v=globals()['v'] if v is None else v;Y=np.stack([p if how=='after' else r if how=='before' else p-r for p,r in c]).astype(float);S=Y@A.T;N=S[1:];e=S[0]-N.mean(0);t=N@v;p=(1+(t>=S[0]@v).sum())/len(S);lo=np.array([(e@v-e[i]*v[i])/(1-v[i]) for i in range(len(e))]);return dict(e=e,m=e@v,equal=e.mean(),p=p,two=(1+(np.abs(t-t.mean())>=abs(e@v)).sum())/len(S),sd=t.std(),lo=lo,ok=bool(p<=.05 and lo.min()>0 and e.mean()>0))
def cs(x,T,z):return [diff(x,o,0.,z) for o in T]
def verdict(x,T):
    a=gate(cs(x,T,4.),'after');b=gate(cs(x,T,10.),'after-before');return a,b,'answer' if a['ok'] and b['ok'] else 'more after, but not shown to be an answer' if a['ok'] else 'none seen'
def world2(a):
    kind,q,fade,seed=a;g=np.random.default_rng(seed);ox=add(turn(G['ox'],G,g),q if kind!='mood' else 0.,fade,g,G)
    if kind=='mood':h=np.flatnonzero(G['down']&(g.random(len(G['x']))<2*q));ox=np.sort(np.r_[ox,G['x'][h]+g.choice([-1,1],len(h))*np.clip(g.lognormal(np.log(3),.5,len(h)),1,8)])
    bo=np.clip(np.searchsorted(G['ulo'],ox,'right')-1,0,None);G2=dict(G,bo=bo,lo=G['ulo'][bo],L=G['uL'][bo]);a_,b_,o=verdict(G['x'],[ox]+[turn(ox,G2,g) for _ in range(200)]);return kind,q,fade,a_['ok'],o=='answer',a_['m'],b_['m']
if __name__=='__main__':
    init2();wn=G['wn'];print('weights',{wn[k]:round(x,2) for k,x in zip(ks,v)})
    if sys.argv[1]=='power':
        J=[('nothing',0.,f,i) for f in(0,1) for i in range(800)]+[(k,q,f,9000+i) for k,q in(('mood',.25),('answer',.1),('answer',.25),('answer',.5),('answer',1.)) for f in(0,1) for i in range(250)]
        with Pool(int(os.environ.get("N","4")),init2) as p:r=pd.DataFrame(p.map(world2,J,chunksize=10),columns='kind q fade gate1 both after_4s after_minus_before'.split())
        print(r.groupby(['kind','q','fade'])[['gate1','both','after_4s','after_minus_before']].mean().round(3).to_string())
    if sys.argv[1]=='real':
        g=np.random.default_rng(1);x,ox=G['x'],G['ox'];T=[ox]+[turn(ox,G,g) for _ in range(4000)];a,b,o=verdict(x,T);print('VERDICT:',o)
        def show(n,r,ks=ks,v=v):
            i=g.integers(len(ks),size=(4000,len(ks)));bs=(r['e'][i]*v[i]).sum(1)/v[i].sum(1);print(f"\n{n}: {r['m']:+.3f} more calls of others for each diving call (whales anew {np.quantile(bs,.025):+.3f} to {np.quantile(bs,.975):+.3f}; chance spread {r['sd']:.3f}); one-sided p {r['p']:.4f}, two-sided {r['two']:.4f}; whales alike {r['equal']:+.3f}; whales up {(r['e']>0).sum()} of {len(ks)}; without each whale {r['lo'].min():+.3f} to {r['lo'].max():+.3f}; passed {r['ok']}\n  ",{wn[k]:round(float(z),2) for k,z in zip(ks,r['e'])})
        show('gate 1, 4 s after',a);show('gate 2, 10 s after minus 10 s before',b);show('4 s BEFORE (nobody can answer a call not yet made)',gate(cs(x,T,4.),'before'))
        d,f,w,E=G['down'],G['fast'],G['w'],G['enc'];C=cs(x,T[:1001],4.);print('\ngate 1 without each day',end=' ')
        for k in np.unique(E):
            y=d&(E!=k);n=~d&(E!=k);kk=groups(y,n,w);vv=np.sqrt([1/(1/(y&(w==h)).sum()+1/(n&(w==h)).sum()) for h in kk]);print(G['en'][k],round(gate(C,'after',weights(y,n,w,kk),vv/vv.sum())['m'],3),end=' | ')
        kk=groups(d&f,d&~f,w);vv=np.ones(len(kk))/len(kk);show('\nno power, for the record: fast against slow, both on the way down, 4 s after',gate(C,'after',weights(d&f,d&~f,w,kk),vv),kk,vv)
        aa,cc=diff(x,ox,0.,4.);print('\nothers per call in 4 s, plain counts');[print(f'  {nm}: before {cc[m].mean():.2f} after {aa[m].mean():.2f}, by chance {np.mean([p[m].mean() for p,_ in C[1:]]):.2f}, {m.sum()} calls') for nm,m in(('diving',d&np.isin(w,ks)),('other',~d&np.isin(w,ks)))]
