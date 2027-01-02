"""Exact four-release obstruction and a comparison with the numerical solver."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import series
import numpy as np


def sym(a,b,c):
    return np.array([[Q(a),Q(b)],[Q(b),Q(c)]],dtype=object)


def check(D):
    assert D[0,0]>=0 and D[1,1]>=0 and D[0,0]*D[1,1]>=D[0,1]**2


def main():
    H=[sym(1,0,'1/2'),sym('1/2',0,1),
       sym('3/8','-1/8','3/8'),sym('3/8','1/8','3/8')]
    I=sym(1,0,1)
    changes=[sym(-3,0,1),sym(1,0,-3),sym(1,3,1),sym(1,-3,1)]
    for k in range(5):
        G=I if k==0 else I+changes[k-1]*Q(1,100)
        t=Q(1,4) if k==0 else Q(251,1000)
        samples=[h for i,h in enumerate(H,1) if i!=k]
        for h in samples:
            check(G-h)
            check(h-t*G)
        a,b,_,_,_=series.solve(np.array(samples,dtype=float),check=True)
        if k==0:
            assert a<=.25<=b
        else:
            assert a>=.251
        print('omitted',k,'exact feasible',t,'numerical t',f'{a:.9f}',f'{b:.9f}')
    print('all principal minors and numerical enclosures passed')


if __name__=='__main__':
    main()
