"""Second calculation from plan.md with plain loops. Shares no code with click_maker.py; the same agent wrote both.

recount.py clall.txt
"""
import sys,math,random
from bisect import bisect_left
from statistics import median
def rd(path,tags):
    d={t:{} for t in tags}
    with open(path) as f:
        next(f)
        for l in f:
            _,t,g,z=l.split(); g=g.strip('"')
            if g in d: d[g].setdefault(float(t),float(z) if z!="NA" else math.nan)
    return {k:sorted(v) for k,v in d.items()},d
def stretches(A,B):
    pts=set()
    for i in range(len(A)-4):
        g=[A[i+k+1]-A[i+k] for k in range(4)]
        if min(g)<=.2: continue
        j=bisect_left(B,A[i]-3)
        while j<len(B)-4 and B[j]<A[i]+3:
            if all(abs(B[j+k+1]-B[j+k]-g[k])<.002 for k in range(4)):
                for k in range(5): pts.add((A[i+k],B[j+k]))
            j+=1
    ch=[]
    for p in sorted(pts):
        for c in reversed(ch):
            if p[0]-c[-1][0]<=60 and abs((p[1]-p[0])-(c[-1][1]-c[-1][0]))<.02: c.append(p); break
        else: ch.append([p])
    return [c for c in ch if len(c)>=12]
def edge(T,x,end):
    i=bisect_left(T,x-1e-7)
    try:
        if end: return abs(math.log((T[i+1]-T[i])/median(T[i-k]-T[i-k-1] for k in range(3)))) if i>=3 else None
        return abs(math.log((T[i]-T[i-1])/median(T[i+k+1]-T[i+k] for k in range(3)))) if i>=1 else None
    except IndexError: return None
def name(A,B,c):
    v=set()
    for k,end in ((0,False),(-1,True)):
        a,b=edge(A,c[k][0],end),edge(B,c[k][1],end)
        if a is None or b is None: continue
        if a<.1 and b>.2: v.add(1)
        if b<.1 and a>.2: v.add(-1)
    return v.pop() if len(v)==1 else 0
if __name__=="__main__":
    L,Z=rd(sys.argv[1],["sw19_241a","sw19_241b"]); A=L["sw19_241a"]; B=[t+4230 for t in L["sw19_241b"]]
    C=stretches(A,B); R=[(name(A,B,c),median(p[0] for p in c),median(p[1]-p[0] for p in c)) for c in C]
    R=[r for r in R if r[0]]; print("recount: stretches",len(C),"named",len(R),"a",sum(r[0]>0 for r in R))
    lo,hi=min(r[1] for r in R),max(r[1] for r in R); m=(lo+hi)/2
    clocks=[(o/50,p*5e-6) for o in range(-50,51) for p in range(-10,11)]
    def best(s): return max(sum(s[k]*(r[2]-o-p*(r[1]-m))>0 for k,r in enumerate(R)) for o,p in clocks)
    lab=[r[0] for r in R]; g=best(lab); bl=[0]
    for u,v in zip(R,R[1:]): bl.append(bl[-1]+(v[1]-u[1]>600))
    rnd=random.Random(1); n=60; hit=0
    for _ in range(n):
        f=[rnd.choice((-1,1)) for _ in range(bl[-1]+1)]; hit+=best([f[b]*x for b,x in zip(bl,lab)])>=g
    print("best share",g,"/",len(R),"| shuffles reaching it",hit,"of",n)
