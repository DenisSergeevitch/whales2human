"""Do patterns beat the known fast-start rule (W02, T-1947: first five clicks under 0.5 s)? Other whale and other day only."""
src=open('tagtest2.py').read();exec(src[:src.index('rg=np.random.default_rng(1)')])
f5=np.array([c[4] if len(c)>=5 else np.nan for c in C]);has=~np.isnan(f5);fast=f5<.5;n5=has.sum();print('calls with 5+ clicks',n5,'| fast',fast.sum(),'down',f'{y[fast].mean():.1%}','| slower',(has&~fast).sum(),'down',f'{y[has&~fast].mean():.1%}','| under 5 clicks',(~has).sum(),'down',f'{y[~has].mean():.1%}')
g=np.where(~has,2,np.where(fast,1,0));rule=np.array([(y[(w!=a)&(day!=b)&(g==c)].sum()+.4)/(((w!=a)&(day!=b)&(g==c)).sum()+1) for a,b,c in zip(w,day,g)])
# smooth version of the rule: share down among 15 nearest first-five times
near=np.full(len(d),np.nan)
for i in range(len(d)):
    k=np.flatnonzero((w!=w[i])&(day!=day[i])&(has==has[i]));z=np.abs(f5[k]-f5[i]) if has[i] else np.abs(np.array([C[j][-1] for j in k])-C[i][-1]);r=k[np.argsort(z)[:15]];near[i]=(y[r].sum()+.4)/16
S0=sims(.8,200);O={k:test2(M) for k,M in S0.items()};O['mix']=.5*O['both']+.5*near;rg=np.random.default_rng(2)
E=dict(rule=rule,first5_time=near,**O);print('Brier all',{k:round(((v-y)**2).mean(),3) for k,v in E.items()});print('Brier 5+ clicks',{k:round(((v-y)**2)[has].mean(),3) for k,v in E.items()});print('Brier fast only',{k:round(((v-y)**2)[fast].mean(),3) for k,v in E.items()},'slower only',{k:round(((v-y)**2)[has&~fast].mean(),3) for k,v in E.items()})
for a in('rule','first5_time'):
    e=(E[a]-y)**2-(O['both']-y)**2;b=[];
    for _ in range(3000):i=np.concatenate([np.flatnonzero(w==q) for q in rg.choice(W,len(W))]);b.append(e[i].mean())
    print('pattern better than',a,e.mean().round(4),np.percentile(b,[2.5,97.5]).round(4))
h=O['both']>=.9;print('said 90%+',h.sum(),'true',f'{y[h].mean():.1%}','| of these fast',(h&fast).sum(),f'{y[h&fast].mean():.1%}','not fast',(h&~fast).sum(),(f'{y[h&~fast].mean():.1%}' if (h&~fast).any() else ''),'| fast but not said',(fast&~h).sum(),f'{y[fast&~h].mean():.1%}')
print('caught: pattern',f'{y[h].sum()/y.sum():.0%}','rule',f'{y[fast].sum()/y.sum():.0%}');s=has&~fast;print('inside slower calls, ordering AUC by whale:',{a:round(auc(O['both'][s&(w==a)],y[s&(w==a)]),2) for a in W if 4<=y[s&(w==a)].sum()<=(s&(w==a)).sum()-4},'; rhythm only',{a:round(auc(O['rhythm'][s&(w==a)],y[s&(w==a)]),2) for a in W if 4<=y[s&(w==a)].sum()<=(s&(w==a)).sum()-4})
