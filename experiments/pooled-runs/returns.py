"""Additional exact checks after dropping the common-return restriction."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import model

IDX = range(3)


def mul(m,n):
    return tuple(tuple(sum(m[i][k]*n[k][j] for k in IDX) for j in IDX) for i in IDX)


def det(m):
    return sum(m[0][i]*(m[1][(i+1)%3]*m[2][(i+2)%3]-
                        m[2][(i+1)%3]*m[1][(i+2)%3]) for i in IDX)


def reverse(m,pi):
    return tuple(tuple(pi[j]*m[j][i]/pi[i] for j in IDX) for i in IDX)


def stationary(m):
    # Directed trees into each state.
    def weight(i):
        j,k = (i+1)%3,(i+2)%3
        return m[j][i]*m[k][i]+m[j][k]*m[k][i]+m[k][j]*m[j][i]
    row = [weight(i) for i in IDX]
    return tuple(x/sum(row) for x in row)


def compare(pi,m,stats):
    assert all(min(row)>=0 and sum(row)==1 for row in m)
    assert tuple(sum(pi[i]*m[i][j] for i in IDX) for j in IDX) == pi
    rev = reverse(m,pi)
    z = 1-pi[0]
    b = pi[1]/z
    q = 1-m[0][0]
    p = (1-z)*q/z
    r = 1-p
    theta = (pi[1]*m[1][2]+pi[2]*m[2][1])/(z*r)
    w = m[0][1]/q
    delta = w*m[1][0]+(1-w)*m[2][0]-p
    assert delta == (w-b)*(m[1][0]-m[2][0])
    s = sum(v*v for v in pi)
    c,u = [1-s],[z]
    power = m
    for j in range(1,9):
        c.append(sum(pi[i]*power[i][i] for i in IDX)-s)
        u.append(power[0][0]-pi[0])
        power = mul(power,m)
    disc = u[0]*u[2]-u[1]*u[1]
    assert disc == z*q*delta
    forward,back = (v[1][0] == v[2][0] for v in (m,rev))
    assert bool(disc) == (not forward and not back)
    if disc:
        stats["unequal both ways"] += 1
        t = (u[0]*u[3]-u[1]*u[2])/disc
        d = (u[1]*u[3]-u[2]*u[2])/disc
        stats["complex pair"] += t*t < 4*d
        stats["repeated pair"] += t*t == 4*d
    else:
        stats["common both ways" if forward and back else
              ("forward only" if forward else "reverse only")] += 1
        oriented = m if forward else rev
        imbalance = b*oriented[1][2]-(1-b)*oriented[2][1]
        fit = model(p,q,b,theta,imbalance)
        assert fit.transition == oriented
        t,d = fit.second+fit.third,fit.second*fit.third
        for matrix in (m,rev):
            for y,want in (((0,),fit.same_bab),((1,2),fit.same_bbb)):
                top = bottom = F(0)
                for i,j,k in product((1,2),y,(1,2)):
                    mass = pi[i]*matrix[i][j]*matrix[j][k]
                    top += mass*(i==k)
                    bottom += mass
                assert top == want*bottom
    assert t == sum(m[i][i] for i in IDX)-1 and d == det(m)
    for j in range(2,9):
        assert c[j] == t*c[j-1]-d*c[j-2]
    stats["lag checks 2 to 8"] += 7
    return delta,u,F(2,3)*(c[2]-c[1])


def words3(pi,m):
    result = Counter()
    for i,j,k in product(IDX,repeat=3):
        result[bool(i),bool(j),bool(k)] += pi[i]*m[i][j]*m[j][k]
    return result


def nearby():
    p,q,b = F(1,4),F(5,6),F(3,4)
    g = 1-b
    z = q/(p+q)
    pi = (1-z,z*b,z*g)
    a = F(1,4)
    for scale in (1,10,100):
        target = F(1,4096*scale)
        answers = []
        for w in (F(5,16),F(11,16)):
            h = target/(w-b)
            p1,p2 = p+g*h,p-b*h
            d = p*(w-b)-b*g*h
            x,y = (a+d)/(2*b),(a-d)/(2*g)
            m = ((1-q,q*w,q*(1-w)),(p1,1-p1-x,x),(p2,y,1-p2-y))
            assert min(map(min,m))>0 and b*x+g*y==a
            delta,u,h3 = compare(pi,m,Counter())
            assert delta==target and 1-sum(pi[i]*m[i][i] for i in IDX)==F(15,26)
            answers.append((words3(pi,m),u,h3))
        (v,u,c),(w,r,k) = answers
        assert v==w and u[:3]==r[:3] and u[3]!=r[3] and c<0<k
        print("departure",target,"lag-three difference %.10g"%abs(u[3]-r[3]),
              "H3 %.8g %.8g"%(c,k))


def main():
    stats = Counter()
    values = tuple(F(i,4) for i in range(5))
    for p,q,b in product(values[1:-1],repeat=3):
        for u,v in product(values,repeat=2):
            theta = b*u+(1-b)*v
            d = (1-p)*(b*u-(1-b)*v)
            if 0<=b+d/p<=1:
                pi,m,*_ = model(p,q,b,theta,d)
                compare(pi,m,stats)
                compare(pi,reverse(m,pi),stats)
    rows = [tuple(F(v,5) for v in row) for row in product(range(1,4),repeat=3)
            if sum(row)==5]
    for m in product(rows,repeat=3):
        compare(stationary(m),m,stats)
    assert stats["lag checks 2 to 8"] == (2*465+216)*7
    for k,v in sorted(stats.items()):
        print(k,v)
    nearby()


if __name__ == "__main__":
    main()
