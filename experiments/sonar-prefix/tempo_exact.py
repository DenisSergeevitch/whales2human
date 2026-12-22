"""Independent integer/rational line-segment decision for [4/5,5/4], plus every prespecified global grid. No floating radius or rank in a final decision."""
import sys,json,hashlib,collections,math
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
D,A=map(Path,sys.argv[1:3]);sys.path.insert(0,str(D));sys.path.insert(0,str(D/'support'));from independent import same_trace
from native_dates import historical_dates
from native_mat import read
R=[(g[:4],l=='1+1+3',u,d)for g,l,u,d in historical_dates(A/'Results.xlsx')if len(g)>=4]
Y=np.rint(np.array([g for g,*_ in R])*10000).astype('int64');assert np.max(np.abs(Y/10000-np.array([g for g,*_ in R])))<1e-14
L=np.array([l for _,l,u,d in R],bool);U=np.array([u for _,l,u,d in R]);DAY=np.array([d for _,l,u,d in R])
K=[];YY=Y
for d in np.unique(DAY[L]):
 J=np.flatnonzero(DAY!=d);out=np.flatnonzero((DAY==d)&L)
 for h in out:
  z=((Y[J]-Y[h])**2).sum(1);ss=np.argsort(z,kind='stable')[:7];j=J[ss]
  if all(L[j]) and len(set(U[j]))>=2:K.append(int(z[ss[-1]]))
K.sort();rsq=K[(95*len(K)+99)//100-1]*1000**2;Y=Y*1000;YY2=(Y*Y).sum(1);ceilrad=math.isqrt(rsq)+1
W=read(A/'sw17_196a_data.mat',{'CLclean','CLreg','buzz_start','buzz_end','echo_per_click','dive_no'});E=read(A/'sw17_196a_echo.mat',{'prey_interpol','dive_no'});G=[];DIV=[]
for w,e in zip(W,E):
 z=same_trace(w,e,5);G.extend(z);DIV.extend([int(w['dive_no'])]*len(z))
G=np.rint(np.array(G)*1e7).astype('int64');assert len(G)==8262
# A faster box by address query then integer-check every returned row. A full single-column (e.g. first coord) exact audit for each factor is independent.
def fast_grid(s):
 a,b=s.numerator,s.denominator;keys=np.argsort(Y[:,0],kind='stable');v=Y[keys,0]*b;out=[]
 for i,g in enumerate(G):
  lo=np.searchsorted(v,a*g[0]-b*ceilrad);hi=np.searchsorted(v,a*g[0]+b*ceilrad,side='right');P=np.sort(keys[lo:hi]);d=b*Y[P]-a*g
  ok=(np.abs(d)<=b*ceilrad).all(1);P=P[ok]
  if len(P)<7:continue
  z=(d[ok]**2).sum(1);q=np.argsort(z,kind='stable')[:7]
  if L[P[q]].all()and len(set(U[P[q]]))>=2 and int(z[q[-1]])<=rsq*b*b:out.append(i)
 return out
rg={str(float(s)):len(fast_grid(s))for s in map(F,['.5','.6','.7','.8','.9','1','1.1','1.2','1.25','1.5','1.75','2'])};print('integer grid',rg,file=sys.stderr,flush=True)
slo=F(4,5);shi=F(5,4);lo=slo.numerator;ld=slo.denominator;hi=shi.numerator;hd=shi.denominator
possible=[];coarse=0;has7=0;boxes=0;actual=0;anytime=[]
for i,g in enumerate(G):
 # Conservative exact 4D box for finite ray; interval feasibility with rational squared distances.
 J=np.flatnonzero(((Y+ceilrad)*ld>=g*lo).all(1)&((Y-ceilrad)*hd<=g*hi).all(1))
 if np.count_nonzero(L[J])<7:continue
 yc=Y[J];yu=yc@g;norm=int(g@g);ok=[];zcs=YY2[J];max_g=int(np.max(g))
 for j,pp,yy in zip(J,yu,zcs):
  a=int(pp);c=int(yy)
  if a*ld<lo*norm:flag=norm*lo*lo-2*lo*ld*a+(c-rsq)*ld*ld<=0
  elif a*hd>hi*norm:flag=norm*hi*hi-2*hi*hd*a+(c-rsq)*hd*hd<=0
  else:flag=(c-rsq)*norm<=a*a
  if flag:ok.append(int(j))
 if len(ok)<7 or np.sum(L[ok])<7 or len(set(U[np.array(ok)[L[ok]]]))<2:continue
 coarse+=1
 # Additional pivot-independent candidate filter: any possible seventh threshold needs 7 targets within each coordinate simultaneously.
 J=np.array(ok);y=Y[J];q=[int(v)for v in y@g];z=[int(v)for v in YY2[J]]
 E={slo,shi}
 for t in range(len(ok)):
  for k in range(t):
   den=2*(q[k]-q[t]);num=z[k]-z[t]
   if den:
    if den<0:den=-den;num=-num
    if num*ld>=lo*den and num*hd<=hi*den:E.add(F(num,den))
 def test(s,a=None,b=None):
  # Rank all potential references by squared distance; common quadratic term cancels, ties original row order.
  an=s.numerator;dd=s.denominator
  rr=sorted(range(len(ok)),key=lambda j:(z[j]*dd-2*q[j]*an,ok[j]))[:7]; jj=[ok[j]for j in rr]
  if not all(L[jj]) or len(set(U[jj]))<2:return False
  j=rr[-1]
  def poly(x):return norm*x.numerator*x.numerator-2*q[j]*x.numerator*x.denominator+(z[j]-rsq)*x.denominator*x.denominator
  if a is None:return poly(s)<=0
  xx=F(q[j],norm)
  if a<xx<b:return poly(xx)<=0
  return poly(a if xx<=a else b)<0
 knots=sorted(E);flag=any(test(s)for s in knots)
 if not flag:
  flag=any(test((a+b)/2,a,b)for a,b in zip(knots,knots[1:]))
 if flag:possible.append(i)
out={'exact_squared_radius_in_1e7_ticks':rsq,'eligible_windows':len(G),'grid':rg,'coarse_exact_tube_requiring_seven_target_refs_and_two_units':coarse,'exact_any_per_window_0.8_to_1.25':len(possible),'dives_with_any':len({DIV[i]for i in possible}),'any_first9':sum(DIV[i]<=9 for i in possible),'any_later':sum(DIV[i]>9 for i in possible)}
assert rsq==121900000000 and len(possible)==2 and out['dives_with_any']==2
assert rg=={'0.5':60,'0.6':9,'0.7':1,'0.8':1,'0.9':0,'1.0':0,'1.1':0,'1.2':0,'1.25':0,'1.5':0,'1.75':0,'2.0':0}
print(json.dumps(out,indent=2,sort_keys=True))
