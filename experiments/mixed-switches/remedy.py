"""A fixed one-step sensitivity repair. Run with the same arguments as overflow.py."""
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from independent import read
from overflow import benefit, worst, pass_chance


if __name__=='__main__':
    words,_=read(Path(sys.argv[1]),Path(sys.argv[2]))
    limits=benefit(words,104,322,2)
    for d,x,y,b in ((2,31,21,1),(4,32,14,2)):
        design=d,x,y
        bound,e,m=worst(limits[b],design,b,len(words))
        tail=max(pass_chance(design,105,0,b),pass_chance(design,0,323,b))
        price=2888*x+3109*y
        print(d,x,y,b,'risk bound',float(bound),'maximizer',e,m,'tails',float(tail),
              'passes',max(tail,bound)<=Q(1,20),'cost',price/1000)
