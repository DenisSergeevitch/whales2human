"""Outward geometric certificates for any history-dependent binary baseline."""
import subprocess
from fractions import Fraction as F
from pathlib import Path

Q = 1 << 30


def setup(s=1024, radius=12, odds=F(11,9)):
    assert 2 <= s <= 5000 and 1 < odds <= 2
    a,b=s+1,s
    k=1
    while a**k * odds.denominator < b**k * odds.numerator:
        k += 1
    # One additional interval for the unknown location of the left endpoint.
    width = k+1
    assert a**(width-1) * odds.denominator >= b**(width-1) * odds.numerator
    den=a**width-b**width
    # Ceiling increases weight on the smaller threshold (larger true value).
    weights=[(Q*(a**width-a**d*b**(width-d))+den-1)//den for d in range(1,width)]
    m=s*radius
    assert width < m and all(0 <= x <= Q for x in weights)
    base=[]
    # Outside +/- m, use the indisputable bound V <= 1. Within, bracket t.
    lo=hi=Q
    for _ in range(m):
        lo=lo*b//a
        hi=(hi*b+a-1)//a
        base.append((Q-lo,hi))
    base.reverse()
    hi=Q
    for i in range(m+1):
        # high=20 Q discards large thresholds, since the trivial cap is one.
        base.append((0,min(20*Q,hi)))
        hi=min(20*Q,(hi*a+b-1)//b)
    return width,weights,base


def upper(binary, steps=617, s=1024, radius=12, odds=F(11,9)):
    width,w,rows=setup(s,radius,odds)
    command=f"{s*radius} {width} {steps} 0 {Q}\n"
    command+=" ".join(map(str,w))+"\n"
    command+="".join(f"{v} {t} 0\n" for v,t in rows)
    r=subprocess.run([str(Path(binary).resolve())],text=True,input=command,
                     check=True,capture_output=True,timeout=600)
    bounds={}
    for line in r.stdout.splitlines():
        n,b,j,_=map(int,line.split())
        assert 0 < b <= 20*Q
        bounds[n]=(F(b,20*Q),j)
    assert list(bounds)==list(range(1,steps+1))
    return bounds


def report(binary,ns,s,steps=617,radius=12):
    caps=upper(binary,steps,s,radius)
    return {"denominator":20*Q, "s":s, "radius":radius, "width":setup(s,radius)[0],
            "excluded_through": max(n for n,(v,i) in caps.items() if v<F(4,5)),
            "caps": {str(n): [int(caps[n][0]*20*Q),caps[n][1]] for n in sorted(ns) if n<=steps}}
