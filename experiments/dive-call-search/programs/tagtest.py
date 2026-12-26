"""Plan 2, part A: what does a match say about direction? Patterns: calls going down. Matches: calls of other whales."""
from fp import *
d,C,S=tags();y=(d.vertical_ms>.2).to_numpy();w=d.whale.to_numpy();W=sorted(set(w));print(len(d),'calls',len(W),'whales, down',y.sum(),f'{y.mean():.0%}')
q=np.array([len(c)==5 and np.diff(c).min()>=.05 and np.diff(c).max()<=.125 and np.diff(c).std()/np.diff(c).mean()<=.25 for c in C]);print('quick fives',q.sum(),'down',y[q].sum(),'; others down',f'{y[~q].mean():.0%}')
fl=lambda s:np.zeros_like(s)
def one(s):return np.repeat(s.mean(0,keepdims=True),len(s),0)
from collections import OrderedDict
def sims(win,keep):
    J=np.stack([draw(c,s,win) for c,s in zip(C,S)]);u,p=prints(J,keep);Z=np.stack([(s-s.mean(1,keepdims=True)).mean(0) for s in S]);Z=(Z-Z.mean(1,keepdims=True))/Z.std(1,keepdims=True)
    return {'rhythm':p@p.T,'sound':Z@Z.T/32,'both':jac(u,u)}
def test(M):
    """score = share going down among the 15 most alike calls of the other whales, whales weigh the same; the test whale never helps"""
    o=np.full(len(d),np.nan)
    for h in W:
        i=np.flatnonzero(w==h);k=np.flatnonzero(w!=h);T=M[np.ix_(i,k)];r=np.argsort(-T,1)[:,:15];cnt=pd.Series(w[k]).value_counts();o[i]=(y[k][r].sum(1)+15*0+1*y[k].mean())/(16)
    return o
def auc(s,t):
    r=pd.Series(s).rank().to_numpy();n=t.sum();return (r[t].sum()-n*(n+1)/2)/(n*(~t).sum())
rg=np.random.default_rng(0);base=np.array([y[w!=h].mean() for h in w]);print('Brier, no pattern',((base-y)**2).mean().round(3),'| quick-five rule',((np.array([y[(w!=h)&(q==z)].mean() for h,z in zip(w,q)])-y)**2).mean().round(3))
for win in(.48,.64,.8,.96):
    for keep in(100,200,300):
        for nm,M in sims(win,keep).items():
            if keep!=200 and nm!='both':continue
            o=test(M);b=[]
            for _ in range(300):
                h=rg.choice(W,len(W));i=np.concatenate([np.flatnonzero(w==a) for a in h]);b.append(((o[i]-y[i])**2).mean()-((base[i]-y[i])**2).mean())
            wa=[auc(o[w==h],y[w==h]) for h in W if 5<=y[w==h].sum()<=(w==h).sum()-5];print(f'win {win} keep {keep} {nm:7s} Brier {((o-y)**2).mean():.3f} gain over none {-np.mean(b):.3f} [{-np.quantile(b,.975):.3f}, {-np.quantile(b,.025):.3f}] ordering inside a whale (AUC) {np.mean(wa):.2f} | not quick fives: Brier {((o-y)[~q]**2).mean():.3f} v {((base-y)[~q]**2).mean():.3f}')
o=test(sims(.64,200)['both']);print('calibration, both .64/200');c=pd.cut(o,[0,.2,.4,.6,.8,.9,1.01]);print(pd.DataFrame(dict(said=o,true=y,q=q)).groupby(c,observed=False).agg(calls=('true','size'),said=('said','mean'),true=('true','mean'),quick=('q','mean')).round(2))
