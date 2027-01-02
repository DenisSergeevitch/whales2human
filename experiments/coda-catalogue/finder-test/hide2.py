#!/usr/bin/env python3
"""Hides made-up codas of 3 to 10 clicks, with the published rhythms of Dominica, in real sound around known calls, cleans the sound with version 3 and with the newest version, keeps the clicks.
   python3 hide.py SET OUT FIRST LAST PROCS        SET: practice | test"""
import sys, pathlib, csv, pickle, time, collections
E="../../"; sys.path[:0]=[E+"six-regions",E+"own-clicks"]
import numpy as np, read_here as h, read41, take_out4, sea as listen
import mended; r=h.r; w=r.w; take_out4.finder4=h.FINDER
LEN,N=200.,14; LOW=12.
def rhythms():
    G=collections.defaultdict(list)
    for q in csv.DictReader(open("WORK/dom.csv")):
        n=int(q["nClicks"])
        if 3<=n<=10:
            g=[float(q[f"ICI{k}"]) for k in range(1,n)]
            if min(g)>=.03: G[n].append((g,q["CodaType"]))
    return G
G=rhythms(); D=pickle.load(open("WORK/donors.pkl","rb"))
def hosts(which):
    P=[]
    if which=="practice":
        for q in csv.DictReader(open(E+"own-clicks/practice.csv")):
            for c in q["calls"].split(): P.append((q["deployment"],q["file"],float(c)))
    else:
        for f in ("gulf-fast-start/calls.csv","deep-callers/whole.csv"):
            for q in csv.DictReader(open(E+f)): P.append((q["deployment"],q["file"],float(q["start"])))
    return {s:sorted({p[:2] for p in P if (p[0][:3]=="dep")==(s=="gulf")}) for s in ("gulf","pacific")},P
def lay(x,ww,g,clicks,gaps,t0,top):
    FS=ww.FS; T=t0+np.r_[0,np.cumsum(gaps)]; n=len(T); L=top+g.normal(0,1.5,n)
    a,b=int((t0-3)*FS),int((T[-1]+3)*FS); y=listen.flat(x[max(0,a):b],ww); noise=np.median(np.median(np.abs(y[:len(y)//2000*2000].reshape(-1,2000)),1)/.6745)**2
    C=[c for z,c in clicks if not z] or [c for z,c in clicks]; last=[c for z,c in clicks if z]; m=len(C)-1; k0=g.integers(0,max(1,m)); rr=np.hanning(120); D1=g.uniform(.0025,.013); a1=-g.uniform(8,18); D2=g.uniform(.03,.45); a2=-g.uniform(3,16); slope=g.normal(0,.3e-3); tail=int(.03*FS)
    for i,t in enumerate(T):
        q=(k0+i)%(2*m) if m else 0; c=C[q if q<=m else 2*m-q].copy(); c[:60]*=rr[:60]; c[-60:]*=rr[60:]; e=listen.flat(np.r_[np.zeros(1200,"f4"),c,np.zeros(400,"f4")],ww)**2
        c=c*10**((L[i]-10*np.log10(np.convolve(e,np.ones(10)/10,"same").max()/noise))/20); j=int(t*FS)-int(.001*FS); x[j:j+len(c)]+=c.astype("f4")
        q=j+int(D1*FS); x[q:q+len(c)]+=(c*10**(a1/20)).astype("f4")
        hh=g.normal(size=tail)*np.exp(-np.arange(tail)/(.0047*FS)); hh/=np.sqrt((hh**2).sum()); v=np.convolve(c,hh)[:len(c)+tail]; q=j+int((D2+slope*(t-T[0]))*FS); x[q:q+len(v)]+=(v*10**(a2/20)).astype("f4")
    return T,L,D2,a2
def few(z): return dict(t=z["t"].astype("f8"),s=z["s"].astype("f4"),w=z["w"],k=z["k"].astype("f4"))
def one(a):
    which,sea,i,out=a; f=pathlib.Path(out)/f"{which}_{sea}_{i:03d}.pkl"
    if f.exists(): return f.stem+" is there"
    c0=time.time(); g=np.random.default_rng([dict(practice=1,test=2)[which],dict(gulf=1,pacific=2)[sea],i]); F=H[0][sea]; d,stem=F[g.integers(len(F))]; known=sorted(p[2] for p in H[1] if p[:2]==(d,stem)); at=known[g.integers(len(known))]
    ww=listen.sea(d); name,size=listen.files(d)[stem]; u=float(np.clip(at-g.uniform(20,LEN-20),0,max(0,ww.length(name)-LEN-1)))
    for k in range(4):
        try: x,t0=ww.sound(name,size,u,u+LEN); break
        except Exception as e: err=repr(e)[:100]; time.sleep(1+2*k)
    else: return f.stem+" "+err
    x=np.array(x,"f4"); sec=len(x)/ww.FS
    if sec<LEN-5: return f.stem+" short"
    c1=time.time(); near=[q for q in D if listen.sea(q["deployment"]) is ww]; M=[]; bare=x.copy(); step=(sec-10)/N
    for j in range(N):
        n=int(g.integers(3,11)); gaps,typ=G[n][g.integers(len(G[n]))]; q=near[g.integers(len(near))]; s0=4+j*step+g.uniform(0,step-sum(gaps)-4) if step-sum(gaps)>4 else 4+j*step; top=g.uniform(18,38)
        T,L,ms,db=lay(x,ww,g,q["clicks"],np.array(gaps),s0,top); M.append(dict(n=n,type=typ,T=T*ww.FS/w.FS,L=L,top=top,echo=ms*1e3,echo_db=db,donor=q["call"]))
    o=dict(sea=sea,host=(d,stem,t0),scale=w.FS/ww.FS,sec=sec,made=M,known=[(c-t0)*ww.FS/w.FS for c in known if -2<c-t0<sec+2]); read41.NOW[0]=f"i_cat_{f.stem}_00"
    y3,_,F3,*_=r.r3.out_of_hunting(x,w,r.published,r.echo_of,r.rs.find); c2=time.time(); y4,_,F4,*_=take_out4.out_of_hunting4(x); o["lines"]=(len(F3),len(F4)); o["clicks"]={}
    was=w.CLICK_DB; w.CLICK_DB=LOW
    for k,v in dict(bare=bare,none=x,old=y3,new=y4).items():
        zz=w.clicks(v); o["clicks"][k]=few(zz)
        if k in("bare","none"): o.setdefault("L",{})[k]=zz["L"]
    w.CLICK_DB=was; pickle.dump(o,open(f,"wb"),4); return f"{f.stem} read {c1-c0:.0f} s, old {c2-c1:.0f}, all {time.time()-c0:.0f}; sounds {[len(v['t']) for v in o['clicks'].values()]}, clicks {int((o['clicks']['none']['s']>=18).sum())}, {f.stat().st_size/1e6:.1f} MB"
if __name__=="__main__":
    which,out,a,b,p=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); H=hosts(which); pathlib.Path(out).mkdir(parents=True,exist_ok=True)
    for s in H[0]: print(s,len(H[0][s]),"recordings")
    [listen.files(d) for d in sorted({q[0] for v in H[0].values() for q in v})]
    from multiprocessing import get_context
    with get_context("fork").Pool(p) as P:
        for s in P.imap_unordered(one,[(which,s,i,out) for i in range(a,b) for s in ("gulf","pacific")]): print(s,flush=True)
