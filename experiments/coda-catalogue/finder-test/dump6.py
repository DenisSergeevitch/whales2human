"""python3 dump6.py WHAT OUT [A B]: finds of each variant in the sound with hidden codas (real), the same dealt out anew (dealt), and in the sound as it was (bare)"""
import hide2,pickle,glob,sys,numpy as np,coda5,coda6,coda,time
from multiprocessing import get_context
def one(p):
    o=pickle.load(open(p,"rb")); z,L=o["clicks"]["none"],o["L"]["none"]; g=np.random.default_rng(len(z["t"])); k=z["s"]>=14; W=z["w"][k].astype("f4"); P=coda.w._pulses(W); n=len(W); alike=float(np.mean([coda.w.like(W,P,x,y)[0] for x,y in zip(*g.integers(0,n,(2,300))) if x!=y]))
    r={x:o[x] for x in("kind","sea","host","sec","scale","made","known","n18")}; r.update(alike=alike,var={}); c=lambda R:[{x:y for x,y in q.items() if x!="i"} for q in R]
    for kind,pr in dict(real=coda5.prep(z,L),dealt=coda5.prep_dealt(z,L),bare=coda5.prep(o["clicks"]["bare"],o["L"]["bare"])).items():
        for v in("click","ground"): r["var"].setdefault(v,{})[kind]=c(coda6.find(pr,v)) if pr else []
    return r
if __name__=="__main__":
    a,b=(int(x) for x in sys.argv[3:5]) if sys.argv[3:] else (0,999); F=sorted((f for f in glob.glob(f"WORK/{sys.argv[1]}*.pkl") if a<=int(f[-7:-4])<b),key=lambda f:-__import__("os").path.getsize(f)); c=time.time()
    with get_context("fork").Pool(4) as p: pickle.dump(p.map(one,F,1),open(sys.argv[2],"wb"))
    print(sys.argv[2],len(F),round(time.time()-c),"s")
