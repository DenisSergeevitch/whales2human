"""After part A: other whale AND other day only; both v rhythm, whales redrawn; which calls beyond the quick five."""
exec(open('tagtest.py').read().split("rg=np.random")[0])
day=pd.factorize(d.tag.str.extract(r'sw(\d+)')[0])[0]
def test2(M,strict=True):
    o=np.full(len(d),np.nan)
    for i in range(len(d)):
        k=np.flatnonzero((w!=w[i])&((day!=day[i])|(not strict)));r=k[np.argsort(-M[i,k])[:15]];o[i]=(y[r].sum()+y[k].mean())/16
    return o
rg=np.random.default_rng(1)
for win in(.64,.8):
    s=sims(win,200);O={k:test2(M) for k,M in s.items()};e={k:(o-y)**2 for k,o in O.items()};b=[]
    for _ in range(3000):i=np.concatenate([np.flatnonzero(w==a) for a in rg.choice(W,len(W))]);b.append((e['rhythm'][i]-e['both'][i]).mean())
    print(win,'other day too: Brier',{k:round(v.mean(),3) for k,v in e.items()},'sound adds to rhythm',np.mean(b).round(3),np.percentile(b,[2.5,97.5]).round(3))
    o=O['both'];h=o>=.9;print('  said 90%+:',h.sum(),'true',f'{y[h].mean():.1%}','; without quick fives',(h&~q).sum(),f'{y[h&~q].mean():.1%}','; share of all dives caught',f'{y[h].sum()/y.sum():.0%}','v quick five',f'{y[q].sum()/y.sum():.0%}')
    print('  by whale',{a:(int((h&(w==a)).sum()),round(float(y[h&(w==a)].mean()),2)) for a in W if (h&(w==a)).sum()})
    print('  types of the new ones',d[h&~q].guy_coda_type.value_counts().head(8).to_dict(),'| clicks',d[h&~q].nClicks.value_counts().to_dict())
