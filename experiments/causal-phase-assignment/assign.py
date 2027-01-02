"""Deterministic prediction stage. The only input consumed is causal observed prefixes, not source timing or sign."""
import math,statistics
from collections import Counter
def wrap(x):return (x+180.)%360.-180.
def assign(prefixes,method):
 assert method in ('bearing','phase'); hist=[];cursor=0;p=anchor=None
 for prefix in prefixes:
  t=prefix['t'];bins={}
  for j,(u,s,q) in enumerate(prefix['rows']):
   if cursor<=u<t:bins.setdefault(int(u),[]).append((u,s,q,j))
  for k in range(cursor,t):
   past=[x['q'] for x in hist[max(k-12,0):k] if x['q'] is not None];prior=statistics.median(past) if past else 0.
   cand=[(abs(wrap(q-prior)), -s, u, j, q) for u,s,q,j in bins.get(k,[]) if abs(wrap(q-prior))<=8]
   res={'bin':k,'issue':t,'u':None,'q':None,'row_idx':None,'reason':'no_bearing_candidate'}; sel=None
   if k<24 or method=='bearing':
    if cand:sel=min(cand)
   elif p is None:res['reason']='unseeded'
   elif k>anchor+4*p+.105:res['reason']='expired'
   else:
    gate=[]
    for c in cand:
     delta=c[2]-anchor;m=math.floor(delta/p+.5);e=abs(delta-m*p)
     if delta>0 and 1<=m<=4 and e<=.105:gate.append((e,c))
    gate.sort()
    if not gate:res['reason']='no_timing_candidate' if cand else 'no_bearing_candidate'
    elif len(gate)>1 and gate[1][0]-gate[0][0]<.035:res['reason']='ambiguous'
    else: sel=gate[0][1]
   if sel is not None:
    angle,s,u,j,q=sel;res.update(u=u,q=q,row_idx=j,reason='selected');
    if k>=24 and method=='phase':anchor=u
   hist.append(res)
  if t==24 and method=='phase':
   up=[x['u'] for x in hist if x['u'] is not None];step=[y-x for x,y in zip(up,up[1:]) if .70<=y-x<=1.30];
   if len(step)>=8:p=statistics.median(step);anchor=up[-1]
  cursor=t
 assert len(hist)==prefixes[-1]['t'];return hist
