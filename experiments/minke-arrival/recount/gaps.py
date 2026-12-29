import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
# missed detection or moved call? the gap in B that covers the dip time against gaps covering control times
t,x,y,tr=load();C=cases(t,x,y,tr);o=np.lexsort((t,tr));T=C['t'];TR=C['tr']
st=np.r_[0,np.flatnonzero(np.diff(TR))+1];en=np.r_[st[1:],len(T)]
key=TR.astype(float)*1e10+(T-T.min())
def gap(u):
    i=np.searchsorted(key,C['B']*1e10+u-T.min()); ok=(i<len(T))&(i>0); i=np.clip(i,1,len(T)-1); ok&=(TR[i]==C['B'])&(TR[i-1]==C['B'])
    return np.where(ok,T[i]-T[i-1],np.nan)
dip=C['tA']+25+C['D']/1.5
g=gap(dip); e=np.r_[0,100,200,250,300,350,400,450,500,600,700,800,1000,2401]
for lo,hi in((10,20),(20,30),(30,45)):
    m=(C['D']>=lo)&(C['D']<hi); print(lo,hi); print(' edges',e)
    print(' dip ',np.round(100*np.histogram(g[m],e)[0]/np.isfinite(g[m]).sum(),1))
    c=np.concatenate([gap(dip+s)[m] for s in(-250,-200,-150,150,200,250)]);print(' ctrl',np.round(100*np.histogram(c,e)[0]/np.isfinite(c).sum(),1))
