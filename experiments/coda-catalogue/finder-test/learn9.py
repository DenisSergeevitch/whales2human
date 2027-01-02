"""As learn7.py with features kept, and a way "both": candidates of the two groupings (by the click alone; by click and ground), each with its own weights, of two that share a click the surer one."""
import pickle,sys,numpy as np,learn7 as l
from multiprocessing import get_context
COL=dict(click=list(range(10)),ground=list(range(12)),new=list(range(28)),row=list(range(34)))
WAYS=dict(first=([("click","click")],False),ground=([("ground","ground")],False),new=([("ground","new")],True),new_click=([("click","new")],True),both=([("click","new"),("ground","new")],True),rows=([("click","row"),("ground","row")],True))
def ROW(r): a,b=r.get("row",(0,0)); n=len(r["T"]); return [np.log1p(a),np.log1p(b),float(a+b+n>12),float(a+b+n>20),r.get("copy",0.),float(r.get("copy",0.)>=.99)]
def slim(d):
    o={x:d[x] for x in("kind","sea","host","sec")}; o["hunt"]=d["kind"]=="far" and d["host"][1] not in l.CODAS; o["alike"]=d["alike"]; o["made"]=[(m["T"],m["top"]) for m in d["made"]]; o["calls"]=l.calls(d); o["v"]={}
    for v in("click","ground"):
        for k in("real","dealt","bare"):
            R=l.sound(d,v,k) if k!="dealt" else l.dealt(d,v); o["v"][v,k]=([r["T"] for r in R],np.array([l.F(r,"new")+ROW(r) for r in R]).reshape(-1,34),[r["around"] for r in R],[(r["s"],r["colour"]) for r in R])
    def find(f,v,k,T): R=[dict(T=t,i=i) for i,t in enumerate(o["v"][v,k][0])]; r=f(R,T); return r["i"] if r else -1
    o["hit"]={v:[find(l.hit,v,"real",T) for T,_ in o["made"]] for v in("click","ground")}; o["near1"]={v:[find(l.near1,v,"bare",T) for T in o["calls"]] for v in("click","ground")}; return o
def load(F):
    D=[d for f in F for d in pickle.load(open(f,"rb"))]
    with get_context("fork").Pool(4) as p: return p.map(slim,D,8)
def train(D,v,how,hunting):
    c=COL[how]; a=[o["v"][v,"real"][1][i][c] for o in D for i in o["hit"][v] if i>=0]
    if hunting: e=[o["v"][v,"bare"][1][i][c] for o in D for i in o["near1"][v] if i>=0]; a+=e*max(1,round(len(a)/max(1,len(e))))
    b=[o["v"][v,"dealt"][1][:,c] for o in D]+([o["v"][v,"bare"][1][:,c] for o in D if o["hunt"]] if hunting else []); b=np.concatenate(b); return l.fit(np.r_[np.array(a),b],np.r_[np.ones(len(a)),np.zeros(len(b))])
def sc(M,A): mu,sd,b=M; return b[0]+((A-mu)/sd)@b[1:] if len(A) else np.zeros(0)
def finds(o,Ms,name,k):
    """times and scores of all finds, each click used once"""
    L=[(s,tuple(np.round(T,4)),T) for (v,how),M in zip(WAYS[name][0],Ms) for s,T in zip(sc(M,o["v"][v,k][1][:,COL[how]]),o["v"][v,k][0])]
    if len(Ms)==1: return L
    L.sort(key=lambda q:-q[0]); used=set(); R=[]
    for s,u,T in L:
        if used.isdisjoint(u): used.update(u); R.append((s,u,T))
    return R
def table(D,m,name):
    R=[]
    for o in D:
        Ms=m(name,o); real,bare,deal=(finds(o,Ms,name,k) for k in("real","bare","dealt")); g=lambda f,L,T:(lambda r:r["s"] if r else -99)(f(sorted((dict(T=t,s=s) for s,_,t in L),key=lambda r:-r["s"]),T))
        R.append(dict(o=o,hid=[(g(l.hit,real,T),top) for T,top in o["made"]],real=[g(l.near1,bare,T) for T in o["calls"]],bare=np.array([q[0] for q in bare]),T=[q[2] for q in bare],dealt=np.array([q[0] for q in deal])))
    return R
def cut(R,rate): E=[r for r in R if r["o"]["hunt"]]; h=sum(r["o"]["sec"] for r in E)/3600; N=np.sort(np.concatenate([r["bare"] for r in E]))[::-1]; return N[int(rate*h)]
def show(R,name,rates=(5,10,20,40)):
    for sea in("gulf","pacific"):
        E=[r for r in R if r["o"]["sea"]==sea]; near=[r for r in E if r["o"]["kind"]=="near"]; hn=sum(r["o"]["sec"] for r in near)/3600; dl=[r for r in E if r["o"]["alike"]<.4]; hd=sum(r["o"]["sec"] for r in dl)/3600; o=[]
        for x in rates:
            c=cut(E,x); H=np.array([s>c for r in E for s,t in r["hid"] if t>=22]); K=np.array([s>c for r in near for s in r["real"]]); o.append(f"{x}/h: hidden {100*H.mean():.1f} real {100*K.mean():.1f} near {sum((r['bare']>c).sum() for r in near)/hn:.0f}/h dealt {sum((r['dealt']>c).sum() for r in dl)/hd:.0f}/h")
        print(f"{name:10s}{sea:8s}"," | ".join(o),f"| {len(H)} hidden {len(K)} real",flush=True)
if __name__=="__main__":
    D=load(sys.argv[1:]); pickle.dump(D,open("WORK/slim_learn9.pk","wb")); hs=sorted({o["host"][:2] for o in D}); fold={h:i%5 for i,h in enumerate(hs)}
    M={(n,k):[train([o for o in D if fold[o["host"][:2]]!=k],v,how,WAYS[n][1]) for v,how in WAYS[n][0]] for n in ('both','rows') for k in range(5)}
    for n in ('both','rows'): show(table(D,lambda n,o:M[n,fold[o["host"][:2]]],n),n)
