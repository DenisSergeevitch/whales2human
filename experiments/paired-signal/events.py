"""Event-flag supplement, conditional on archival observation spans."""
from pathlib import Path
import math
import sys
import json
from bisect import bisect_right
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import gate, source as src, forecast as f

MIN=f.MIN
NAMES=['M','M+A','H','H+A','H+B','H+B+A','H+B+oldA']
COMPARISONS={'A_given_B':(4,5),'A_motion':(0,1),'B_history':(2,4),'A_history':(2,3),'old':(4,6)}


def signal(c,tag,shift=0):
    s=(c['ind']==tag)
    t=c['GMTtime'][s]
    d=c['duration'][s]
    names=c['label'][s]
    ok=np.isfinite(t+d)&(d>0)
    span=(int(min(f.ms(t[ok])))+shift,int(max(f.ms(t[ok]+d[ok])))+shift)
    return span,sorted(f.ms(t[names=='CODA']).tolist()[i]+shift for i in range(sum(names=='CODA')))


def sound(ends,q):
    j=bisect_right(ends,q-MIN)
    age=min(1800.,(q-MIN-ends[j-1])/1000) if j else 1800.
    return (j-bisect_right(ends,q-5*MIN),math.log1p(age),
            int(bisect_right(ends,q)>j),int(j>bisect_right(ends,q-2*MIN)))


def vector(aa,bb,ea,eb,q):
    a=f.features(aa,[],q)[:9]
    b=f.features(bb,[],q)[:9]
    ga=sound(ea,q)
    gb=sound(eb,q)
    return b+a+[a[0]-b[0],abs(a[0]-b[0]),a[5]*b[5],*gb[:2],*ga[:2],gb[2],ga[2],ga[3]]


def construct(tables,case):
    rows=[]
    census={}
    shift={'early20':-20000,'late20':20000}.get(case,0)
    guard=40000 if case=='guard40' else 20000
    for block,(a,b) in zip(f.TAG,src.PAIRS):
        if case=='drop244254' and block in ('244','254'): continue
        x=f.inputs(*tables,a,case)
        z=f.inputs(*tables,b,case)
        for at,bt,A,B in ((a,b,x,z),(b,a,z,x)):
            ta,ya,ev,stop=A
            tb,yb,evt,stopb=B
            ta=ta+shift
            ea=[u+shift for u,d in ev]
            eb=[u for u,d in evt]
            (la,ra),ca=signal(tables[1],at,shift)
            (lb,rb),_=signal(tables[1],bt)
            assert np.all(np.diff(ta)==MIN) and np.all(np.diff(tb)==MIN)
            count=sum(max(ta[0],tb[0])<=v<min(ta[-1],tb[-1]) for v in ca)
            marks,windows=0,0
            for i in range(5,len(tb)-1):
                t=int(tb[i])
                q=t-guard
                j=bisect_right(ta,q)-1
                if j<5 or q-ta[j]>=MIN: continue
                if q-2*MIN<max(la,lb) or q>min(ra,rb): continue
                if case=="preDisturbance" and t+MIN>=min(stop+shift,stopb): continue
                aa=ya[j-5:j+1]
                bb=yb[i-5:i+1]
                if not np.all(np.isfinite(np.r_[aa,bb])) or min(min(aa),min(bb))<0: continue
                if not np.isfinite(yb[i+1]): continue
                marks+=int(bisect_right(ca,q)>bisect_right(ca,q-MIN))
                windows+=1
                if min(aa[-1],bb[-1])<100: continue
                v=vector(aa,bb,ea,eb,q)
                if case=="primary":
                    assert v==vector(aa,bb,ea[:bisect_right(ea,q)],eb[:bisect_right(eb,q)],q)
                y=abs(yb[i+1]-yb[i]-v[5])
                rows.append((block,at,bt,t,v,y))
            census[at]=[int(count),marks,windows]
    return rows,census


def run(rows,forward=False):
    support={}
    valid=[]
    for group in f.TAG:
        block=[r for r in rows if r[0]==group]
        a=sum(r[4][26] for r in block)
        b=sum(r[4][25] for r in block)
        n=len(block)
        support[group]=[n,a,b]
        if n>=15 and min(a,b,n-a,n-b)>=5: valid.extend(block)
    g=np.array([r[0] for r in valid])
    labels=sorted(set(g))
    if len(labels)<5 or (forward and not set(f.TAG[:4])<=set(labels)):
        return dict(status="under-supported",groups=labels,support=support)
    x=np.array([r[4] for r in valid])
    y=np.array([r[5] for r in valid])
    assert x.shape==(len(valid),28)
    designs=[x[:,:21],x[:,list(range(21))+[26]],x[:,:25],x[:,list(range(25))+[26]],
             x[:,:26],x[:,:27],x[:,list(range(26))+[27]]]
    out={}
    allerrors=[]
    for label in (['241'] if forward else labels):
        test=g==label
        train=np.isin(g,f.TAG[:3]) if forward else ~test
        pairs=[f.fit(z,y,g,train,test) for z in designs]
        err=np.column_stack([(pred-y[test])**2 for pred,_ in pairs])
        allerrors.append(err)
        loss=err.mean(axis=0)
        directions={}
        for tag in sorted(set(r[2] for r in valid if r[0]==label)):
            mask=[r[2]==tag for r in valid if r[0]==label]
            sub=err[mask].mean(axis=0)
            directions[tag]={"n":int(sum(mask)),"joint":float(sub[4]),"signal":float(sub[5])}
        out[label]=dict(n=int(test.sum()),loss=loss.tolist(),coef=pairs[5][1],directions=directions)
    stack=np.array([v["loss"] for v in out.values()])
    avg=stack.mean(axis=0)
    pooled=np.vstack(allerrors).mean(axis=0)
    comparisons={}
    for name,(u,v) in COMPARISONS.items():
        drop=[1-j[v]/j[u] for j in stack.sum(axis=0)-stack] if len(stack)>1 else []
        comparisons[name]=dict(gain=float(1-avg[v]/avg[u]),pooled=float(1-pooled[v]/pooled[u]),
            wins=int(sum(stack[:,v]<stack[:,u])),drop=drop)
    return dict(status="scored",n=len(np.vstack(allerrors)),folds=out,mean=avg.tolist(),
                rmse=np.sqrt(avg).tolist(),support=support,comparisons=comparisons)


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    tables=gate.tables()
    result={}
    for case in ["primary","early20","late20","guard40","drop244254","preDisturbance"]:
        rows,census=construct(tables,case)
        result[case]=run(rows)
        if case=="primary":
            result["codas"]=census
            result["chronological"]=run(rows,True)
            print("Coda rows and flagged minutes with complete required history by sending tag",census)
            print("Deep support [all, A, B]",result[case]["support"])
    for case,s in result.items():
        if case=="codas":continue
        if s["status"]!="scored":
            print(case,s)
            continue
        print(case,s["n"],"groups",len(s["folds"]),"gains %",[round(v['gain']*100,4) for v in s["comparisons"].values()])
        if case=="primary":
            print("RMSE",NAMES,np.round(s["rmse"],5))
            for name,obj in s["comparisons"].items():
                print(name,"wins",obj["wins"],"pooled %",round(100*obj["pooled"],4),
                      "deletion %",np.round(100*np.array(obj["drop"]),4))
            for label,row in s["folds"].items():
                e=row["loss"]
                print(label,row["n"],"A %",round(100*(1-e[5]/e[4]),4),"B %",round(100*(1-e[4]/e[2]),4))
    (src.HERE/"events.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
