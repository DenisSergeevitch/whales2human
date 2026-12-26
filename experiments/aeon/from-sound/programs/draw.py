import sys; sys.path.insert(0,".")
import pandas as pd,numpy as np
W='../..'; A=f'{W}/repo/experiments/aeon'
D=pd.read_csv(f'{A}/inner-tracks.csv.gz'); D=D[D.tilt==0]; P=pd.read_csv('pairs-table.csv'); pr=set(pd.read_csv('pairs-table.csv').recording) ; import course
P=course.pairs(D,common=True); P.to_csv('pairs-table.csv',index=False); pr=set(P.recording); rest=sorted(set(D.recording)-pr); rng=np.random.default_rng(20261226)
s=[('pairs',r) for r in sorted(pr)]+[('single',rest[i]) for i in sorted(rng.choice(len(rest),30,replace=False))]; s=pd.DataFrame(s,columns=['group','recording']); s['deployment']=s.recording.map(D.drop_duplicates('recording').set_index('recording').station_day).str[:-8]+'-'+s.recording.str[:7]
s.to_csv('sample.csv',index=False); print(s.groupby(['group','deployment']).size())
N=pd.read_csv(f'{A}/tracks.csv.gz'); N=N[N.recording.str.startswith('AMAR700')]; N=N[N.tilt==0] if 'tilt' in N else N; c=N.groupby('recording').whale.nunique(); c=c[c>=2]; d=sorted(c.index[np.random.default_rng(7).choice(len(c),6,replace=False)]); print(d)
pd.DataFrame(dict(recording=d,deployment='nec700')).to_csv('dev.csv',index=False)
