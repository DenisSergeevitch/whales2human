"""Gate 1: made-up whales in real sound, read by the program of the count. Deep recorder 1,000 m, clicks of 22 to 34 dB in our envelope, echoes 8 dB fainter."""
import glob,sys,numpy as np,flow as L,plant as P
from score import K,LEAST
f=sorted(glob.glob(sys.argv[1]+'/env/*dep0[1234]*'));g=np.random.default_rng(1);f=[f[i] for i in g.permutation(len(f))[:30]];o={}
def way(r):r=r[(r[:,3]>=LEAST)&(r[:,0]>240)&(r[:,0]<=960)];return L.net(r[:,2],K),len(r)
for x in f:
    e=np.load(x)['env'][:int(1200*L.RATE)];a=way(L.lines(e,400,least=LEAST));o.setdefault('turned round',[]).append((way(L.lines(e,400,True,least=LEAST))[0],0,a[1]))
    for kind in('sinks','rises','level'):
        v=g.uniform(.8,1.5);z,vv,d,u={'sinks':(g.uniform(20,300),v,g.uniform(500,3500),0),'rises':(g.uniform(700,900),-.8*v,g.uniform(500,3500),0),'level':(g.uniform(300,700),0,g.uniform(3000,5000),-2)}[kind]
        r=way(L.lines(P.add(e.astype(float),g,240,960,z,vv,d,u,1000.,g.choice([22,28,34]),8),400,least=LEAST));o.setdefault(kind,[]).append((r[0]-a[0],r[1]-a[1],a[1]))
for k,v in o.items():
    v=np.array(v);q=v[:,2]<np.median(v[:,2]);print(f"{k}: {len(v)} pieces of 20 min, net way changes by {v[:,0].mean():+.3f} (where few lines were {v[q,0].mean():+.3f}), the right way in {np.mean(v[:,0]>.02) if k=='sinks' else np.mean(v[:,0]<-.02):.0%}, lines added {v[:,1].mean():.1f}")
