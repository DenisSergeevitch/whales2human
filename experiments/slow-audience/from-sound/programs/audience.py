"""whales more than 90 degrees from the listed slow clicks in every recording of the drawn sets: the table's count against mine, and the odds from both. usage: audience.py prefix (after compare.py)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,sets
p=sys.argv[1]; S=pd.read_csv('sets.csv'); R,tb,ta=sets.tables(); C=pd.read_csv(p+'-whales-turned.csv'); mine={r:g.b.tolist() for r,g in C.groupby('recording')}; D=sets.D
n=lambda W,q,k:sum(all(D(b,x)>90 for x in k) for b in W.get(q,[])); S['table']=[n(ta,q,tb[c]) for q,c in zip(S.recording,S.caller)]; S['mine']=[n(mine,q,tb[c]) for q,c in zip(S.recording,S.caller)]
print(f'{len(S)} recordings in {S.set.nunique()} sets; others: table {S.table.mean():.2f}, mine {S.mine.mean():.2f}, middle difference {(S.mine-S.table).median():+.0f}, mean {(S.mine-S.table).mean():+.2f}, r {S.table.corr(S.mine):.2f}; equal {np.mean(S.mine==S.table):.0%}, within one {np.mean(abs(S.mine-S.table)<=1):.0%}')
for a,b in ((0,1),(2,2),(3,99)): g=S[(S.table>=a)&(S.table<=b)]; print(f'  table {a}-{b}: {len(g)} recordings, mine less table {np.mean(g.mine-g.table):+.2f}')
print('  with slow clicks %+.2f, comparison %+.2f'%tuple((S.mine-S.table).groupby(~S.is_caller).mean()))
O=lambda c:[(g.caller.iloc[0],int(g[c][g.is_caller].iloc[0]),g[c][~g.is_caller].astype(int).tolist()) for _,g in S.groupby('set')]; t,m=O('table'),O('mine'); wk=np.array([(pd.to_datetime(r.split('.')[1][:8])-pd.Timestamp('1970-01-01')).days//7 for r,*_ in t]); u=np.unique(wk); rng=np.random.default_rng(2); B=[]
for _ in range(1000):
    i=np.concatenate([np.where(wk==w)[0] for w in rng.choice(u,len(u))]); B.append((sets.odds([t[k] for k in i]),sets.odds([m[k] for k in i])))
B=np.array(B); q=lambda x:'(%.2f to %.2f)'%tuple(np.percentile(x,[2.5,97.5])); print(f'odds on the drawn sets, {len(u)} weeks: table x{sets.odds(t):.2f} {q(B[:,0])}, mine x{sets.odds(m):.2f} {q(B[:,1])}, mine/table x{sets.odds(m)/sets.odds(t):.2f} {q(B[:,1]/B[:,0])}')
S.to_csv(p+'-audience.csv',index=False)
