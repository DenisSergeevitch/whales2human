"""critic: the planned finder with ONE thing changed, the steady-click rule. Everything else is the frozen program. usage: loose_swap.py A|B|0"""
import sys; D='$ROOT/leads/2969/'; sys.path[:0]=[D+'critic/prog',D+'critic']
import os; os.chdir(D)
import numpy as np,pandas as pd,json,chain,beams,track,score_own as so
from numba import njit
@njit(cache=False)
def consec(t,u,lo,hi,rel,cosr,gap=.12):
    """a click is steady when the NEXT and the PREVIOUS click of its direction (closer than 0.12 s count as one) are at nearly equal distances"""
    n=len(t); ok=np.zeros(n,np.bool_)
    for i in range(n):
        j=i-1; g=-1.
        while j>=0 and t[i]-t[j]<=hi:
            if t[i]-t[j]>gap and u[i,0]*u[j,0]+u[i,1]*u[j,1]+u[i,2]*u[j,2]>cosr: g=t[i]-t[j]; break
            j-=1
        if g<lo: continue
        k=i+1; h=-1.
        while k<n and t[k]-t[i]<=hi*(1+rel):
            if t[k]-t[i]>gap and u[i,0]*u[k,0]+u[i,1]*u[k,1]+u[i,2]*u[k,2]>cosr: h=t[k]-t[i]; break
            k+=1
        ok[i]=h>=g*(1-rel) and h<=g*(1+rel)
    return ok
def ns(t):
    t=np.sort(t); t=t[np.r_[True,np.diff(t)>.12]]; i=np.diff(t)
    if len(i)<2: return 0
    ok=(i>.35)&(i<2); return int((ok[1:]&ok[:-1]&(np.abs(np.diff(i))<.2*i[1:])).sum())
way=sys.argv[1]; J=json.load(open('out/first/h-array.json')); F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); T=[]
if way=='B': beams.steady=consec
for r in sorted(F.recording):
    if '20180707T' in r: continue
    z=dict(np.load(f'data/clk/{r}.npz')); j=J[r[:7]]; S,up=np.array(j['S']),np.array(j['up'])
    if way in '0B': R,_=chain.whales(z,S,up)
    else:                                          # A: loose windows kept only where ten consecutive steady intervals stand in the beam
        t,u,nn=chain.clicks_of(z,S); k=np.abs(nn-1)<.15; t,u=t[k],u[k]; az,el=track.angles(u,up); R=[]
        if len(t)<10: continue
        n=0
        for q in beams.whales(t,az,el,u,float(z['dur'])):
            q=[x for x in q if ns(t[(np.abs(t-x[0])<=30)&(np.abs(chain.turn(az-x[1]))<=3)])>=10]; run=[]
            for x in q+[(1e9,0,0)]:
                if run and x[0]-run[-1][0]>30:
                    if len(run)>=5: R+=[(n,int(c),b,m) for c,b,m in run]; n+=1
                    run=[]
                run.append(x)
    T+=[(r,chain.day_of(r),*x) for x in R]
T=pd.DataFrame(T,columns='recording station_day whale second bearing n'.split()); P=so.mkpairs(T); print('variant',way,T.groupby(['recording','whale']).ngroups,'tracks'); so.line('all pairs',P,True); so.line('20 and up',P[P.ap.abs()>=20]); so.line('12-20',P[P.ap.abs()<20]); so.strangers(T,P,1000); T.to_csv(D+f'critic/tracks-swap-{way}.csv',index=False)
