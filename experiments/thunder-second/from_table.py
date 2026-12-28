"""from_table.py flashes.csv: the vote and the two leads from the published table alone. The flashes of one five-minute stretch swap before and after together"""
import csv,sys,random
random.seed(3); R=list(csv.DictReader(open(sys.argv[1]))); q=sorted(float(r['level_change_low_db']) for r in R)[int(.75*len(R))]
for nm,k in (('vote, all flashes',lambda r:1),('upper quarter by level',lambda r:float(r['level_change_low_db'])>=q),('after two quiet minutes',lambda r:r['quiet_two_minutes_before']=='1'),('both of these',lambda r:float(r['level_change_low_db'])>=q and r['quiet_two_minutes_before']=='1')):
    P={}
    for r in R:
        if k(r): p=P.setdefault((r['recorder'],r['date'],r['stretch']),[0,0]); p[0]+=int(r['clicks_before']); p[1]+=int(r['clicks_after'])
    P=list(P.values()); b,a=(sum(p[i] for p in P) for i in (0,1)); o=a/b-1; D=[]
    for _ in range(5000):
        x=y=0
        for p in P: s=random.random()<.5; x+=p[s]; y+=p[1-s]
        D.append(y/x-1)
    D.sort(); print('%-24s %d before, %d after, %+.1f%% (chance %+.1f to %+.1f), one-sided p %.4f, %d stretches'%(nm,b,a,100*o,100*D[125],100*D[4875],(1+sum(d<=o for d in D))/5001,len(P)))
