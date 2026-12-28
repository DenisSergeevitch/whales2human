import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,sets
R,bouts,bear=sets.tables(); S=sets.make(list(R.recording),bouts); dev=set(pd.read_csv('../gulf/dev.csv').recording); bad=[i for i,(r,c) in enumerate(S) if dev&{r,*c}]; ok=[i for i in range(len(S)) if i not in bad]
rng=np.random.default_rng(20261227); k=sorted(rng.choice(len(ok),70,replace=False)); T=[S[ok[i]] for i in k]; o=sets.rows(T,bouts,bear)
print('sets',len(S),'left out for development',len(bad),'drawn',len(T)); rec=sorted({r for r,c in T}|{q for r,c in T for q in c}); print('recordings',len(rec),'with a bout',sum(r in bouts for r in rec)); print('others in drawn recordings',np.bincount([x for _,x,_ in o]+[x for *_,y in o for x in y]))
pd.DataFrame([(i,r,q,q==r) for i,(r,c) in enumerate(T) for q in [r]+c],columns='set caller recording is_caller'.split()).to_csv('sets.csv',index=False)
pd.DataFrame(dict(recording=rec,deployment=['nec'+r[4:7] for r in rec])).to_csv('sample.csv',index=False); print('table odds in the drawn sets x%.3f'%sets.odds(o),sets.boot(o))
# development: 2022 only
R2,b2,a2=sets.tables((2022,)); L=[r for r,s in zip(R2.recording,R2.seconds) if s>400]; q=np.random.default_rng(20261228); yes=[r for r in L if r in b2]; no=[r for r in L if r not in b2 and len(a2.get(r,[]))>=2]; d=[yes[i] for i in sorted(q.choice(len(yes),8,replace=False))]+[no[i] for i in sorted(q.choice(len(no),4,replace=False))]
pd.DataFrame(dict(recording=d,deployment='nec511')).to_csv('dev.csv',index=False); print('development',len(d),[len(b2.get(r,[])) for r in d],[len(a2.get(r,[])) for r in d])
