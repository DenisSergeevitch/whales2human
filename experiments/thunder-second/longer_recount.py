"""longer_recount.py HOURS FLASHES: the counts of longer.py again, with plain loops and the positions and distance of recount.py. No code of longer.py or score.py"""
import sys,os,math,datetime as D
import numpy as np   # only to open the files
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'recount.py')).read(); exec(src[src.index('SITE='):src.index('random.seed(4)')])
for W in (20,60,120):
    P=max(60,W); N=B=A=0
    for name in sorted(os.listdir(sys.argv[1])):
        dep,when=name[:-4].split('__'); s=D.datetime.strptime(when+'+0000','%Y%m%d_%H%M%SZ%z'); z=np.load(sys.argv[1]+'/'+name); c=[float(x) for x in z['clicks']]; n=len(z['sperm'])*float(z['block'])/100; near=[]
        if not c: continue
        for k in (-1,0,1,2):
            f=sys.argv[2]+'/'+(s+D.timedelta(hours=k)).strftime('%Y%m%d_%H')+'.npy'
            if os.path.exists(f): near+=[r[0]-s.timestamp() for r in np.load(f).tolist() if km(r[1],r[2],*SITE[dep])<15]
        for t in near:
            if P<t<n-P and not any(t-120<u<t for u in near): N+=1; B+=sum(t-W<=x<t for x in c); A+=sum(t<=x<t+W for x in c)
    print('%3d s: %d first flashes, %d clicks before, %d after, %+.1f%%'%(W,N,B,A,100*(A/B-1)))
