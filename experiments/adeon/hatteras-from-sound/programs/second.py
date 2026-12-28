"""the second reading: whales by tracks2.py (strict steady trains, link of 3 degrees), taken unchanged from the check of #2388, on the same clicks, array and upright as the first. usage: second.py firststem stem [tilt]"""
import sys,json; sys.path.insert(0,'work'); import numpy as np,pandas as pd,chain,track,tracks2,shutil,score
a,s=sys.argv[1:3]; J=json.load(open(a+'-array.json')); F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); T=[];C={}
for r in sorted(F.recording):
    z=dict(np.load(f'data/clk/{r}.npz')); j=J[r[:7]]; S,up=np.array(j['S']),np.array(j['up']); t,u,nn=chain.clicks_of(z,S,15.1); k=np.abs(nn-1)<.12; t,u=t[k],u[k]
    if len(t)<12: continue
    if len(sys.argv)>3: up=chain.tilt(up,10.,float(sys.argv[3]))
    az,el=track.angles(u,up)
    for w,q in enumerate(tracks2.whales(t,az,u,float(z['dur']),1,3.)):
        T+=[(r,chain.day_of(r),'main',w,int(c),float(tracks2.T_(b)),n) for c,b,n in q]; x=np.array([c for c,_,_ in q],float); b=np.degrees(np.unwrap(np.radians([b for _,b,_ in q]))); m=(t>=x[0]-30)&(t<=x[-1]+30); m[m]=np.abs(chain.turn(az[m]-np.interp(t[m],x,b)))<=3; C[f'{r}|{w}']=np.c_[t[m],az[m],el[m]]
T=pd.DataFrame(T,columns='recording station_day tilt whale second bearing n'.split())
if len(sys.argv)>3: P=chain.pairs(T[T.station_day!=score.DEV]); score.line('second reading, upright wrong by 10 degrees towards '+sys.argv[3],P,True); print('   strangers',score.strangers(T[T.station_day!=score.DEV],P,500)); sys.exit()
T.to_csv(s+'-tracks.csv.gz',index=False); np.savez(s+'-trains.npz',**C); shutil.copy(a+'-array.json',s+'-array.json'); print(len(T),'windows',T.groupby(['recording','whale']).ngroups,'whales in',T.recording.nunique(),'recordings')
