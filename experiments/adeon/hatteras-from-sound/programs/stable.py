"""do the printed digits hold? drawn intervals with 200,000 draws and two seeds, strangers with two seeds; and the page's table by distance. usage: stable.py"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,score,widen
for n,f in (('first, all ours','out/first/h-pairs.csv'),('second, all ours','out/second/s-pairs.csv'),('second, common pairs','out/second/s-common.csv'),('first, common pairs','out/first/h-common.csv'),("page's table",'out/second/s-theirs.csv')):
    P=pd.read_csv(f)
    for m,Q in (('',P),(', 20 degrees or more',P[P.apart.abs()>=20]),(', 12 to 20',P[P.apart.abs()<20])):
        G=score.days(Q); a=[score.drawn(G,100000,s) for s in (1,2)]; print(f'{n}{m}: {score.value(Q):+.3f}',' '.join('(%+.3f to %+.3f)'%tuple(x) for x in a),len(Q),'pairs',len(G),'days, signs',round(score.signs(G),4), 'widened x%.2f x%.2f'%(widen.factor(G.w.values),widen.factor(G.w.values)) if m!=', 12 to 20' else '')
for s,t in (('out/first/h','first'),('out/second/s','second')):
    T=pd.read_csv(s+'-tracks.csv.gz'); T=T[T.station_day!=score.DEV]; P=pd.read_csv(s+'-pairs.csv'); print(t,'strangers, two seeds',[{k:round(float(v),4) for k,v in score.strangers(T,P,2000,q).items()} for q in (2,3)])
