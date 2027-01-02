"""real1.py: R1. Seven real whales, five microphones, Bahamas 25 March 2002 (AUTEC set 1). Truth from arrival differences only, bent rays"""
import json,numpy as np,subprocess,os,sys,soundfile as sf,pickle;from concurrent.futures import ThreadPoolExecutor
from multiprocessing import get_context;from scipy.optimize import least_squares
import ray_check as R
EXE=os.environ.get('EF','target/release/echo-forensics');SP=sys.argv[1]
PL=np.array([(18501.34,9494.38,1687.63),(10447.48,4244.37,1677.27),(14119.88,3034.43,1627.08),(12557.48,7471.71,1670.99),(17691.59,1975.28,1633.92)]);CH=['3M_ch4','3M_ch5','3M_ch6','3S_ch5','3S_ch6'];LATE=[1.4987]*3+[0,0]
J=json.load(open('../echo-physics/bahamas5_fixes.json'));times=[np.array(t) for t in J['times']]
near=lambda t,x:np.abs(t[np.clip(np.searchsorted(t,x)[...,None]+np.array([-1,0]),0,len(t)-1)]-np.asarray(x)[...,None]).min(-1)
def refit(a):
    w,t0,x,y,z=a;v=np.array([x,y,-z]);d=np.linalg.norm(PL-v,axis=1)/1495;d-=d.mean();B=None
    def f(u):
        q=np.array([R.tt(np.hypot(*(PL[m,:2]-u[:2]*1000)),np.clip(u[2]*100,5,1550),PL[m,2],0,'bent') for m in range(5)]);return np.r_[(q-q.mean()-d)/.004,max(0,.05-u[2])*10,max(0,u[2]-15.5)*10]
    for z0 in(3,7,11):
        r=least_squares(f,[x/1000,y/1000,z0],max_nfev=40)
        if B is None or r.cost<B.cost:B=r
    return [w,t0,*(B.x*[1000,1000,100]),B.cost]
if __name__=='__main__':
    with get_context('fork').Pool(8) as p:F=np.array(p.map(refit,[(w,q[0],q[1],q[2],q[3]) for w,W in enumerate(J['whales']) for q in W],chunksize=4))
    for w in range(7):q=F[F[:,0]==w];print('whale',w,'fixes',len(q),'depth from arrivals',np.percentile(q[:,4],[10,50,90]).round(),'misfit',np.median(q[:,5]).round(1),'was',np.median([-u[3] for u in J['whales'][w]]).round())
    rows=[[] for _ in range(5)];gt={}
    for w in range(7):
        q=F[F[:,0]==w];q=q[np.argsort(q[:,1])]
        for a in np.arange(q[0,1]-15,q[-1,1]+15,60):
            k=q[(q[:,1]>=a)&(q[:,1]<a+60)]
            if not len(k):continue
            v=np.median(k[:,2:5],0);rr=np.hypot(*(PL[:,:2]-v[:2]).T);d=np.array([R.tt(rr[m],np.clip(v[2],5,1550),PL[m,2],0,'bent') for m in range(5)])
            for m in range(5):
                c=times[m][(times[m]>=a)&(times[m]<a+60)]
                if not len(c):continue
                c=c[sum((near(times[j],c+d[j]-d[m])<.012).astype(int) for j in range(5) if j!=m)>=2]
                if len(c)<8:continue
                i=f'{w}_{m}_{a:.0f}';gt[i]=(w,m,a+30,v[2],rr[m],(R.tt(rr[m],np.clip(v[2],5,1550),PL[m,2],1,'bent')-d[m])*1e3,len(c));rows[m].append(i+' '+' '.join(f'{x+LATE[m]:.4f}' for x in c))
    def ech(m):
        x=np.concatenate([sf.read(f'../cache/echo5/autec/{CH[m]}_{p}.wav',dtype='float32')[0] for p in('35-40','40-45','45-50','50-55')]);f=f'{SP}/a{m}.wav';sf.write(f,x,48000,subtype='FLOAT')
        r=subprocess.run(['nice',EXE,'call',f,'from=40','upto=1500','draws=200','lo=3000','hi=15000','steady=1'],input='\n'.join(rows[m]),capture_output=True,text=True);assert not r.returncode,r.stderr;return [l.split() for l in r.stdout.splitlines()]
    E=[]
    with ThreadPoolExecutor(3) as e:
        for m,o in enumerate(e.map(ech,range(5))):E+=[(*gt[x[0]],float(x[1]),float(x[2]),float(x[3])) for x in o if x[1]!='-']
    E=np.array(E);pickle.dump((F,E),open('../cache/count/real1.pkl','wb'));k=E[:,7]<.01;print('pieces',len(E),'with an echo',k.sum());d=E[k,8]-E[k,5];print('measured minus surface echo predicted by arrivals, ms: within 30',(np.abs(d)<30).mean().round(2),'median',np.median(d).round(),'by whale',{int(w):(int((E[k,0]==w).sum()),np.median(d[E[k,0]==w]).round(),(np.abs(d[E[k,0]==w])<60).mean().round(2)) for w in np.unique(E[k,0])})
