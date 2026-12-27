"""from_lists.py [inputs]: the vote of plan.md and the first flashes after two quiet minutes, from the public lists alone. NumPy, no code of score.py.
All flash times of an hour are moved together round the hour by a minute or more, 2,000 times"""
import sys,csv,gzip,numpy as np
F=sys.argv[1] if len(sys.argv)>1 else 'inputs'; rng=np.random.default_rng(77)
S=list(csv.DictReader(open(F+'/sound.csv'))); N={r['hour']:float(r['seconds']) for r in S}; T={h:[] for h in N}; C={h:[] for h in N}
for r in csv.DictReader(open(F+'/near.csv')): T[r['hour']].append((float(r['second_in_file']),float(r['km'])))
for r in csv.DictReader(gzip.open(F+'/clicks.csv.gz','rt')): C[r['hour']].append(float(r['second_in_file']))
C={h:np.array(sorted(v)) for h,v in C.items()}; T={h:np.array(sorted(v)).reshape(-1,2) for h,v in T.items()}
def flashes(h,W,quiet,lo=0,hi=15):
    a=T[h][(T[h][:,1]>=lo)&(T[h][:,1]<hi),0]; p=max(60,W); t=a[(a>p)&(a<N[h]-p)]; return np.array([x for x in t if not ((a<x)&(a>x-120)).any()]) if quiet else t
def count(G,W): return sum(np.array([(np.searchsorted(C[h],t+W)-np.searchsorted(C[h],t)).sum(),(np.searchsorted(C[h],t)-np.searchsorted(C[h],t-W)).sum()]) for h,t in G)
for nm,W,quiet,lo,hi in (('VOTE, all flashes within 15 km',20,0,0,15),('control, 25 to 60 km',20,0,25,60),('first after two quiet minutes',20,1,0,15),('the same, 60 s',60,1,0,15),('the same, 120 s',120,1,0,15)):
    p=max(60,W); G=[(h,flashes(h,W,quiet,lo,hi)) for h in N if len(C[h]) and len(flashes(h,20,0))]; G=[(h,t) for h,t in G if len(t)]; a,b=count(G,W); o=a/b-1
    q=[]
    for _ in range(2000): x,y=count([(h,p+(t-p+rng.uniform(60,N[h]-180))%(N[h]-2*p)) for h,t in G],W); q.append(x/y-1)
    print('%-32s %d flashes, %d hours, %d clicks before, %d after: %+.1f%% (chance %+.1f to %+.1f), one-sided p %.3f'%(nm,sum(len(t) for _,t in G),len(G),b,a,100*o,*100*np.percentile(q,[2.5,97.5]),(1+(np.array(q)<=o).sum())/2001))
