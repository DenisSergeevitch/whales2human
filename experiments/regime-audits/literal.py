"""Post-publication check of the general length formula for T-4245.

Literal signed words. Python 3.12. Uses the finite law grid from length.py.
No external inputs. Retain all opposite signs and duplicate words.
"""
from fractions import Fraction as H
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import length as src

SCORES=((0,1),(1,0),(-1,1))


def words(n,j):
    """Emit each choice separately. A gap precedes a mark with code 2 or 3.

    0 = Q, 1 = A. The marker '+' means exact adjacency at that gap.
    A trace factor produces a left or right A on the first commutator.
    """
    assert 0<=j<=n and n%2==1
    for changes in product(('L','R','-'),repeat=n-1):
        a,b=changes.count('L'),changes.count('R')
        for left,right in product(('10','01'),repeat=2):
            prefix='1'*a+left+'1'*b+right+'1'
            s0=(-1)**(1+(left=='01')+(right=='01')+changes.count('-'))
            for extra in product(('', '0'),repeat=j+1):
                pieces=[prefix,extra[0]]
                for i in range(1,n+1):
                    if i<=j:
                        pieces.extend(('+',extra[i]))
                    if i<n:
                        pieces.append('11' if changes[i-1]=='-' else '1')
                pieces.append('1')
                word=''.join(pieces)
                assert word[0]!='+' and '++' not in word
                assert word.count('+')==j
                stream=word.replace('+0','2').replace('+1','3')
                assert len(stream)<=2*n+5+j
                yield s0*(-1)**extra.count('0'),stream


def properties(law):
    p,q,m,w=src.operators(law)
    mean=sum(src.move(w,m[1]))
    h=sum(src.move(src.move(w,m[1]),m[1]))-mean**2
    d=[src.det(a)for a in (m[1],m[0],src.minus(m[1],m[0]))]
    return h,src.trace(q)-1,d


def select(n,laws):
    if n<=3:
        return laws
    found={}
    for law in laws:
        h,q,d=properties(law)
        if not h:
            continue
        if n==7:
            if q and all(d):
                return [law]
            continue
        key=(h>0,(q>0)-(q<0))
        found.setdefault(key,law)
        if d[:2]==[0,0]:
            found.setdefault('third',law)
    if n==7:
        return [next(z for z in laws if all(properties(z)[:2]))]
    return list(found.values())


def model(law,score,n):
    """Change ordinary and direct mark probabilities to common integers."""
    f,d0,d1=law
    p,q,m,w=src.operators(law)
    def mix(x,y):
        return src.plus(src.times(score[0],x),src.times(score[1],y))
    a=mix(*m)
    ops=(q,a,src.plus(d0,d1),mix(d0,d1))
    scale=lcm(*(x.denominator for v in ops for x in v))
    den=lcm(*(x.denominator for x in w))
    numerals={str(k):tuple(int(x*scale) for x in v)for k,v in enumerate(ops)}
    start=tuple(int(x*den) for x in w)
    # Right side only.
    h=sum(src.move(src.move(w,a),a))-sum(src.move(w,a))**2
    weight=(2-src.trace(q))**3*h*h*src.det(a)**(n-1)
    target=[weight*(2-src.trace(p))**j for j in range(n+1)]
    return numerals,start,scale,den,target


def total(n,j,laws):
    cases=[model(law,s,n)for law in laws for s in SCORES]
    sums=[0]*len(cases)
    bound=2*n+5+j
    count=0
    longest=0
    for sign,word in words(n,j):
        count+=1
        longest=max(longest,len(word))
        for i,(mat,init,scale,den,_) in enumerate(cases):
            u,v=init
            for symbol in word:
                a,b,c,d=mat[symbol]
                u,v=u*a+v*c,u*b+v*d
            sums[i]+=sign*(u+v)*scale**(bound-len(word))
    assert longest==bound and count==4*3**(n-1)*2**(j+1)
    live=0
    for numerator,(_,_,scale,den,want) in zip(sums,cases,strict=True):
        assert H(numerator,den*scale**bound)==want[j]
        live+=int(want[j]!=0)
    return count,len(sums),live


def main():
    laws=list(src.grid())
    for n in (1,3,5,7):
        sample=select(n,laws)
        counts=[total(n,j,sample) for j in range(n+1)]
        print('checks',n,'laws',len(sample),'max marks',3*n+5,
              'terms per law and score',sum(v[0]for v in counts),
              'exact tests',sum(v[1]for v in counts),
              'nonzero',sum(v[2]for v in counts))


if __name__=='__main__':
    assert __debug__
    main()
