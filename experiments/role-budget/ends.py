"""What edit threshold applies if calls can also precede or follow a block?"""
from itertools import product, combinations
from math import lcm
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import refine


def witness(w, m, interior):
    if not m:
        return w
    ones = sum(w)
    # Choose the closest possible final split to a tie.
    add_one = min(m,max(0,(len(w)+m)//2-ones))
    if ones in (0,len(w)):
        cut = int(interior)
        assert not interior or len(w)>1
        left = w[0] if interior else 1-w[0]
    else:
        cut = next(i for i in range(1,len(w)) if w[i]!=w[i-1])
        left = w[cut-1]
    add = (0,)*(m-add_one)+(1,)*add_one
    return w[:cut]+(add[::-1] if left else add)+w[cut:]


def score(w):
    return audit.changes(w)-audit.reference(len(w),sum(w))


def trusted(blocks,interior,cap=230):
    denom=lcm(*range(1,cap+max(map(len,blocks))+1))
    # Best scores after each prefix, allowing unused budget.
    dp=[0]*(cap+1)
    back=[]
    for w in blocks:
        n=len(w)
        b=min(sum(w),n-sum(w))
        maxadd=0 if interior and n==1 else cap
        cand=[]
        for m in range(maxadd+1):
            low = min(b+m,(n+m)//2)
            bound=audit.changes(w)+(1+interior)*(b==0<low)-audit.reference(n+m,low)
            # If no new role is necessary, keeping a constant word can be better.
            if b==0 and bound>0:
                cand.append(0)
                continue
            assert score(witness(w,m,interior))==bound
            cand.append(int(bound*denom))
        nxt=[]
        row=[]
        for j in range(cap+1):
            y,u=min((dp[j-m]+v,m) for m,v in enumerate(cand[:j+1]))
            nxt.append(y)
            row.append(u)
        back.append(row)
        dp=nxt
    threshold=next(i for i,y in enumerate(dp) if y<=0)
    for k in (threshold-1,threshold):
        out=[]
        left=k
        for w,row in zip(reversed(blocks),reversed(back)):
            m=row[left]
            z=witness(w,m,interior)
            out.append(w+w[:1]*m if len(set(w))==1 and score(z)>0 else z)
            left-=m
        assert sum(map(score,out))==Q(dp[k],denom)
        print('inside' if interior else 'free ends',k,'score',float(Q(dp[k],denom)),
              'used',k-left,'blocks touched',sum(len(a)!=len(b) for a,b in zip(reversed(out),blocks)))
    return threshold


def exhaustive():
    count=0
    worst={}
    for n in range(2,8):
        for m in range(4):
            keep=[(0,*idx,n+m-1) for idx in combinations(range(1,n+m-1),n-2)]
            for full in product((0,1),repeat=n+m):
                actual=score(full)
                for choice in keep:
                    w=tuple(full[i] for i in choice)
                    b=min(sum(w),n-sum(w))
                    damage=audit.changes(w)-actual
                    key=(n,b,m)
                    worst[key]=max(damage,worst.get(key,damage))
                    count+=1
    for (n,b,m),d in worst.items():
        for r in audit.GRID:
            assert d-refine.burden(n,b,r,True) <= m*audit.price(r)
    print("interior embeddings",count)


if __name__=="__main__":
    panel=audit.load(Path(sys.argv[1]))
    blocks=[w for group in panel.values() for w in group]
    exhaustive()
    assert trusted(blocks,True)==230
    trusted(blocks,False)
    refine.show(blocks,[144,210,229,230],('combined',),True)
