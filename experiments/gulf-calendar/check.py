"""check.py hours.csv kp.txt near.csv : the three questions a second way, no code shared with the scores.
Residual of each day from the running middle value of 15 days around it, then plain comparisons."""
import sys,csv,datetime as D,numpy as np
from collections import defaultdict
H=[(site,D.datetime.fromisoformat(hour+':00'),float(e),float(p)) for site,hour,e,p,c in list(csv.reader(open(sys.argv[1])))[1:]]
def residual(late):
    """days that begin `late` hours after 00:00 UTC: 6 for the working week in Texas and Louisiana, 0 for Kp and strikes, whose days are UTC"""
    day=defaultdict(lambda:[0.,0.])
    for site,t,e,p in H: q=day[site,(t-D.timedelta(hours=late)).date()]; q[0]+=e; q[1]+=p
    S={k:v[1]/v[0] for k,v in day.items() if v[0]>=230}; m=np.mean([np.mean([v for k,v in S.items() if k[0]==s]) for s in ('GC','MC','DT')])
    R={}
    for (s,d),v in S.items():
        n=[S.get((s,d+D.timedelta(days=i))) for i in range(-7,8)]; n=[x for x in n if x is not None]
        if len(n)>=11: R[s,d]=v-np.median(n)
    return R,m
R,m=residual(6)
r=np.random.default_rng(5); wk=lambda d:d.toordinal()//28
def boot(sel,ref,n=3000):
    """difference of means, drawing blocks of 28 days with all sites"""
    B=defaultdict(lambda:np.zeros(4))
    for k,v in R.items():
        if sel(k): B[wk(k[1])][:2]+=(v,1)
        elif ref(k): B[wk(k[1])][2:]+=(v,1)
    B=np.array(list(B.values())); f=lambda b:100*(b[...,0]/b[...,1]-b[...,2]/b[...,3])/m
    x=np.array([f(B[r.integers(0,len(B),len(B))].sum(0)) for _ in range(n)]); return '%+.1f%% (95%% %+.1f to %+.1f), %d days against %d'%(f(B.sum(0)),*np.nanquantile(x,[.025,.975]),B[:,1].sum(),B[:,3].sum())
print('weekend against working days:',boot(lambda k:k[1].weekday()>=5,lambda k:True))
K={}
for l in open(sys.argv[2]):
    if l[0]!='#': v=l.split(); K[D.date(int(v[0]),int(v[1]),int(v[2]))]=max(map(float,v[7:15]))
hot={d for d in K if any(K.get(d-D.timedelta(days=i),0)>5.99 for i in range(3))}
N={}
for x in csv.DictReader(open(sys.argv[3])):
    d=D.datetime.strptime(x['day'],'%Y%m%d').date(); s=x['site']; late=d>=D.date(2014,1,1)
    if s=='MC' and late or s=='MC later' and not late: continue
    N[s[:2],d]=int(x['near'])
def two(tag):
    print(tag+'days of Kp 6 or more and the two after against the rest:',boot(lambda k:k[1] in hot,lambda k:True))
    print(tag+'30 strikes or more within 15 km against days without any:',boot(lambda k:N.get(k,0)>=30,lambda k:N.get(k,0)==0))
two('WITHDRAWN, whale days from 06:00 UTC on Kp and strike days from 00:00 UTC, ')
R,m=residual(0); r=np.random.default_rng(5); two('')
