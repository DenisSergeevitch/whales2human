"""Additional integer collisions. Same rational contraction test as extra.py."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extra import inverse


# k, number of clean nodes, optional extra fixed index (-1 means none),
# signed slot counts, initial nodes in millionths. Both end nodes stay fixed.
CASES = (
    (7,6,5, (403,-832,1011,-1316,1668,-935,12,-17,11,-5),
     (0,16891,65798,125463,178730,199000,801417,859107,961001,1000000)),
    (8,6,5, (447,-933,1058,-1268,1517,-822,35,-55,33,-22,10),
     (0,17148,63736,124930,178502,199970,800061,835458,909084,976672,1000000)),
    (8,6,6, (451,-917,1039,-1244,1489,-819,38,-59,37,-26,11),
     (0,16560,63978,123761,178134,199185,801000,835280,912147,974749,1000000)),
    (9,6,-1, (72,-306,747,-1406,2119,-1227,45,-76,56,-45,21),
     (500,36510,87868,142066,184082,199980,800016,837066,912458,976291,1000000)),
    (10,7,6, (-43,131,-283,572,-1013,1500,-865,261,-471,378,-306,267,-128),
     (0,11706,45203,92831,144210,184488,199996,800002,823389,879106,939617,984064,1000000)),
    (10,7,6, (-41,127,-278,567,-1008,1495,-863,261,-471,378,-307,268,-128),
     (0,11697,45133,92888,144192,184496,199990,800011,823403,879139,939736,984005,1000000)),
    (10,7,6, (-27,96,-244,531,-967,1452,-842,265,-477,384,-312,272,-131),
     (0,11143,44981,92621,143943,184325,199800,800272,823549,879485,939565,984159,1000000)),
)

def check(k,cut,lock,w,seed):
    x = [F(n,10**6) for n in seed]
    free = [j for j in range(1,len(x)-1) if j!=lock]
    assert len(x)==len(w) and len(free)==k and sum(w)==0 and sum(w[cut:])==1
    for step in range(5):
        A = inverse([x[i] for i in free],[w[i] for i in free])
        f = [sum(v*a**d for v,a in zip(w,x))/d for d in range(1,k+1)]
        h = [sum(a*b for a,b in zip(row,f)) for row in A]
        if step!=4:
            for i,v in zip(free,h):
                x[i] = F(round((x[i]-v)*10**40),10**40)
    r = F(1,10**18)
    assert 0<=x[0] and x[-1]<=1 and min(b-a for a,b in zip(x,x[1:]))>2*r
    assert x[cut-1]+r<F(1,5) and x[cut]-r>F(4,5)
    assert max(map(abs,h))<r/2
    assert max(sum(map(abs,row)) for row in A)*(k-1)*sum(abs(w[i]) for i in free)*r<F(1,2)
    total = sum(v for v in w if v>0)
    T = sum(v for v in w[cut:] if v>0)
    assert total<=3109
    print('k',k,'slots per side',total,'thresholds',T,'through',T+3109-total)
    return x


if __name__ == '__main__':
    for case in CASES:
        check(*case)
