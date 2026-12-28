"""odds from my counts less odds from the table's, with weeks drawn again as in audience.py (same seed), and the mean and median of the chance share.
usage: difference.py prefix (reads prefix-audience.csv, prefix-target4.csv)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
def odds(o):
    f=lambda b:-sum(b*x-np.log(np.exp(b*x)+sum(np.exp(b*y) for y in c)) for _,x,c in o); return np.exp(minimize_scalar(f,bounds=(-2,2),method='bounded').x)
p=sys.argv[1]; S=pd.read_csv(p+'-audience.csv')
O=lambda c:[(g.caller.iloc[0],int(g[c][g.is_caller].iloc[0]),g[c][~g.is_caller].astype(int).tolist()) for _,g in S.groupby('set')]; t,m=O('table'),O('mine')
wk=np.array([(pd.to_datetime(r.split('.')[1][:8])-pd.Timestamp('1970-01-01')).days//7 for r,*_ in t]); u=np.unique(wk); rng=np.random.default_rng(2); B=[]
for _ in range(1000):
    i=np.concatenate([np.where(wk==w)[0] for w in rng.choice(u,len(u))]); B.append((odds([t[k] for k in i]),odds([m[k] for k in i])))
B=np.array(B); d=np.percentile(B[:,1]-B[:,0],[2.5,97.5]); r=np.percentile(B[:,1]/B[:,0],[2.5,97.5])
print('odds x%.3f from mine, x%.3f from the table; difference %.3f (%.3f to %.3f); ratio %.3f (%.3f to %.3f)'%(odds(m),odds(t),odds(m)-odds(t),*d,odds(m)/odds(t),*r))
T=pd.read_csv(p+'-target4.csv'); print('share of beats: mean %.3f median %.3f; chance elsewhere: mean %.3f median %.3f; same direction, other times: mean %.3f median %.3f'%tuple(x for c in ('share','chance','same') for x in (T[c].mean(),T[c].median())))
