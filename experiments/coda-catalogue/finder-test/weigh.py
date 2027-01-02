import pickle,sys,numpy as np
def even(r):
    g=r["g"]; best=False
    for b in g[g>=.33]:                      # a step of a hunting whale, clicks missed or not
        q=g/b; best|=bool(np.all(np.abs(np.log(q/np.maximum(1,np.round(q))))<.15))
    return best
keep=lambda r: r["colour"]<=-7 and not even(r)
def X(r): n=len(r["T"]); return [r["inner"],r["outer"],np.log(n),r["within"],r["votes"],np.log1p(r["crowd"]),r["ds"]/10,np.log1p(r["crowd"])*np.log(n),r["inner"]*r["outer"],r["inner"]*np.log(n)]
def fit(A,y,l=1.):
    mu,sd=A.mean(0),A.std(0)+1e-9; Z=np.c_[np.ones(len(A)),(A-mu)/sd]; b=np.zeros(Z.shape[1])
    for _ in range(40): p=1/(1+np.exp(-Z@b)); g=Z.T@(y-p)-l*np.r_[0,b[1:]]; H=(Z.T*(p*(1-p)))@Z+l*np.diag(np.r_[0,np.ones(len(b)-1)]); b+=np.linalg.solve(H,g)
    return mu,sd,b
def score(m,R): mu,sd,b=m; return b[0]+((np.array([X(r) for r in R])-mu)/sd)@b[1:] if R else np.zeros(0)
def match(d,m): return next((r for r in d["real"] if len(r["T"])==m["n"] and np.abs(r["T"]-m["T"]).max()<.0015 and keep(r)),None)
if __name__=="__main__":
    for f in sys.argv[1:]:
        D=pickle.load(open(f,"rb")); D=[d for d in D if d["real"]]; hs=sorted({d["host"][:2] for d in D}); fold={h:i%6 for i,h in enumerate(hs)}
        def data(E): a=[m for d in E for q in d["made"] if (m:=match(d,q))]; b=[r for d in E if d["alike"]<.4 for r in d["dealt"] if keep(r)]; return np.array([X(r) for r in a+b]),np.r_[np.ones(len(a)),np.zeros(len(b))]
        M={k:fit(*data([d for d in D if fold[d["host"][:2]]!=k])) for k in range(6)}; S={"gulf":[[],[],[]],"pacific":[[],[],[]]}; print(f,"alike pieces left out of the chance count:",sum(d["alike"]>=.4 for d in D),"of",len(D))
        for how in ("q","weights"):
            for sea in ("gulf","pacific"):
                E=[d for d in D if d["sea"]==sea]; sc=lambda d,R: score(M[fold[d["host"][:2]]],R) if how=="weights" else np.array([r["q"] for r in R])
                N=np.sort(np.concatenate([sc(d,[r for r in d["dealt"] if keep(r)]) for d in E if d["alike"]<.4]))[::-1]; h=sum(d["sec"] for d in E if d["alike"]<.4)/3600; L=[(m["top"],sc(d,[r])[0] if (r:=match(d,m)) else -99) for d in E for m in d["made"]]; A=np.concatenate([sc(d,[r for r in d["real"] if keep(r)]) for d in E]); H=sum(d["sec"] for d in E)/3600; o=[]
                for rate in (3,10,30,100):
                    c=N[int(rate*h)] if len(N)>rate*h else -50; o.append(f"{rate}/h: "+"/".join(f"{100*np.mean([v>c for t,v in L if a<=t<b]):.0f}" for a,b in((18,22),(22,28),(28,39)))+f" (all {(A>c).sum()/H:.0f}/h)")
                print(f"  {how:8s}{sea:8s}","  ".join(o))
        pickle.dump(fit(*data(D)),open(f.replace("c_","m_"),"wb"))
