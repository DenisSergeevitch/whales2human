"""Exact overlap on the interior domain, by elimination over rationals."""
from fractions import Fraction as F


def interpolate(x):
    k = len(x)
    return [x[0]]+[(j*x[j-1]+(k-j)*x[j])/k for j in range(1,k)]+[x[-1]]


def curve(x):
    return [a+c-b-b for a,b,c in zip(x,x[1:],x[2:])]


def reconstruct(c):
    values = [F(0),F(0)]
    for v in c:
        values.append(v+2*values[-1]-values[-2])
    return values


def residuals(rows):
    e,r = [],[]
    for m in range(5,max(rows)+1):
        a,b,c = (rows[m-d] for d in range(3))
        stretch = curve(interpolate(reconstruct(b)))
        for k in range(1,len(a)-1):
            e.append(a[k]-b[k-1]-b[k]+c[k-1])
            r.append(a[k]-stretch[k])
    return e,r


def rank(columns):
    pivots = {}
    for c in columns:
        for i,v in enumerate(c):
            if not v:
                continue
            if i not in pivots:
                pivots[i] = [x/v for x in c]
                break
            for j in range(i,len(c)):
                c[j] -= v*pivots[i][j]
    return len(pivots)


def dimension(max_m):
    coordinates = [(m,j) for m in range(3,max_m+1) for j in range(m-2)]
    e_only,both,boundaries = [],[],[]
    for ij in coordinates:
        rows = {m:[F((m,j)==ij) for j in range(m-2)] for m in range(3,max_m+1)}
        e,r = residuals(rows)
        both.append(e+r)
        edge = []
        for m in (4,max_m):
            stretched = curve(interpolate(reconstruct(rows[m-1])))
            edge.extend(rows[m][k]-stretched[k] for k in (0,-1))
        boundaries.append(e+r+edge)
        e_only.append(e)
    a = len(coordinates)-rank(e_only)
    b = len(coordinates)-rank(both)
    c = len(coordinates)-rank(boundaries)
    assert a==2*max_m-5 and b==4 and c==0
    print(max_m,len(coordinates),a,b,c)


def tests():
    def h(n):
        return sum((F(1,j) for j in range(1,n+1)),start=F(0))
    additive,common = {},{}
    stretched = {3:curve([F(0),F(1),F(0)])}
    for m in range(3,16):
        additive[m] = curve([F(j**4+(m+1-j)**3) for j in range(1,m+1)])
        common[m] = curve([h(j-1)-3*h(m-j)+m*j for j in range(1,m+1)])
        if m>3:
            stretched[m] = curve(interpolate(reconstruct(stretched[m-1])))
    for name,rows in [('additive',additive),('stretched',stretched),('both',common)]:
        e,r = residuals(rows)
        assert any(e)==(name=='stretched')
        assert any(r)==(name=='additive')
        print(name,'first errors actual minus E and R',e[0],r[0])
    print('max m / coordinates / dimension E / E and R / plus edges at m=4 and max')
    for max_m in range(5,16):
        dimension(max_m)


if __name__=='__main__':
    tests()
