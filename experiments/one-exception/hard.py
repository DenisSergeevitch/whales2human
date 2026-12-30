"""T-4911 review. One packet with a different sensitivity. Stdlib only."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path


def rosters():
    groups = {}
    for line in Path(__file__).with_name("risk.txt").read_text().splitlines():
        if line.startswith("N "):
            a,b,t=line.split("|")
            n=int(a.split()[-1])
            k=int(b.split()[-1])
            if k in (77,45):
                groups[n] = k, list(map(int,t.split()[5:]))
    assert groups[2829][1][:3] == [148,295,374]
    return groups


def mass(n,k,looks):
    """Random flag set of given size. Subtract previously crossed prefixes."""
    assert len(set(looks))==len(looks) and looks==sorted(looks)
    first=[]
    for f,t in enumerate(looks):
        # With exactly f flags by t, a previous crossing has a unique
        # first such look. Account for all placements of the remaining flags.
        first.append(comb(t,f)-sum(w*comb(t-u,f-j)
                                  for j,(u,w) in enumerate(zip(looks,first))))
        assert first[-1]>=0
    ans=0
    for m in range(k+1):
        all_with_m = sum(w*comb(n-u,m-j) for j,(u,w) in enumerate(zip(looks,first)) if j<=m)
        assert 0<=all_with_m<=comb(n,m)
        ans+=4**m*comb(n-m,k-m)*all_with_m
    return F(ans,5**k*comb(n,k))


def earliest(n,k,looks,*,credit=0):
    """Earliest defect is always missed, each subsequent one caught with p=4/5.
    Labels of actual packets DO NOT change. Count the null over shuffles.
    """
    assert k>=1 and 0<=credit<len(looks)
    L=len(looks)-credit
    # Coefficients count surviving words with i defects and j flags.
    # A post-first defect contributes weight 4 if caught and 1 if missed.
    # Saturate the flag count at L and keep survivors above it in the last bin.
    a=[[0]*(L+1) for _ in range(k+1)]
    a[0][0]=1
    cap=-1
    for t in range(1,n+1):
        if t in looks[credit:]: cap+=1
        for i in range(min(t,k),max(-1,t-n+k-1),-1):
            r=a[i]
            if i>=2:
                p=a[i-1]
                for j in range(min(i-1,L),max(0,cap)-1,-1):
                    r[j]+=p[j]+(4*p[j-1] if j else 0)
                r[L]+=4*p[L]
            elif i==1:
                r[0]+=a[0][0]
            if cap>=0:
                r[cap]=0
    return 1-F(sum(a[k]),comb(n,k)*5**(k-1))


def brute(n,k,looks,hide,credit=0):
    total,count=0,0
    for where in combinations(range(1,n+1),k):
        for seq in product(range(5),repeat=k):
            total+=1
            flags=[i for j,i in enumerate(where) if seq[j] and j!=hide]
            count+=any(sum(i<=t for i in flags)+credit<=f for f,t in enumerate(looks))
    return F(count,total)


def test():
    for n,k,looks in [(7,3,[2,4,6]),(6,4,[1,3,5]),(8,3,[3,6]),(5,2,[2,4])]:
        assert mass(n,k,looks)==brute(n,k,looks,None)
        for credit in (0,1):
            a=[brute(n,k,looks,h,credit) for h in range(k)]
            assert a[0]==max(a)==earliest(n,k,looks,credit=credit)
            if not credit: assert sum(a)/k==mass(n,k-1,looks)
    print("Enumeration, fixed and first-in-order controls passed")


def row(n,k,looks):
    p=F(4,5)
    target=F(1,20)
    ordinary=mass(n,k,looks)
    hard=mass(n,k-1,looks)
    needed=max(F(),p*(hard-target)/(hard-ordinary))
    assert needed<=p and hard+(ordinary-hard)*needed/p<=target
    new=looks.copy()
    before=hard
    while mass(n,k-1,new)>target:
        before=mass(n,k-1,new)
        new[0]+=1
        assert new[0]<new[1]
    after=mass(n,k-1,new)
    if new[0]>looks[0]:assert before>target>=after
    ordered=earliest(n,k,new)
    robust=earliest(n,k,looks,credit=1)
    assert robust<=ordinary
    print(n,k,len(looks),looks[0],f"{float(ordinary):.10f}",f"{float(hard):.10f}",
          f"{float(needed):.9f}",new[0],f"{float(before):.10f}",f"{float(after):.10f}",
          f"{float(ordered):.10f}",f"{float(robust):.10f}",flush=True)


if __name__=="__main__":
    test()
    print("N K looks first ordinary fixed_blind p_min moved prior moved_risk first_blind credit_one")
    for n,(k,looks) in rosters().items():row(n,k,looks)
