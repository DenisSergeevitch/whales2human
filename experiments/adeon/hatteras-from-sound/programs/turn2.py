"""after the first score: noise against tracks, by how far apart they are in direction; against the noise of another recording; and the rests about the lines. usage: turn2.py stem"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,glob,json,chain,turning,score,noise_sum_f as f
A=pd.concat([pd.read_csv(x) for x in sorted(glob.glob(sys.argv[1]+'-na-?.csv'))]); B=A[(A.en<.5)&(A.ew<.4)]
for lo,hi in ((0,15),(15,60),(60,120),(120,150),(150,181),(30,181)):
    g=B[(B.off>=lo)&(B.off<hi)].sort_values('en').drop_duplicates('recording'); 
    if len(g)>7: print(f'noise {lo} to {hi} deg from the track: {len(g)} recordings {g.day.nunique()} days, slope {f.f(g.kw.values,g.kn.values):+.2f}',f.boot(g),'rank r %.2f'%g.kw.corr(g.kn,method='spearman'))
g=B[(B.off>=30)].sort_values('en').drop_duplicates('recording').reset_index(drop=True); r=np.random.default_rng(0); real=f.f(g.kw.values,g.kn.values); x=[f.f(g.kw.values,g.kn.values[r.permutation(len(g))]) for _ in range(1000)]; print('30 deg or more: shuffled over all recordings, slope as high in',np.mean(np.array(x)>=real), 'rank r',g.kw.corr(g.kn,method='spearman'))
print('by day (30 deg or more):',g.groupby('day').apply(lambda h:round(h.kw.corr(h.kn),2) if len(h)>3 else None,include_groups=False).dropna().to_dict()); print(g.sort_values('kw')[['recording','whale','band','kw','kn','en','strength','off','bearing','steps']].round(2).iloc[np.r_[0:12,-12:0]].to_string())
