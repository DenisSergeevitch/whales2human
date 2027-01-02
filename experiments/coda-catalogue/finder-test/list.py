"""python3 list.py LIMIT_S PROCS [N]: the surer finder (m8.pkl, "both") over whole recordings of the old lists. One file for each recording; goes on where it stopped."""
import hide2 as h,row,sys,pickle,pathlib,time,numpy as np,coda5,coda6,learn7,weigh,learn8 as l,json
from multiprocessing import get_context
LEN,LAP=200.,12.; w=h.w; M,CUT=pickle.load(open("m8.pkl","rb")); OUT=pathlib.Path("WORK/list"); PART=pathlib.Path("WORK/part"); COL=l.COL["new"]
def piece(a):
    d,f,k,u=a; p=PART/f"{d}~{f}~{k:03d}.pkl"
    if p.exists(): return a,None
    if time.time()>END: return a,"time"
    ww=h.listen.sea(d); name,size=h.listen.files(d)[f]
    for n in range(5):
        try: x,t0=ww.sound(name,size,u,min(u+LEN,ww.length(name)-.1)); break
        except Exception as e: err=e; time.sleep(1+2*n)
    else: return a,repr(err)[:90]
    x=np.array(x,"f4"); R=[]; n18=0
    if len(x)>5*ww.FS and np.abs(x).max()>0:
        w.CLICK_DB=h.LOW; z=w.clicks(x); n18=int((z["s"]>=18).sum()); pr=coda5.prep(h.few(z),z["L"]) if len(z["t"])>=3 else None; sc=w.FS/ww.FS; L=[]
        if pr:
            for (v,_),m in zip(l.WAYS["both"][0],M["both"]):
                F=[r for r in coda6.find(pr,v) if learn7.keep0(r)]
                if F: L+=[(float(s),v,r) for s,r in zip(l.sc(m,np.array([learn7.F(r,"new") for r in F])),F)]
        if pr: q,C,A,B=pr; t,ss=q['t'],q['s'].astype('f8'); X={v:coda5.mix(C,A,B,coda6.U[v]) for v in('click','ground')}
        L.sort(key=lambda q:-q[0]); used=set()
        for s,v,r in L:
            i=set(int(x) for x in r["i"])
            if not used.isdisjoint(i): continue
            used|=i
            if s>0: R.append(dict(score=s,way=v,T=(t0+r["T"]*sc).round(5),level=r["s"],colour=r["colour"],click=r["clickalike"],ground=r["ground"],around=np.round(r["around"],2),crowd=r["crowd"],ds=r["ds"]))
            if s>CUT:
                I=np.sort(r["i"]).astype(np.int64); m=(r["T"][0]+r["T"][-1])/2; k=np.abs(t-m)<4.5; R[-1].update(row=(int(row.go(X[v],t,ss,I,-1)),int(row.go(X[v],t,ss,I,1))),seen=(t0+m*sc,((t[k]-m)*sc).astype("f4"),np.minimum(ss[k]*4,255).astype("u1")))
    pickle.dump((u,len(x)/ww.FS,n18,R),open(p,"wb")); return a,None
if __name__=="__main__":
    END=time.time()+float(sys.argv[1]); PART.mkdir(parents=True,exist_ok=True); J=[]; c=time.time(); H={}
    for s in("test","practice"):
        for sea,F in h.hosts(s)[0].items():
            for d,f in F: H[d,f]=sea
    [h.listen.files(d) for d in sorted({d for d,f in H})]; lengths=pathlib.Path("lengths.json"); Lg=json.loads(lengths.read_text()) if lengths.exists() else {}
    todo=[k for k in sorted(H) if not (OUT/f"{k[0]}~{k[1]}.pkl").exists()]; todo=[todo[i] for i in np.random.default_rng(1).permutation(len(todo))][:int(sys.argv[3]) if sys.argv[3:] else None]; N={}
    for d,f in todo:
        k=f"{d}~{f}"
        if k not in Lg: Lg[k]=float(h.listen.sea(d).length(h.listen.files(d)[f][0]))
        us=np.arange(0,max(1,Lg[k]-LAP),LEN-LAP); N[d,f]=len(us); J+=[(d,f,i,float(u)) for i,u in enumerate(us)]
    lengths.write_text(json.dumps(Lg)); print(len(H),"recordings",sum(Lg.values())/3600,"h;",len(todo),"to do,",len(J),"pieces",flush=True); done={}; bad=0; n=0
    with get_context("fork").Pool(int(sys.argv[2])) as P:
        for (d,f,i,u),e in P.imap_unordered(piece,J,1):
            n+=1
            if e: bad+=e!="time"; (e!="time") and print(d,f,i,e,flush=True); continue
            done[d,f]=done.get((d,f),0)+1
            if done[d,f]==N[d,f]:
                Q=[PART/f"{d}~{f}~{k:03d}.pkl" for k in range(N[d,f])]; pickle.dump(dict(deployment=d,file=f,sea=H[d,f],seconds=Lg[f"{d}~{f}"],pieces=[pickle.load(open(q,"rb")) for q in Q]),open(OUT/f"{d}~{f}.pkl","wb")); [q.unlink() for q in Q]
            if n%100==0: print(n,"pieces",len(list(OUT.glob("*.pkl"))),"recordings",round(time.time()-c),"s",flush=True)
    print("end",len(list(OUT.glob("*.pkl"))),"recordings, failed pieces",bad,round(time.time()-c),"s")
