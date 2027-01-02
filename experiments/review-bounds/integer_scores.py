"""Exact interval certificates for separating small changes in the occupied count."""
import math
from fractions import Fraction as F

N=3109
UNIT=10**9
D=2048


def poly(weights):
    """Power coefficients in z=5x, with denominator 5^k removed."""
    k=len(weights)-1
    return [math.comb(k,j)*5**(k-j)*sum((-1)**(j-i)*math.comb(j,i)*weights[i]
                                            for i in range(j+1)) for j in range(k+1)]


def bounds(weights):
    # de Casteljau on [0,1] with integer control points scaled by UNIT*5^k.
    k=len(weights)-1
    layer=weights[:]
    points=[]
    for i in range(k+1):
        points.append(layer[0]*5**(k-i))
        layer=[4*a+b for a,b in zip(layer,layer[1:])]
    # Validate that the polynomial reconstructed from these control points agrees identically.
    assert poly(weights)==[math.comb(k,j)*sum((-1)**(j-i)*math.comb(j,i)*points[i]
                                               for i in range(j+1)) for j in range(k+1)]
    # For 0<=z<=1, P'' is a convex combination of second differences times k(k-1).
    max2=max(abs(a-2*b+c) for a,b,c in zip(points,points[1:],points[2:]))*k*(k-1)
    co=poly(weights)
    # Interpolation at mesh points plus a rigorous curvature term per mesh interval.
    numerator=[v*D**(k-i) for i,v in enumerate(co)]
    def val(j):
        a=0
        for c in reversed(numerator):
            a=a*j+c
        return a
    height=max(abs(val(j)) for j in range(D+1))
    return F(height, UNIT*(5*D)**k)+F(max2,8*D**2*5**k*UNIT)


def two(weights):
    return bounds(weights),bounds([UNIT-w for w in reversed(weights)])


def cost(u,v,a):
    return (2*(N-a)+1)*u+(2*a-1)*v


def upward(x):
    return str(math.ceil(x*UNIT))


# Integer scores in units of one billionth, from zero to k yes votes.
SCORES={
 4:[28305,-1103909,16634116,-173200487,1467378075],
 6:[-11721,495933,-7474275,70418614,-464790861,1933992623,883511810],
 7:[-41315,1553044,-20009788,153429633,-766541177,2113934868,738913398,1017226148],
 8:[-109956,3747882,-42474581,276289386,-1115958916,2305435876,641526953,1050040718,997827129],
 9:[10352,-446951,6511761,-56306168,328725229,-1282605858,2690227023,466865842,1082733887,996119316],
 10:[25808,-1034153,13720916,-105784828,537087417,-1765662779,2989795148,326803589,1132936817,985687234,1000489426],
 11:[56498,-2121591,25956227,-181308529,817587999,-2331502444,3331502444,182412001,1181308529,974043773,1002121591,999943502]
}


def verify():
    for k,weights in SCORES.items():
        assert len(weights)==k+1
        u,v=(F(math.ceil(x*UNIT),UNIT) for x in two(weights))
        assert u+v<1
        last={4:1,6:4,7:22,8:77,9:121,10:905,11:3109}[k]
        assert max(cost(u,v,1),cost(u,v,last))<1
        print(k,'errors in billionths <=',upward(u),upward(v),
              'separates all thresholds 1 to',last)


if __name__=='__main__':
    verify()
