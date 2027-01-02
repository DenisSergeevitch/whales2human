"""recount.py HOURS.csv FILES.csv TRAINS.csv.gz wind.csv.gz [--first]: a second count of the vote of plan.md. Python alone, no shared code, dictionaries by date instead of arrays"""
import csv,gzip,sys,datetime as D,bisect
TABLE=list(csv.DictReader(gzip.open(sys.argv[4],'rt'))); H=D.timedelta(hours=1); wind={}; whales={}
def readwind(k,name):
    wind[k]={D.datetime.fromisoformat(r['utc_hour']):float(r[name]) for r in TABLE if r[name]}
for k in ('MC','GC','DT'): readwind(k,k); whales[k]={}
for r in csv.DictReader(open(sys.argv[1])):
    if float(r['effort'])>=6: whales[r['site']][D.datetime.fromisoformat(r['hour']+':00')]=min(1.,float(r['pos'])/float(r['effort']))
found=set()
for r in csv.DictReader(gzip.open(sys.argv[3],'rt')): found.add(r['recorder']+r['file'])
seen={x[:-16] for x in found}
place={'dep01_s1':'C','dep02_s1':'C','dep03_s1':'D','dep01_s3':'B','dep02_s3':'B','dep03_s3':'D','dep04_s3':'D','dep02_s9_2':'E','dep03_s9':'F','dep04_s9':'F'}
for r in csv.DictReader(open(sys.argv[2])):
    d=r['deployment']
    if d not in seen: continue
    if d=='dep04_s9' and r['start']>='2020-04-02' and '--first' not in sys.argv: continue   # sound of S7 from 2018
    if d not in wind: readwind(d,place.get(d) or ('A' if d.endswith('s6') else 'G')); whales[d]={}
    whales[d][D.datetime.fromisoformat(r['start']).replace(minute=0,second=0)]=float(d+r['name'] in found)
kind=lambda v:0 if v<5 else 1 if v<7.5 else 2 if v<10 else 3
def count(k,lim=12.5):
    w=wind[k]; blow=sorted(t for t in w if w[t]>=lim); g=[]
    for t in blow:
        if g and t-g[-1][1]<=24*H: g[-1][1]=t
        else: g.append([t,t])
    state={}
    for a,b in g:
        for i in range(1,73): state.setdefault(b+i*H,set()).add('after'); state.setdefault(a-i*H,set()).add('before')
        t=a
        while t<=b: state.setdefault(t,set()).add('gale'); t+=H
    calm=[sorted(t for t in whales[k] if t in w and kind(w[t])==c and t not in state) for c in range(3)]; run=[]
    for c in calm:
        s=[0.]
        for t in c: s.append(s[-1]+whales[k][t])
        run.append(s)
    o=u=0.; n=0
    for t,p in whales[k].items():
        if state.get(t)!={'before'} or t not in w or kind(w[t])>2: continue
        c=calm[kind(w[t])]; i=bisect.bisect_left(c,t-720*H); j=bisect.bisect_right(c,t+720*H)
        if j-i>=24: o+=p; u+=(run[kind(w[t])][j]-run[kind(w[t])][i])/(j-i); n+=1
    return o,u,n
A=[count(k) for k in ('MC','GC','DT')]; B=[count(k) for k in whales if k.startswith('dep')]
for nm,x in (('both',A+B),('2010 to 2017',A),('2018 to 2020',B)): o,u,n=(sum(y[i] for y in x) for i in range(3)); print('%-13s heard %.1f, usual %.1f, %d hours: %+.1f%%'%(nm,o,u,n,100*(o/u-1)))
