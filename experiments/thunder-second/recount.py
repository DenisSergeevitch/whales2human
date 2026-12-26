"""recount.py HOURS FLASHES: a second count of the vote that shares no code with score.py.
Plain loops, great-circle distance, and another test: the flashes of one five-minute stretch keep or swap "before" and "after" together."""
import sys,os,math,random,zipfile,io,datetime as D
import numpy as np   # only to open the files
SITE={'dep01_s6':(28.389,-89.685),'dep02_s6':(28.388,-89.682),'dep03_s6':(28.3852,-89.6853),'dep04_s6':(28.3852,-89.6853),'dep01_s3':(28.011,-89.675),'dep02_s3':(28.011,-89.673),'dep03_s3':(27.8090,-89.2789),'dep04_s3':(27.8090,-89.2789),
      'dep01_s7':(28.490,-89.258),'dep02_s7':(28.490,-89.258),'dep03_s7':(28.4916,-89.2581),'dep04_s7':(28.4916,-89.2581)}
def km(a,b,c,d):
    a,b,c,d=map(math.radians,(a,b,c,d)); return 12742*math.asin(math.sqrt(math.sin((c-a)/2)**2+math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2))
random.seed(4); pairs=[]; nf=nh=0
for name in sorted(os.listdir(sys.argv[1])):
    if not name.endswith('.npz'): continue
    dep,when=name[:-4].split('__'); start=D.datetime.strptime(when+'+0000','%Y%m%d_%H%M%SZ%z'); clicks=[float(c) for c in np.load(sys.argv[1]+'/'+name)['clicks']]
    if not clicks: continue
    blocks={}
    for k in (-1,0,1,2):
        f=sys.argv[2]+'/'+(start+D.timedelta(hours=k)).strftime('%Y%m%d_%H')+'.npy'
        if not os.path.exists(f): continue
        for row in np.load(f).tolist():
            t=row[0]-start.timestamp()
            if 60<t<3540 and km(row[1],row[2],*SITE[dep])<15:
                b=blocks.setdefault(int(t//300),[0,0]); nf+=1
                for c in clicks:
                    if t-20<=c<t: b[0]+=1
                    elif t<=c<t+20: b[1]+=1
    if blocks: nh+=1; pairs+=blocks.values()
B=sum(p[0] for p in pairs); A=sum(p[1] for p in pairs); o=A/B-1; n=20000; low=0
for _ in range(n):
    b=a=0
    for x,y in pairs:
        if random.random()<.5: x,y=y,x
        b+=x; a+=y
    low+=a/b-1<=o
print('%d flashes, %d hours, %d stretches: %d clicks before, %d after, %+.1f%%, one-sided p %.4f'%(nf,nh,len(pairs),B,A,100*o,(1+low)/(n+1)))
