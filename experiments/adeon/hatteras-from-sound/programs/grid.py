"""after the first score: every combination of the two rules in which the readings differ (consecutive steady clicks or not, link of 3 or 6 degrees), and a louder and a softer limit for clicks; whales by tracks2.py. No choice was made from this table. usage: grid.py firststem strict link snr"""
import sys,json; sys.path.insert(0,'work'); import numpy as np,pandas as pd,chain,track,tracks2,score
a=sys.argv[1]; st,li,sn=int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); J=json.load(open(a+'-array.json')); F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); T=[]
for r in sorted(F.recording):
    z=dict(np.load(f'data/clk/{r}.npz')); j=J[r[:7]]; S,up=np.array(j['S']),np.array(j['up']); t,u,nn=chain.clicks_of(z,S,sn); k=np.abs(nn-1)<.12; t,u=t[k],u[k]
    if len(t)<12: continue
    az,_=track.angles(u,up)
    for w,q in enumerate(tracks2.whales(t,az,u,float(z['dur']),st,li)): T+=[(r,chain.day_of(r),w,int(c),float(tracks2.T_(b)),n) for c,b,n in q]
T=pd.DataFrame(T,columns='recording station_day whale second bearing n'.split()); T=T[T.station_day!=score.DEV]; P=chain.pairs(T); n=f'{"consecutive" if st else "any three"}, link {li:g}, click {sn:g}'; score.line(n,P,True); score.line('   20 degrees or more',P[P.apart.abs()>=20])
