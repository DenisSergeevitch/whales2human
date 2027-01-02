"""python3 exam8.py lock | count.  Weights from all practice sound; the exam at equal strictness (as many finds an hour in hunting sound far from every known call)."""
import sys,pickle,numpy as np,learn9 as l,collections
NAMES=("first","ground","both","rows")
def boot(a,h,n=6000): u,i=np.unique(h,return_inverse=True); s,c=np.bincount(i,a),np.bincount(i); g=np.random.default_rng(5).integers(0,len(u),(n,len(u))); return "(%.1f to %.1f)"%tuple(np.percentile(100*s[g].sum(1)/c[g].sum(1),[2.5,97.5]))
if sys.argv[1]=="lock":
    D=pickle.load(open("WORK/slim_learn9.pk","rb")); M={n:[l.train(D,v,how,l.WAYS[n][1]) for v,how in l.WAYS[n][0]] for n in NAMES}; hs=sorted({o["host"][:2] for o in D}); fold={h:i%5 for i,h in enumerate(hs)}
    K={k:[l.train([o for o in D if fold[o["host"][:2]]!=k],v,how,True) for v,how in l.WAYS["rows"][0]] for k in range(5)}; c=float(l.cut(l.table(D,lambda n,o:K[fold[o["host"][:2]]],"rows"),10)); pickle.dump((M,c),open("m9.pkl","wb")); print("cut",c)
else:
    M,c0=pickle.load(open("m9.pkl","rb")); D=l.load(["WORK/r_e2.pk"]); pickle.dump(D,open("WORK/slim_exam9.pk","wb")); T={n:l.table(D,lambda n,o:M[n],n) for n in NAMES}; pickle.dump(T,open("WORK/t9.pk","wb"))
    print("recordings",len({o["host"][:2] for o in D}),"days",len({(o["host"][0],o["host"][1][:8]) for o in D}),"recorders",collections.Counter(o["host"][0] for o in D))
    for sea in("gulf","pacific","together"):
        R={n:[r for r in T[n] if sea in(r["o"]["sea"],"together")] for n in NAMES}; far=[r for r in R["both"] if r["o"]["hunt"]]; print("\n"+sea,"hunting hours %.2f"%(sum(r["o"]["sec"] for r in far)/3600),"pieces",len(R["both"]))
        for rate in(5,10,20,40):
            V={};X={}
            for n in NAMES:
                c=l.cut(R[n],rate); V[n]=np.array([s>c for r in R[n] for s,t in r["hid"] if t>=22],float); X[n]=np.array([s>c for r in R[n] if r["o"]["kind"]=="near" for s in r["real"]],float)
            h=np.array(["_".join(r["o"]["host"][:2]) for r in R["both"] for s,t in r["hid"] if t>=22]); hx=np.array(["_".join(r["o"]["host"][:2]) for r in R["both"] if r["o"]["kind"]=="near" for s in r["real"]])
            for what,A,H in(("hidden",V,h),("real  ",X,hx)): print(f" {rate:2d}/h {what} n {len(H)} in {len(set(H))} recordings:"," ".join(f"{n} {100*a.mean():.1f}" for n,a in A.items()),"| both less first %+.1f %s, less ground %+.1f %s, rows less both %+.1f %s"%(100*(A["both"]-A["first"]).mean(),boot(A["both"]-A["first"],H),100*(A["both"]-A["ground"]).mean(),boot(A["both"]-A["ground"],H),100*(A["rows"]-A["both"]).mean(),boot(A["rows"]-A["both"],H)))
        B=R["rows"]; near=[r for r in B if r["o"]["kind"]=="near"]; hf=sum(r["o"]["sec"] for r in far)/3600; hn=sum(r["o"]["sec"] for r in near)/3600; dl=[r for r in B if r["o"]["alike"]<.4]; print(" locked cut: hunting %.1f/h, near calls %.0f/h, dealt anew %.1f/h, hidden %.1f, real %.1f"%(sum((r["bare"]>c0).sum() for r in far)/hf,sum((r["bare"]>c0).sum() for r in near)/hn,sum((r["dealt"]>c0).sum() for r in dl)/(sum(r["o"]["sec"] for r in dl)/3600),100*np.mean([s>c0 for r in B for s,t in r["hid"] if t>=22]),100*np.mean([s>c0 for r in near for s in r["real"]])))
