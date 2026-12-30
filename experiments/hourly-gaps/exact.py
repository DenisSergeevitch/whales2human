"""Exact test for the off-target support of a repeating outage.
Inputs are rational seconds. No time grid or period grid is used.
"""
from fractions import Fraction as F
from bisect import bisect_left,bisect_right
from math import ceil
import csv,sys,hashlib
from pathlib import Path
from collections import Counter
from itertools import pairwise


def bands(x,a,b,spurious):
    # c + kP in [a,b]. With ±1 s jitter, expand the exact interval of
    # possible displaced centres by 1 s on both sides. A mark on the
    # boundary can be moved just out to that boundary by timestamp error.
    r=F(4999,1000)
    near=x[bisect_left(x,a-6):bisect_right(x,b+6)]
    out=[]
    for n in range(len(near)+1):
        # Leave n marks to the left, then allow at most f inside.
        l=max(a,near[n-1]+r-1) if n else a
        h=min(b,near[n+spurious]-r+1) if n+spurious<len(near) else b
        if l>h or (n and n+spurious<len(near) and near[n-1]+2*r>near[n+spurious]):
            continue
        if out and l<=out[-1][1]:
            out[-1]=(out[-1][0],max(h,out[-1][1]))
        else:
            out.append((l,h))
    return out


def viable(groups,start,width):
    # Pick one closed band L_k <= c + kP <= H_k per cycle.
    # For a fixed P these are intervals in c, so pairwise intersection suffices.
    def choose(left,right,picks,at):
        if at==len(groups):
            c=max(l-k*left for k,l,h in picks)
            assert all(l<=c+k*left<=h for k,l,h in picks)
            return c,left
        k,spans=groups[at]
        for l,h in spans:
            lo,hi=left,right
            for j,a,b in picks:
                bounds=(F(l-b,k-j),F(h-a,k-j))
                lo=max(lo,min(bounds)); hi=min(hi,max(bounds))
                if lo>hi:
                    break
            else:
                ok=choose(lo,hi,picks+[(k,l,h)],at+1)
                if ok is not None:
                    return ok
    groups=sorted(groups.items(),key=lambda p:len(p[1]))
    return choose(3600-width,3600+width,[(0,*start)],0)


def screen(x,w,dev=F(18,100),offset=5,spurious=1):
    l,u=w
    a,b=l-offset-F(6001,1000),u+offset+F(6001,1000)
    cap=ceil((x[-1]-x[0])/(3600-dev))+2
    groups={}
    for k in range(-cap,cap+1):
        left=a+3600*k-abs(k)*dev
        right=b+3600*k+abs(k)*dev
        if left-6<x[0]+F(1,1000) or right+6>x[-1]-F(1,1000):continue
        if left-6<=u+1800 and right+6>=l-1800:continue
        groups[k]=bands(x,left,right,spurious)
    if len(groups)<2:raise ValueError('insufficient exposed cycles')
    return groups,viable(groups,(a,b),dev)


def raw(a,b):
    def hashed(path,expected):
        with Path(path).open('rb') as src:
            assert hashlib.file_digest(src,'sha256').hexdigest()==expected
    hashed(a,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    hashed(b,'266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    with open(a,encoding='utf-8-sig') as f:
        v=[r for r in csv.DictReader(f) if r['Tag']=='sw061b']
    D=sorted((F(r['TsTo']),r['REC'],r['Focal']) for r in v)
    C=Counter(t for t,_,_ in D)
    good=lambda t:C[t[0]]==1 and t[2] in ['0.0','1.0','0','1']
    W=[(z[0]-10,y[0]+10) for y,z in pairwise(D)
       if good(y) and good(z) and y[1]==z[1] and 10<z[0]-y[0]<=20]
    assert len(W)==32
    def coda(r):
        n=int(F(r['nClicks']))
        return n>=4 and all(F(r[f'ICI{i}'] or '0')>0 for i in range(1,n))
    s=sorted({F(r['TsTo']) for r in v if coda(r)})
    with open(b,'rb') as f:
        x=sorted({F(r.split()[1].decode('ascii')) for r in f if b'"sw15_061b"' in r})
    return W,x,s


def tests():
    # Exact contacts at two boundaries retain an isolated displaced time.
    r=F('4.999')
    assert bands([-r,r],F('-0.1'),F('0.1'),0)==[(F('-0.1'),F('0.1'))]
    assert not bands([-r+F('0.001'),r],F('-0.1'),F('0.1'),0)
    assert bands([F(0)],0,0,1)==[(0,0)] and not bands([F(0)],0,0,0)
    # A sliver between two period grid points. It must be kept.
    p=F('3600.003')
    g={-1:[(-p,-p)],1:[(p,p)]}
    assert viable(g,(-1,1),F('.18'))==(0,p)
    assert viable(g,(-1,1),F('.002')) is None
    # At least two jointly incompatible cycles are needed here.
    assert viable({-1:[(-3600,-3600)],1:[(3601,3601)]},(-1,1),F('.18')) is None


if __name__=='__main__':
    tests()
    w,x,s=raw(*sys.argv[1:])
    print('input sizes',len(w),len(x),len(s))
    for name,z,e,f in [('search',x,5,1),('codas',s,0,0)]:
        print(name,'excluded gaps',[j for j,y in enumerate(w,1) if not screen(z,y,offset=e,spurious=f)[1]])
    for width in [F('.18'),F(60)]:
        for offset in [5,30]:
            g,t=screen(x,w[8],width,offset)
            a,b=w[8][0]-offset-F('6.001'),w[8][1]+offset+F('6.001')
            fails=[k for k in g if viable({k2:v for k2,v in g.items() if k2!=k},(a,b),width)]
            print('width offset',width,offset,'witness',bool(t),'viable omissions',fails)
    for f in range(35):
        g,t=screen(x,w[8],spurious=f)
        if t:
            print('first allowance',f,'relative phase',float(t[0]-sum(w[8])/2),'period',float(t[1]))
            break
    else:
        raise ValueError('Threshold not found in sweep')
