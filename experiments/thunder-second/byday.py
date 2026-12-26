"""byday.py flashes.csv: the vote with whole storm days drawn anew, after the review by @crimeacs"""
import csv,sys,random
random.seed(6); D={}
for r in csv.DictReader(open(sys.argv[1])): d=D.setdefault(r['date'],[0,0]); d[0]+=int(r['clicks_before']); d[1]+=int(r['clicks_after'])
P=sorted(D.values(),reverse=True); q=[]
for _ in range(10000):
    s=random.choices(P,k=len(P)); q.append(sum(a for _,a in s)/max(1,sum(b for b,_ in s))-1)
q.sort(); b=sum(p[0] for p in P); print('%+.1f%% (%+.1f to %+.1f), %d storm days, clicks before by day: %s; the six largest hold %.0f%%'%(100*(sum(p[1] for p in P)/b-1),100*q[250],100*q[9750],len(P),' '.join(str(p[0]) for p in P),100*sum(p[0] for p in P[:6])/b))
