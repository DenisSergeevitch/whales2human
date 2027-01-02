"""after1.py : exploratory, after the score. What are the tracks of no whale? Do they come back in the same host with other planted whales?"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['x']
from score3 import *
from collections import defaultdict
none=[(i,m,t) for i,m in enumerate(M) for t in m['tracks'] if t['which']=='none']; ph=np.array([[t['planted'],t['host']] for _,_,t in none])
print(len(none),'tracks of no whale; share of clicks that are the planted whale\'s, a host whale\'s:'); H,_,_=np.histogram2d(ph[:,0],ph[:,1],[[0,.05,.25,.5]]*2); print(H.astype(int))
print('neither over 5%:',int(((ph<.05).all(1)).sum()),' both over 20%:',int((ph>.2).all(1).sum()))
by=defaultdict(list)
for i,m,t in none: by[m['rec'],m['host']].append((np.log(t['interval']),m['lone'],t))
n_h=defaultdict(int)
for m in M: n_h[m['rec'],m['host']]+=1
same=0; top=[]
for h,v in by.items():
    y=np.array([q[0] for q in v]); c=np.array([sum(abs(y-x)<.03) for x in y]); same+=(c>=3).sum(); top.append((len(v),n_h[h],h,len(set(q[1] for q in v)),np.round(np.exp(np.sort(y))[::max(1,len(y)//8)],3),[round(w['interval'],3) for w in U[h[0]][h[1]]['whales']]))
print('tracks of no whale whose interval (within 3%) comes back with at least two other planted whales in the same host:',same,'of',len(none)); print('hosts with such a track:',len(by),'of',len({(m['rec'],m['host']) for m in M}))
for x in sorted(top,key=lambda q:-q[0])[:25]: print(x[0],'in',x[1],'mixes',x[2][1],'intervals',x[4].tolist(),'| whales of the host unmixed',x[5])
s=sorted((x[0] for x in top),reverse=True); print('share of all from the ten, twenty hosts with most:',round(sum(s[:10])/sum(s),2),round(sum(s[:20])/sum(s),2))
lp=defaultdict(int)
for i,m,t in none: lp[m['rec'],m['lone']]+=1
q=sorted(lp.items(),key=lambda v:-v[1])[:8]; print('by lone recording, most:',q)
print('steady intervals, snr: none',np.median([int(t['steady']) for _,_,t in none]),np.median([t['snr'] for _,_,t in none]),'planted',np.median([int(t['steady']) for m in M for t in m['tracks'] if t['which']=='planted']),np.median([t['snr'] for m in M for t in m['tracks'] if t['which']=='planted']),'host',np.median([int(t['steady']) for m in M for t in m['tracks'] if t['which'][:4]=='host']))
