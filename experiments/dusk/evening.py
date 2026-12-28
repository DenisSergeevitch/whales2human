"""evening.py DEPLOYMENT OUT.csv [workers]: listen.py of T-2802 around sunset. Eight pieces of about 7 seconds an evening, offsets in hours from sunset (plan.md)"""
import sys,csv,time,datetime as D
import piece as PC,listen as L
from concurrent.futures import ProcessPoolExecutor
def patient(f,n):
    def g(*a,**k):
        for i in range(n):
            try: return f(*a,**k)
            except Exception as e: err=e; time.sleep(3)
        raise err
    return g
PC.rng=patient(PC.rng,15); L.files=patient(L.files,60)
S6=(28.388,-89.684); S3=(28.011,-89.674); DEEP3=(27.809,-89.279); S1=(27.643,-89.242)
P={'dep01_s6':S6,'dep02_s6':S6,'dep03_s6':S6,'dep04_s6':S6,'dep01_s3':S3,'dep02_s3':S3,'dep02_s9_2':(28.660,-88.830),'dep03_s3':DEEP3,'dep04_s3':DEEP3,'dep01_s1':S1,'dep02_s1':S1,'dep03_s1':(27.927,-89.560),'dep03_s9':(28.180,-88.835),'dep04_s9':(28.180,-88.835)}
DUSK=(0,.15,.3,.45); SIDES=(-1.6,-1.,1.45,2.05)
if __name__=='__main__':
    dep,out=sys.argv[1:3]; f=L.suntimes; L.suntimes=lambda day:f(day,*P[dep]); F=L.files(dep)
    if dep=='dep04_s9': F=[x for x in F if x[0]<D.datetime(2020,4,1)]
    a,b=F[0][0],F[-1][0]; days=[D.datetime(a.year,a.month,a.day)+D.timedelta(days=i-1) for i in range((b-a).days+3)]; J=L.jobs(F,days,DUSK+SIDES,1); n=0
    with open(out,'w') as h, ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 4) as p:
        w=csv.writer(h)
        for tag,when,r in p.map(L.job,J):
            if not r: continue
            if n==0: w.writerow(['offset_h','date',*r])
            w.writerow([tag,when,*[round(float(v),2) for v in r.values()]]); n+=1
            if n%50==0: h.flush()
    print(dep,a,b,'pieces asked',len(J),'read',n)
