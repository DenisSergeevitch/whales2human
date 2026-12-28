"""after the first score: what are the pairs they do not have? usage: extra.py stem"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,chain,score
s=sys.argv[1]; P=pd.read_csv(s+'-pairs.csv'); C=pd.read_csv(s+'-common.csv')[['recording','a','b']].assign(also=1); X=pd.read_csv(s+'-match.csv'); T=pd.read_csv(s+'-tracks.csv.gz'); G=T.groupby(['recording','whale']).n.median(); L=T.groupby(['recording','whale']).size(); got=set(zip(X[X.found].recording,X[X.found].mine))
P=P.merge(C,how='left',on=['recording','a','b']); P['new']=[int((r,a) not in got)+int((r,b) not in got) for r,a,b in zip(P.recording,P.a,P.b)]; P['few']=[min(G[(r,a)],G[(r,b)]) for r,a,b in zip(P.recording,P.a,P.b)]; P['short']=[min(L[(r,a)],L[(r,b)]) for r,a,b in zip(P.recording,P.a,P.b)]
D=P.assign(w=P.v.abs()).groupby('day').agg(sum=('v','sum'),w=('w','sum'),pairs=('v','size')); D['theirs']=P[P.also==1].groupby('day').v.sum(); D['score']=D['sum']/D.w; print(D.sort_values('w',ascending=False).round(2).head(14))
for n,m in (('both',P.also==1),('not theirs, both whales known',P.also.isna()&(P.new==0)),('one new whale',P.new==1),('two new',P.new==2)): score.line(n,P[m]); print('    clicks a window (fewer one)',P[m].few.median(),' windows of the shorter',P[m].short.median(),' common windows',P[m].windows.median(),'size',P[m].v.abs().median().round(2))
for q in (15,20,30,40): score.line(f'both whales {q} steady clicks a window or more',P[P.few>=q])
for q in (6,8,12): score.line(f'both tracks {q} windows or more',P[P.short>=q])
