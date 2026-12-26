"""Boats against boats by day, S28V. Needs pandas and openpyxl. python3 boats.py S28V.xlsx
Tag files (names starting sw) and years from 2018 are left out of the main count. The number of whales named in a file name is read by a rough rule, a sample is printed."""
import pandas as pd,numpy as np,re,warnings;warnings.filterwarnings('ignore')
import sys;rg=np.random.default_rng(1);g=['ICI1','ICI2','ICI3','ICI4']
C=pd.read_excel(sys.argv[1],sheet_name='FULL',dtype=str);C[g]=C[g].astype(float);C['n']=C.NumClicks.astype(float);C['Y']=C.Year.astype(int);C['day']=C.Year+'-'+C.Month+'-'+C.Day
C=C[(C.n==5)&(C[g]>0).all(axis=1)].copy();G=C[g].to_numpy()
C['e']=(G.min(1)>=.05)&(G.max(1)<=.125)&(G.std(1)/G.mean(1)<=.25)&(G[:,2:].sum(1)<=.9*G[:,:2].sum(1))
r=G/G.sum(1)[:,None];C['b']=(r[:,0]>.28)&(r[:,1]>.28)&(r[:,2]<.2)&(r[:,3]<.2)
C['tag']=C.REC.astype(str).str.lower().str.startswith('sw')
def names(s):
    p=[x for x in re.split(r'[-_]',str(s)) if re.fullmatch(r"V\w{0,3}|N\d\w?|[A-Za-z]{3,10}\d?",x)]
    return len([x for x in p if not re.match(r'(?i)dom|proc|part|edit|codas?|mar|may|jan|feb|apr|stereo|routine$|lr|dswp|unid|calf',x)])
C['nm']=C.REC.map(names)
def days(x):return x.groupby('day').agg(five=('e','size'),e=('e','sum'),b=('b','sum'),Y=('Y','first'))
def run(name,x,m=10):
    d=days(x);d=d[d.b>=m];o=d[d.Y<1996];w=d[(d.Y>=1996)];f=lambda z:(z.e.sum()/max(z.b.sum(),1),(z.e>0).mean())
    a,b=f(o),f(w);v=np.r_[o.index,w.index];k=len(o);D=d.loc[v];e=D.e.to_numpy();bb=D.b.to_numpy();s=np.array([e[p].sum()/bb[p].sum() for p in (rg.permutation(len(v))[:k] for _ in range(10000))]);s2=np.array([(e[p]>0).sum() for p in (rg.permutation(len(v))[:k] for _ in range(10000))])
    print(f"{name}\n  old    {len(o):2d} days, five-click {o.five.sum()}, badge {o.b.sum()}, exact {o.e.sum()} on {(o.e>0).sum()} days ({a[0]:.3f} per badge)\n  modern {len(w):2d} days, five-click {w.five.sum()}, badge {w.b.sum()}, exact {w.e.sum()} on {(w.e>0).sum()} days ({b[0]:.3f} per badge)\n  shuffled days: rate as low p {(1+(s<=a[0]+1e-12).sum())/10001:.4f}, days with one as few p {(1+(s2<=(o.e>0).sum()).sum())/10001:.4f}")
    return d
D=C[C.LocName=='DOM'];B=D[~D.tag&(D.Y<2018)]
d=run('MAIN boats, Dominica, to 2017',B);run('named whales three or fewer left out',B[(B.Y<1996)|(B.nm==0)|(B.nm>3)]);run('only recordings with no name at all',B[(B.Y<1996)|(B.nm==0)]);run('all modern, tags and later years in',D)
print('\nmodern boat days');print(d[d.Y>1996].to_string());print('\nnames read from a sample');print(C[(C.Y>2000)&~C.tag&(C.Y<2018)].drop_duplicates('REC')[['REC','nm']].sample(14,random_state=1).to_string())
O=C[C.Y<1996];G=O[g].to_numpy();ex=lambda G:((G.min(1)>=.05)&(G.max(1)<=.125)&(G.std(1)/G.mean(1)<=.25)&(G[:,2:].sum(1)<=.9*G[:,:2].sum(1))).sum()
s=[ex(rg.permuted(G,axis=1)) for _ in range(2000)];print('\nold, all places: exact',ex(G),'mirror',ex(G[:,::-1]),'shuffled mean',np.mean(s),'p',(1+sum(np.array(s)>=ex(G)))/2001)
