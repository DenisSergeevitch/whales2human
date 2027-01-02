"""python3 learn7.py PK...: the finder with the hunting rule, learned with hidden codas AND real calls of the old lists. Each recording left out of its own weights."""
import pickle,sys,csv,collections,numpy as np
from weigh import even,fit,X as X0
E="../../"; Q=collections.defaultdict(list)
for f in("gulf-fast-start/calls.csv","deep-callers/whole.csv"):
    for q in csv.DictReader(open(E+f)): Q[q["deployment"],q["file"]].append(float(q["start"])+np.r_[0,np.cumsum([float(x)/1e3 for x in q["gaps"].split()])])
CODAS={"20110618_114230"}     # its "hunting" stretch holds a real exchange of 3-click codas (seen in practice)
keep0=lambda r:r["colour"]<=-7 and not even(r)
def F(r,how):
    a=X0(r)
    if how!="click": a=a+[r["clickalike"],r["ground"]]
    if how in("rhythm","new"): a=a+r["beat"]+[r["beat"][1]**2,r["beat"][0]*r["beat"][1]]
    if how=="new": w=r["around"]; a=a+[max(w[0],w[1]),min(w[0],w[1]),max(w[2],w[3]),min(w[2],w[3]),w[4],w[5],max(w[6],w[7]),min(w[6],w[7]),r["within"]-w[5]]
    return a
def hit(R,T,tol=.0015):
    return next((r for r in R if len(r["T"])==len(T) and np.abs(r["T"]-T).max()<tol),None)
def near1(R,T,tol=.003):
    """whole, or one click too few or too many"""
    for r in R:
        D=np.abs(r["T"][:,None]-T[None]); a=int((D.min(0)<tol).sum())
        if a>=len(T)-1 and len(r["T"])-a<=1 and a>=3: return r
def calls(d): return [T for c in Q[d["host"][:2]] if (T:=(c-d["host"][2])/d["scale"])[0]>1 and T[-1]<d["sec"]-1]
def touches(d,r): return any(r["T"][0]-.3<T[-1] and r["T"][-1]+.3>T[0] for T in calls(d))
def dealt(d,v): return [r for r in d["var"][v]["dealt"] if keep0(r) and not any((np.abs(r["T"][:,None]-m["T"][None]).min(1)<.0015).mean()>=.5 for m in d["made"]) and not touches(d,r)] if d["alike"]<.4 else []
def hunt(d,v): return [r for r in d["var"][v]["bare"] if keep0(r)] if d["kind"]=="far" and d["host"][1] not in CODAS else []
def sound(d,v,k): return [r for r in d["var"][v][k] if keep0(r)]
def train(D,v,how,neg,real):
    a=[F(r,how) for d in D for m in d["made"] if (r:=hit(sound(d,v,"real"),m["T"]))]
    if real:
        e=[F(r,how) for d in D for T in calls(d) if (r:=near1(sound(d,v,"bare"),T))]; a+=e*max(1,round(len(a)/max(1,len(e))))
    b=[F(r,how) for d in D for f in neg for r in f(d,v)]; return fit(np.array(a+b),np.r_[np.ones(len(a)),np.zeros(len(b))])
def sc(M,R,how): mu,sd,b=M; return b[0]+((np.array([F(r,how) for r in R])-mu)/sd)@b[1:] if R else np.zeros(0)
WAYS=dict(click=("click","click",[dealt],False),ground=("ground","ground",[dealt],False),ground_h=("ground","ground",[dealt,hunt],True),rhythm=("ground","rhythm",[dealt,hunt],True),new=("ground","new",[dealt,hunt],True),new_click=("click","new",[dealt,hunt],True))
def best(M,R,T,how,f): r=f(R,T); return sc(M,[r],how)[0] if r else -99
def rows(D,m,names,rates=(10,20,40)):
    for name in names:
        v,how,_,_=WAYS[name]
        for sea in("gulf","pacific"):
            E=[d for d in D if d["sea"]==sea]; far=[d for d in E if d["kind"]=="far" and d["host"][1] not in CODAS]; h=sum(d["sec"] for d in far)/3600; N=np.sort(np.concatenate([sc(m(name,d),hunt(d,v),how) for d in far]))[::-1]; near=[d for d in E if d["kind"]=="near"]; hn=sum(d["sec"] for d in near)/3600; dl=[d for d in E if d["alike"]<.4]; Z=np.concatenate([sc(m(name,d),dealt(d,v),how) for d in dl]); hd=sum(d["sec"] for d in dl)/3600
            A={k:np.array([best(m(name,d),sound(d,v,"real"),q["T"],how,hit) for d in E if d["kind"]==k for q in d["made"] if q["top"]>=22]) for k in("near","far")}; kn=np.array([best(m(name,d),sound(d,v,"bare"),T,how,near1) for d in near for T in calls(d)]); al=np.concatenate([sc(m(name,d),sound(d,v,"bare"),how) for d in near]); o=[]
            for rate in rates: c=N[int(rate*h)] if len(N)>rate*h else -50; o.append(f"{rate}/h: hidden {100*(A['near']>c).mean():.0f}+{100*(A['far']>c).mean():.0f}, real calls {100*(kn>c).mean():.0f}, near {(al>c).sum()/hn:.0f}/h, dealt {(Z>c).sum()/hd:.0f}/h")
            print(f"{name:10s}{sea:8s} hunting all {len(N)/h:.0f}/h |"," | ".join(o),f"| n {len(A['near'])}+{len(A['far'])}, {len(kn)} real, at best {100*(kn>-90).mean():.0f}")
if __name__=="__main__":
    D=[d for f in sys.argv[1:] for d in pickle.load(open(f,"rb"))]; hs=sorted({d["host"][:2] for d in D}); fold={h:i%5 for i,h in enumerate(hs)}; print(len(D),"pieces, recordings",len(hs))
    M={(n,k):train([d for d in D if fold[d["host"][:2]]!=k],*WAYS[n]) for n in WAYS for k in range(5)}; rows(D,lambda n,d:M[n,fold[d["host"][:2]]],WAYS)
