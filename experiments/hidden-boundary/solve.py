"""T-4557. Exact segmentation and insertions. Only aggregate counts leave the solver."""
from fractions import Fraction as F
from collections import Counter
from itertools import chain
from math import lcm
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roster import load, chains, episodes


def tally(points):
    n=len(points)
    a=sum(v for _,v in points)
    c=sum(u!=v for (_,u),(_,v) in zip(points,points[1:]))
    return c,F(2*a*(n-a),n)


def segment(points, kind, margin, cap, unit, witness=None):
    """Cost offset, vector of scores. Optionally return one actual reconstruction."""
    n0=len(points)
    ones=sum(v for t,v in points)
    changes=0
    forced=Counter()
    optional=Counter()
    slots={}
    for i,((t,x),(s,y)) in enumerate(zip(points,points[1:])):
        changes+=int(x!=y)
        gap=s-t
        if gap>10:
            assert gap<=20 and kind!='fixed'
            forced[x+y]+=1
            slots[i]='join'
        elif kind!='bridge' and gap>=2*margin:
            optional[x+y]+=1
            slots[i]='inside'
    b=sum(forced.values())
    def best(k):
        h=k-b
        n=n0+k
        lo=ones+forced[2]+max(0,h-optional[0]-optional[1])
        hi=ones+forced[2]+forced[1]+min(h,optional[1]+optional[2])
        a=max(lo,min(n//2,hi))
        assert unit%n==0
        return a, changes*unit-2*a*(n-a)*(unit//n)
    end=min(cap,b+sum(optional.values()))
    if witness is None:
        return b,[best(k)[1] for k in range(b,end+1)]
    k=witness
    assert b<=k<=end
    a,target=best(k)
    q=k-b
    s=a-ones-forced[2]
    joint_ones=max(0,s-min(q,optional[1]+optional[2]))
    assert 0<=joint_ones<=forced[1]
    want=s-joint_ones
    counts=[q-want,want]
    chosen={}
    for i,loc in slots.items():
        x,y=points[i][1],points[i+1][1]
        if loc=='join':
            if x==y:
                chosen[i]=x
            else:
                chosen[i]=int(joint_ones>0)
                joint_ones-=chosen[i]
        elif x==y and counts[x]>0:
            chosen[i]=x
            counts[x]-=1
    for i,loc in slots.items():
        if loc=='inside' and points[i][1]!=points[i+1][1] and sum(counts):
            v=int(counts[1]>0)
            chosen[i]=v
            counts[v]-=1
    assert sum(counts)==joint_ones==0 and len(chosen)==k
    out=[]
    for i,(t,x) in enumerate(points):
        out.append((t,x))
        if i in chosen:
            u=points[i+1][0]
            mid=(t+u)/2
            assert t<mid<u and margin<=mid-t<=10
            out.append((mid,chosen[i]))
    assert len(episodes(out))==1
    c,m=tally(out)
    assert (c-m)*unit==target
    return out


def cross(a,b,cap):
    """Min-plus convolution with no relaxation or floating point comparisons."""
    out=[None]*min(cap+1,len(a)+len(b)-1)
    for i,x in enumerate(a[:cap+1]):
        if x is None:
            continue
        for j,y in enumerate(b[:cap+1-i]):
            if y is None:
                continue
            z=x+y
            if out[i+j] is None or z<out[i+j]:
                out[i+j]=z
    return out


class Chain:
    def __init__(self,pieces,kind,margin,cap,unit):
        self.pieces=pieces
        self.kind=kind
        self.margin=margin
        self.unit=unit
        self.cap=cap
        self.memo=[[0]]
        self.pred=[[]]
        for j in range(1,len(pieces)+1):
            S=[];P=[]
            for i in range(j-1,-1,-1):
                if kind=='fixed' and i<j-1:
                    break
                block=list(chain.from_iterable(pieces[i:j]))
                off,add=segment(block,kind,margin,cap,unit)
                for r,x in enumerate(self.memo[i]):
                    if x is None:
                        continue
                    for h,y in enumerate(add):
                        k=r+off+h
                        if k>cap:
                            break
                        S.extend([None]*max(0,k+1-len(S)))
                        P.extend([None]*max(0,k+1-len(P)))
                        if S[k] is None or x+y<S[k]:
                            S[k]=x+y
                            P[k]=(i,r)
            self.memo.append(S)
            self.pred.append(P)
        self.row=self.memo[-1]

    def reconstruct(self,k):
        j=len(self.pieces)
        z=[]
        while j:
            i,r=self.pred[j][k]
            points=list(chain.from_iterable(self.pieces[i:j]))
            c=segment(points,self.kind,self.margin,self.cap,self.unit,k-r)
            z.append(c)
            j,k=i,r
        return z[::-1]


class Panel:
    def __init__(self, data, kind, margin=0):
        self.N={d: sum(map(len,r)) for d,r in data.items()}
        self.kind=kind
        self.cap=sum(self.N.values())//5
        size=max(sum(map(len,q)) for r in data.values() for q in chains(r))
        self.unit=lcm(*range(1,2*size+1))
        self.C={d:[Chain(z,kind,margin,self.cap,self.unit) for z in chains(r)]
                for d,r in data.items()}
        self.rows={}
        for d,X in self.C.items():
            val=[0]
            for c in X:
                val=cross(val,c.row,self.cap)
            self.rows[d]=val

    def run(self,omit=()):
        take=[d for d in self.C if d not in omit]
        n=sum(self.N[d] for d in take)
        scores=[0]
        for d in take:
            scores=cross(scores,self.rows[d],n//5)
        def get(k):
            return F(min(x for x in scores[:k+1] if x is not None),self.unit)
        k=next((i for i,x in enumerate(scores) if x is not None and x<=0),None)
        return k,[get(i) for i in (0,n//20,n//10,n//5)],scores

    def certificate(self,omit,k,scores,collect=None):
        X=[(d,c) for d in self.C if d not in omit for c in self.C[d]]
        S=[[0]]
        for d,c in X:
            S.append(cross(S[-1],c.row,k))
        assert scores[:k+1]==S[-1]
        target,cost=min((x,i) for i,x in enumerate(S[-1]) if x is not None)
        remaining=cost
        daily=Counter()
        starts=blocks=changes=joins=0
        mean=F(0)
        for (d,c),previous,after in zip(reversed(X),reversed(S[:-1]),reversed(S[1:])):
            q=next(i for i,v in enumerate(c.row[:remaining+1])
                   if v is not None and remaining-i<len(previous) and
                   previous[remaining-i] is not None and previous[remaining-i]+v==after[remaining])
            z=c.reconstruct(q)
            if collect is not None:
                collect[c]=list(chain.from_iterable(z))
            # Reapply boundaries across the entire proposed chain.
            assert episodes(list(chain.from_iterable(z)))==z
            remaining-=q
            starts+=sum(map(len,z))
            blocks+=len(z)
            joins+=len(c.pieces)-len(z)
            for w in z:
                s,u=tally(w)
                daily[d]+=s-u
                changes+=s
                mean+=u
        assert remaining==0 and changes-mean==F(target,self.unit)==sum(daily.values())
        assert starts==sum(n for d,n in self.N.items() if d not in omit)+cost
        return (cost,joins,blocks,changes,mean,changes-mean,daily)


def fmt(x):
    return f'{float(x):.6f}'


def run(data,skip):
    for margin in (0,1):
        for mode in ('fixed','rejoin','bridge'):
            if margin and mode=='bridge':
                continue
            c=Panel(data,mode,margin)
            big=max(c.N,key=c.N.get)
            print('rule',mode,'spacing',margin,'seconds')
            for name,omit in [('full',set()),('without largest',{big}),('omit clock breaks',skip)]:
                k,v,s=c.run(omit)
                print(name,'threshold',k,'H at 0, 5%, 10%, 20%',*map(fmt,v))
                if name=='omit clock breaks' or margin:
                    continue
                budgets=(k-1,k) if k else (1,len(s)-1)
                for budget in budgets:
                    q,j,b,x,u,y,byday=c.certificate(omit,budget,s)
                    print('  used, joins, blocks, changes, reference, H',q,j,b,x,fmt(u),fmt(y))
                    if budget==budgets[-1]:
                        print('  date scores in order',*(fmt(byday[d]) for d in c.N if d not in omit))
            if not margin:
                leave=[c.run({d})[0] for d in c.N]
                print('omit one in order',*leave)
                print('no additions by date',*(fmt(F(a[0],c.unit)) for a in c.rows.values()))


if __name__=='__main__':
    data, skip, stats=load(*sys.argv[1:])
    run(data,skip)
