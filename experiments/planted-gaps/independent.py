"""T-4506. Exact absorption and recovery by null spaces.

Independent implementation after reading the primary calculation.
Only uses Python's standard library. All parameters are synthetic.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import isqrt

IX = range(2)
PAIRS = list(product(IX,repeat=2))
EYE = ((F(1),F(0)),(F(0),F(1)))


def mat(fn):
    return tuple(tuple(fn(i,j) for j in IX) for i in IX)


def data(nums,den):
    return mat(lambda i,j:F(nums[2*i+j],den))


def multi(*items):
    m,*rest = items
    for n in rest:
        m = mat(lambda i,j:m[i][0]*n[0][j]+m[i][1]*n[1][j])
    return m


def total(*items):
    return mat(lambda i,j:sum(m[i][j] for m in items))


def solve(system,rhs):
    """Gauss-Jordan with several columns of right hand sides."""
    n = len(system)
    rows = [list(map(F,line))+list(map(F,b)) for line,b in zip(system,rhs,strict=True)]
    for j in range(n):
        k = next(i for i in range(j,n) if rows[i][j])
        rows[j],rows[k] = rows[k],rows[j]
        rows[j] = [v/rows[j][j] for v in rows[j]]
        for i in range(n):
            if i!=j and rows[i][j]:
                rows[i] = [v-rows[i][j]*u for u,v in zip(rows[j],rows[i])]
    return tuple(tuple(row[n:]) for row in rows)


def example(name="boundary",noise=True,delta=F(0),order=(0,1)):
    """Parameters from fit.py, implementing the shift directly as row scaling."""
    true = data((8,12,11,9),20)
    missing = data((8,36,33,36),200)
    mark = data((8,2,7,3),10)
    if name=="double":
        true = data((8,2,2,8),10)
        missing = data((736,10,10,736),1000)
        mark = data((9,5,5,1),10)
    if name=="boundary":
        true = data((1,1,1,1),2)
    detect = [data(x,10) for x in ((2,3,4,7),(4,8,2,5),(8,6,3,2))]
    b = [F(n,n-int(noise)) for n in (10,5,4)]
    c = [mat(lambda i,j:b[k]*(1-detect[k][i][j])) for k in range(3)]
    mult = [1+delta/(b[0]*detect[0][i][i]) for i in IX]
    f = mat(lambda i,j:EYE[i][j]+mult[i]*(missing[i][j]-EYE[i][j]))
    d0 = mat(lambda i,j:mult[i]*(true[i][j]-missing[i][j])*mark[i][j])
    d1 = mat(lambda i,j:mult[i]*(true[i][j]-missing[i][j])*(1-mark[i][j]))
    new = [b[0]+delta,b[1],b[2]]

    def sensitivity(k,i,j):
        e = c[k][i][j]
        if i==j:
            e = (new[k]-mult[i]*(b[k]-missing[i][i]*e))/f[i][i]
        return 1-e/new[k]

    a = tuple(mat(lambda i,j:sensitivity(k,i,j)) for k in order)
    p = tuple(1-1/new[k] for k in order)
    return f,(d0,d1),a,p


def observations(model,plant=None):
    """All joint masses including the two possible answers.

    A state (x,h,i) stores a pending middle label x=0,1 or no pending
    mark x=2, whether the review has found anything, and the hidden role.
    """
    f,d,a,p = model
    if plant is None:
        plant = a
    kernel = total(f,*d)
    assert all(sum(row)==1 for row in kernel)
    assert all(t[i][j]>0 for t in (f,*d) for i,j in PAIRS)
    assert all(0<t[i][j]<1 for t in (*a,*plant) for i,j in PAIRS)
    assert all(0<=v<1 for v in p)
    # Unnormalized stationary masses at true steps and left report flux.
    pi = (kernel[1][0],kernel[0][1])
    flux = mat(lambda u,j:sum(pi[i]*d[u][i][j] for i in IX))
    denom = sum(map(sum,flux))
    states = list(product(range(3),IX,IX))
    at = {s:index for index,s in enumerate(states)}
    answers = {}
    for k in IX:
        size = len(states)
        lhs = [[F(i==j) for j in range(size)] for i in range(size)]
        rhs = [[F(0)]*4 for _ in states]
        for pos,(x,h,i) in enumerate(states):
            for j in IX:
                def go(next_x,value,rate):
                    lhs[pos][at[next_x,h,j]] -= value*(1-rate)
                    lhs[pos][at[next_x,1,j]] -= value*rate
                go(x,f[i][j],a[k][i][j])
                if x<2:
                    go(2,d[x][i][j],plant[k][i][j])
                else:
                    for y in IX:
                        rhs[pos][2*y+h] += d[y][i][j]
        absorption = solve(lhs,rhs)
        for x,h in product(range(3),IX):
            def cell(u,v):
                return sum(flux[u][i]*prob*absorption[at[x,status,i]][2*v+h]
                           for i in IX for status,prob in enumerate((1-p[k],p[k])))/denom
            answers[k,x,h] = mat(cell)
        for group in ((2,),(0,1)):
            assert sum(sum(map(sum,answers[k,x,h])) for x in group for h in IX)==1
    return answers


def cross(a,b):
    return tuple(a[i]*b[j]-a[j]*b[i] for i,j in ((1,2),(2,0),(0,1)))


def planes(matrices):
    """Two independent null vectors span the desired quadratic plane."""
    vectors = []
    for m in matrices:
        nulls = [cross(x,y) for x,y in combinations(m,2)]
        nonzero = [u for u in nulls if any(u)]
        if nonzero:
            v = nonzero[0]
            assert all(sum(x*y for x,y in zip(v,row))==0 for row in m)
            vectors.append(v)
    normals = [cross(x,y) for x,y in combinations(vectors,2)]
    normal = next(w for w in normals if any(w))
    assert all(sum(x*y for x,y in zip(normal,row))==0 for row in vectors)
    c,b,a = normal
    disc = b*b-4*a*c
    s = F(isqrt(disc.numerator),isqrt(disc.denominator))
    assert s>0 and s*s==disc and a
    return tuple((F(1),(-b+sign*s)/(2*a)) for sign in (-1,1))


def directions(operators):
    # Index i+k is the power of the second row coordinate. Similarly j+l.
    forms = []
    for v,w in combinations(operators,2):
        coeff = [[F(0)]*3 for _ in range(3)]
        for (i,j),(k,l) in product(PAIRS,repeat=2):
            coeff[i+k][j+l] += v[0][i][j]*w[1][k][l]-v[1][i][j]*w[0][k][l]
        forms.append(coeff)
    return planes([list(zip(*a)) for a in forms]),planes(forms)


def fit(tables):
    joint = [total(tables[0,x,0],tables[0,x,1]) for x in range(3)]
    g = joint[2]
    ops = [tuple(solve(g,h) for h in joint[:2])]
    z = []
    for k in IX:
        quiet = tables[k,2,0]
        z.append(solve(quiet,g))
        ops.append(tuple(multi(solve(quiet,tables[k,x,0]),z[k]) for x in IX))
    left,right = directions(ops)
    results = []
    for order in permutations(right):
        w0 = tuple(zip(*order))
        scales = solve(w0,((1,),(1,)))
        w = mat(lambda i,j:w0[i][j]*scales[j][0])
        r = multi(left,w)
        if any(r[i][i]<=0 or r[i][1-i]>=0 for i in IX):
            continue
        d = [tuple(multi(left,v,w) for v in group) for group in ops]
        e = [mat(lambda i,j:v[0][i][j]/d[0][0][i][j]) for v in d[1:]]
        raw = [multi(left,v,w) for v in z]
        lhs, rhs = [],[]
        for i,k in PAIRS:
            v = e[k][i][i]
            row = [F(0)]*4
            row[i] = v*r[i][i]-raw[k][i][i]
            row[k+2] = F(1)
            lhs.append(row)
            rhs.append((v,))
        first,second,b0,b1 = (item[0] for item in solve(lhs,rhs))
        scale,b = (first,second),(b0,b1)
        f = mat(lambda i,j:EYE[i][j]-scale[i]*r[i][j])
        marks = tuple(mat(lambda i,j:scale[i]*v[i][j]) for v in d[0])
        a = tuple(mat(lambda i,j:1-e[k][i][j]/b[k]) for k in IX)
        p = tuple(1-1/v for v in b)
        fitted = f,marks,a,p
        if observations(fitted)==tables:
            results.append(fitted)
    assert len(results)==1
    return results[0]


def reverse(model):
    def swap(m):
        return mat(lambda i,j:m[1-i][1-j])
    f,d,a,p = model
    return swap(f),tuple(map(swap,d)),tuple(map(swap,a)),p


def main():
    count = 0
    for name in ("primary","double","boundary"):
        for alarm in ((True,) if name=="boundary" else (False,True)):
            for shift in ((-1,0,1) if name=="boundary" else (0,)):
                for order in permutations(range(3),2):
                    model = example(name,alarm,F(shift,1000),order)
                    obs = observations(model)
                    result = fit(obs)
                    assert result in (model,reverse(model))
                    count += 1
    print("null-space fits and two-answer checks",count)
    left,right = [example(delta=F(t,1000)) for t in (-1,1)]
    for m,want in zip((left,right),(F(81,28000),F(-81,28000))):
        kernel = total(m[0],*m[1])
        lam = kernel[0][0]-kernel[1][0]
        assert lam == want
        print("true second eigenvalue",lam)
    first,second = observations(left),observations(right)
    changed = [key for key in first if first[key]!=second[key]]
    print("transported arms differing (reviewer, middle, answer)",sorted(changed))
    assert set(changed)=={(1,x,h) for x,h in PAIRS}
    misspecified = observations(right,(right[2][0],left[2][1]))
    assert misspecified == first
    assert fit(misspecified) in (left,reverse(left))
    print("all",4*len(first),"joint cells agree after changing B on planted events")
    print("assuming transport returns the opposite sign")


if __name__=="__main__":
    main()
