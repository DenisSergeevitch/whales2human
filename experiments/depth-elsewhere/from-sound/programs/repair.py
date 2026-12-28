"""after the outside review: both scores side by side (the plan's frozen one, score.py; the page's, score2.py) for everything the comment says, and what leaving things out really does.
usage: repair.py folder-with-gh-files"""
import os,sys,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,score,score2 as S
from scipy.optimize import linear_sum_assignment as lsa
c=['deployment','file','depth','range','bearing']; T=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv')[c]; smp=pd.read_csv('sample.csv'); P=set(zip(*smp[smp.group=='pairs'][['deployment','file']].values.T)); E=pd.read_csv('extras-2.csv'); raw=E[c].copy(); E['bearing']=E.b; E=E[c]; inn=lambda d,K:d[[k in K for k in zip(d.deployment,d.file)]].reset_index(drop=True)
G=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(sys.argv[1]+'/gh-*.csv'))],ignore_index=True); bad=set(zip(*G[(G.off>0)&G.enter][['deployment','file']].values.T))&P
def plan(d,name): r,_=score.score(inn(d,P),ref=d,verbose=False); print(f"{name}\n   plan's frozen score: plain %+.2f (%+.2f to %+.2f), %d pairs, %d days | less strangers %+.2f (%+.2f to %+.2f), %d pairs, %d days"%(*r['res'],*r['less']))
# 'usual' and the strangers come from all my whales in the 160 recordings (the table: all 667), pairs from the 70
def both(d,name): plan(d,name); S.show(d,"   page's definitions",only=P)
both(E,'my whales, second run, the 70 recordings'); both(T,'the table, the 70 recordings'); both(raw,'my whales with my own bearings, never turned to the table')
tilt=('wil379','wil504','wil511'); print('\nwhales at the three recorders whose vertical is more than 15 degrees from the mast',E.deployment.isin(tilt).sum()); both(E[lambda d:~d.deployment.isin(tilt)].reset_index(drop=True),'without them, usual fitted again'); both(T[lambda d:~d.deployment.isin(tilt)].reset_index(drop=True),'the table without them')
print('\nrecordings with false whales',len(bad)); S.show(E,'their pairs left out, whales kept in "usual" and as strangers',only=P-bad); both(inn(E,set(zip(E.deployment,E.file))-bad),'left out altogether'); both(inn(T,set(zip(T.deployment,T.file))-bad),'the table, left out altogether')
for s in ('sav','wil'): both(E[lambda d:d.deployment.str.startswith(s)].reset_index(drop=True),'my whales '+s)
print('\nthe page\'s definitions, one change at a time'); d=inn(S.prep(E),P); p=S.pairs(d); f=lambda a:'%+.2f (%+.2f to %+.2f), %d pairs'%a[:4]
for col in ('res','less'): print('  ',col,"page's weights",f(S.alike(d,col,p)),'| every pair the same weight',f(S.alike(d,col,p,equal=True)))
# one whale from the table, the other from me: strict matches (full whales, nearest in distance within 6 degrees)
M=pd.read_csv('whales-2-match.csv'); D=lambda a,b:np.abs((a-b+180)%360-180); W=E.copy(); R=[]
for k,h in M.groupby(['deployment','file']):
    w=W[(W.deployment==k[0])&(W.file==k[1])]
    if not len(w): continue
    x=D(h.bearing.values[:,None],w.bearing.values); C=np.where(x<6,np.abs(np.log(w.range.values/h.range.values[:,None])),99.); i,j=lsa(C); R+=[(h.index[a],w.index[b]) for a,b in zip(i,j) if C[a,b]<99]
R=np.array(R); F=M.loc[R[:,0],c+['group']].reset_index(drop=True); V=W.loc[R[:,1],c].reset_index(drop=True); k=(F.group=='pairs').values; F,V=F[k][c].reset_index(drop=True),V[k].reset_index(drop=True); print('\nstrict matches',len(R),'of them in the 70 recordings',k.sum()); t=S.prep(F,T); m=S.prep(V,E); i,j,w=S.pairs(t); u,g=np.unique((t.deployment+t.file.str[:8]).values[i],return_inverse=True); q=np.random.default_rng(0).integers(len(u),size=(4000,len(u)))
for col in ('res','less'):
    a,b=t[col].values,m[col].values; ok=np.isfinite(a[i])&np.isfinite(a[j])&np.isfinite(b[i])&np.isfinite(b[j]); I,J,Q,K=i[ok],j[ok],w[ok],g[ok]; B=lambda x:np.bincount(K,Q*x,minlength=len(u)); x=B((a[I]*b[J]+b[I]*a[J])/2); va=B((a[I]**2+a[J]**2)/2); vb=B((b[I]**2+b[J]**2)/2); s=lambda y:y[q].sum(1); z=s(x)/np.sqrt(s(va)*s(vb)); print(f'   table against mine, {col}: {x.sum()/np.sqrt(va.sum()*vb.sum()):+.2f} (%+.2f to %+.2f), {ok.sum()} pairs'%tuple(np.nanpercentile(z,[2.5,97.5])))
# chance: the next recording of the same recorder; a recorder with one recording has no next one
fs={d:sorted(g.file.unique()) for d,g in M.groupby('deployment')}; A=pd.read_csv('whales-2-all.csv'); print('\nrecorders with one table recording',[d for d,x in fs.items() if len(x)<2],', their whales',sum(M.deployment.isin([d for d,x in fs.items() if len(x)<2])))
