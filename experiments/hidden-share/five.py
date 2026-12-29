"""Five visible regimes per side. Exact physical-matrix check of every cell."""
from fractions import Fraction as F
from itertools import product
from math import lcm

I = (F(1), F(0), F(0), F(1))
Q = (F(1), F(0), F(0), F(0))
S = (F(1), F(1), F(1), F(-1))
SIZE = F(1,1000)


def add(x,y):
    return tuple(a+b for a,b in zip(x,y))


def scale(c,x):
    return tuple(c*a for a in x)


def mul(x,y):
    return tuple(x[i]*y[j]+x[i+1]*y[j+2] for i in (0,2) for j in (0,1))


def inv(x):
    return scale(1/(x[0]*x[3]-x[1]*x[2]),(x[3],-x[1],-x[2],x[0]))


def physical(x):
    return scale(F(1,2),mul(mul(S,x),S))


def mass(x):
    return sum(x)/2


def population(side):
    rho = 1+F(side,4)
    for u,weight,delta in (
        (F(1,2),F(76,81),F(-11,684)),
        (F(-1),F(1,36),F(11,36)),(F(2),F(1,36),F(11,36)),
        (F(-4),F(1,324),F(-11,36)),(F(5),F(1,324),F(-11,36))):
        a = F(1,5)+max(F(0),-delta)+side*delta
        g = (1-2*side)*delta/2
        f = g*u/(1-u)
        r = physical((a,f,g,rho))
        miss = add(I,scale(-1,r))
        x = (u,u,1-u,1-u)
        d = tuple(mul(r,physical(add(scale(F(1,2),Q),scale(sign*SIZE,x))))
                  for sign in (-1,1))
        assert min(miss+d[0]+d[1]) > 0
        p = add(miss,add(*d))
        assert p[0]+p[1] == p[2]+p[3] == 1
        assert p[0]*p[3]-p[1]*p[2] == 1-rho
        marks = tuple(mul(inv(r),m) for m in d)
        assert add(*marks) == (F(1,2),)*4
        h = mass(mul(marks[1],marks[1]))-mass(marks[1])**2
        assert h == SIZE*SIZE*u*(1-u) and h != 0
        # Three right-mark operators for unchecked, yes and no.
        ops = (marks,d,tuple(mul(miss,m) for m in marks))
        assert all(add(ops[1][i],ops[2][i]) == marks[i] for i in (0,1))
        yield weight,ops,min(miss+d[0]+d[1]),h


def compare():
    regimes = (list(population(0)),list(population(1)))
    for i,group in enumerate(regimes):
        assert len(group)==5 and sum(w for w,*_ in group)==1
        print("lambda",F(-i,4),"regimes",len(group),
              "smallest transition entry",min(row[2] for row in group),
              "smallest absolute covariance",min(abs(row[3]) for row in group))
    # A common integer denominator for all cells at each length.
    den = lcm(*(v.denominator for group in regimes for _,ops,_,_ in group
                for pair in ops for m in pair for v in m))
    total = lcm(*(w.denominator for group in regimes for w,*_ in group))
    kernel = []
    for side,group in enumerate(regimes):
        for w,ops,_,_ in group:
            mats = tuple(tuple(tuple(int(v*den) for v in m) for m in pair) for pair in ops)
            kernel.append((int(total*w)*(1-2*side),mats))

    def difference(word,gap,answer):
        value = 0
        for weight,ops in kernel:
            # Uniform stationary start, both initial numerators one.
            a,b = 1,1
            for i,j in enumerate(word):
                x,y,z,t = ops[answer if i == gap else 0][j]
                a,b = a*x+b*z,a*y+b*t
            value += weight*(a+b)
        return F(value,2*total*den**len(word))

    cells = 0
    for word in product((0,1),repeat=7):
        assert difference(word,None,0) == 0
        cells += 1
        for gap,answer in product(range(1,7),(1,2)):
            assert difference(word,gap,answer) == 0
            cells += 1
    print("seven-mark cells",cells,"all identical")
    assert cells == 1664
    for word in product((0,1),repeat=8):
        for gap in range(1,8):
            value = difference(word,gap,1)
            if value:
                print("eight marks","".join(map(str,word)),"yes after position",gap)
                print("lambda 0 minus lambda -1/4",value)
                return
    raise AssertionError("no separating cell")


if __name__ == "__main__":
    compare()
