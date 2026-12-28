"""Exact synthetic checks for the unlimited-price length argument. Python 3.12.

No recording, external input, random seed, network or third-party library.
The checks exercise identities and small examples only.
"""
from collections import Counter
from fractions import Fraction as Z
from functools import cache
from itertools import product
from math import comb, lcm

ID = (1, 0, 0, 1)
Q = (1, 0, 0, 0)
HALF = Z(1, 2)


def add(m, n, k=1):
    return tuple(a+k*b for a, b in zip(m, n))


def scale(m, s):
    return tuple(s*a for a in m)


def mul(m, n):
    a, b, c, d = m
    e, f, g, h = n
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def det(m):
    a, b, c, d = m
    return a*d-b*c


def inverse(m):
    a, b, c, d = m
    return scale((d, -b, -c, a), Z(1, det(m)))


def physical(m):
    h = (1, 1, 1, -1)
    return scale(mul(h, mul(m, h)), HALF)


def mark(z, e, k):
    a, x, y, d = k
    v, w = (-z*(d-a)+e)/(2*y), (-z*(d-a)-e)/(2*x)
    return -z, v, w, z


def check_law(k, m, lam):
    a, x, y, d = k
    u, v, w, z = m
    e, t = v*y-w*x, det(m)
    assert u == -z and v*y+w*x == -z*(d-a)
    assert t == -z*z-v*w
    assert e*e == z*z*((d-a)**2+4*x*y)+4*t*x*y
    assert (2*y*z-w*(d-a))**2 == w*w*((a+d)**2-4*det(k))-4*y*y*t
    assert mark(z, e, k) == m
    f = add(scale(inverse(k), 2), ID, -1)
    r = add(ID, f, -1)
    labels = [add(scale(Q, HALF), m, s) for s in (-1, 1)]
    direct = [mul(r, b) for b in labels]
    fp = physical(f)
    dp = list(map(physical, direct))
    assert min(fp+dp[0]+dp[1]) > 0
    p = add(fp, add(*dp))
    assert p[0]+p[1] == p[2]+p[3] == 1
    assert det(p) == lam == -1+2*a/det(k)
    assert mul(inverse(add(ID, fp, -1)), add(*dp)) == physical(Q)
    assert mul(labels[1], labels[1])[0]-labels[1][0]**2 == v*w
    return fp, dp, labels


def laws():
    # A rational grid on both sides of zero. The two orientations
    # have equal z,T and opposite E. Rows at h=0 are also tested.
    a, x, y = Z(8, 5), Z(1, 50), Z(1, 60)
    for i in range(8):
        lam = Z(2*i-1, 5000)
        d = 2/(1+lam)+x*y/a
        k = a, x, y, d
        for z, w in product((Z(-1, 3000), Z(0), Z(1, 3000)),
                            (Z(-1, 300), Z(0), Z(1, 300))):
            v = (-z*(d-a)-w*x)/y
            e = v*y-w*x
            for sign in (-1, 1):
                m = mark(z, sign*e, k)
                assert det(m) == -z*z-v*w
                yield k, m, lam
    # At G=0 choose the eigenvalues so (d-A)^2+4xy is a square.
    # This gives exact rational neighborhoods on both sides of T=0.
    left, right = Z(8, 5), Z(2001, 1000)
    a = left*right/2
    d = left+right-a
    y = (a-left)*(right-a)/x
    k = a, x, y, d
    assert x*y > 0 and det(k) == 2*a
    for z, sign, correction in product((Z(-1, 3000), Z(1, 3000)),
                                       (-1, 1), (-1, 0, 1)):
        e = sign*z*(right-left+Z(correction, 100000))
        m = mark(z, e, k)
        assert (det(m) > 0)-(det(m) < 0) == correction
        yield k, m, Z(0)


def transcripts(k, law):
    f, direct, labels = law
    # Physical first returns versus the reduced gap matrices in the proof.
    any_return = inverse(add(ID, f, -1))
    even_return = inverse(add(ID, mul(f, f), -1))
    r = add(ID, f, -1)
    first, reduced = {}, {}
    for bit, (b, d) in enumerate(zip(labels, direct)):
        any_bit, even_bit = mul(any_return, d), mul(even_return, d)
        odd_bit = mul(f, even_bit)
        assert min(any_bit+even_bit+odd_bit) > 0
        assert add(even_bit, odd_bit) == any_bit
        first[bit] = (any_bit, d, mul(f, any_bit), even_bit, odd_bit)
        r0, r1 = mul(add(ID, physical(f), -1), b), mul(physical(f), b)
        half = scale(mul(k, b), HALF)
        reduced[bit] = (b, r0, r1, half, add(b, half, -1))
        assert tuple(map(physical, reduced[bit])) == first[bit]
    # The Hadamard basis change is its own inverse as a map on matrices.
    assert r == physical(add(ID, physical(f), -1))
    denominator = lcm(*(Z(v).denominator for table in (first, reduced)
                        for row in table.values() for op in row for v in op))
    def integers(table):
        return {(bit, j): tuple(int(v*denominator) for v in op)
                for bit, row in table.items() for j, op in enumerate(row)}
    a, b = integers(first), integers(reduced)
    mass = Counter()
    count = 0
    for bits, checks in product(product(range(2), repeat=4),
                                product(range(5), repeat=3)):
        u = v = ID
        for bit, action in zip(bits, (0,)+checks):
            u = mul(u, a[bit, action])
            v = mul(v, b[bit, action])
        assert sum(u) == 2*v[0] and v[0] >= 0
        mass[tuple((x+1)//2 for x in checks)] += v[0]
        count += 1
    assert len(mass) == 27 and set(mass.values()) == {denominator**4}
    return count


def interpolate():
    # Each polynomial has alternating signs at the n+1 prescribed nodes.
    # Verify the explicit weights and first n disappearing derivatives
    # for the limit, and the zero factor used in the projection argument.
    count = 0
    for n in (3, 5, 7, 9):
        for delta in (Z(1, 100), Z(1, 10000), Z(1, 1000000)):
            values = [(2*i-1)*delta for i in range(n+1)]
            nodes = [2/(1+x) for x in values]
            assert all(nodes[i] > nodes[i+1] for i in range(n))
            limit = [0]*(n+1)
            for i, point in enumerate(nodes):
                term = [Z(i+1)]
                for j, other in enumerate(nodes):
                    if i == j:
                        assert (point-2)+values[j]*point == 0
                        continue
                    term = [u-other*v for u,v in
                            zip([0]+term,term+[0])]
                assert (-1)**i*sum(c*point**j for j,c in enumerate(term)) > 0
                limit = [x+y for x,y in zip(limit, term)]
            norm = (n+1)*(n+2)//2
            assert limit[-1] == norm
            radius = max(abs(x-2) for x in nodes)
            for j in range(n):
                coefficient = sum(limit[l]*comb(l,j)*2**(l-j)
                                  for l in range(j,n+1))
                assert abs(coefficient) <= norm*comb(n,j)*radius**(n-j)
            count += 1
    return count

# Small symbolic calculation over integer polynomials. Transient symbols
# v,w,x,y are eliminated when a coordinate path returns to state 1.
def mon(s):
    return ''.join(sorted(s))


def plus(c, s, multiplier=1):
    for key, value in s:
        c[key] += multiplier*value


def clean(c):
    return tuple((key,value) for key,value in c.items() if value)


@cache
def expand(s):
    # A mixed pair can create halves, so keep exact fractions.
    for pair, terms in RULES:
        if all(s.count(x) >= pair.count(x) for x in set(pair)):
            rest = s
            for x in pair:
                rest = rest.replace(x,'',1)
            total = Counter()
            for word, c in terms:
                plus(total, expand(mon(rest+word)), c)
            return clean(total)
    assert not set(s).intersection('vwxy') and s.count('E') <= 1
    return ((s, 1),)


RULES = (
    ('vw', (('T',-1),('zz',-1))),
    ('xy', (('Ad',1),('H',-1))),
    ('vy', (('zA',HALF),('zd',-HALF),('E',HALF))),
    ('wx', (('zA',HALF),('zd',-HALF),('E',-HALF))),
    ('EE', (('zzdd',1),('zzAd',2),('zzAA',1),('zzH',-4),
            ('TAd',4),('TH',-4))),
)

# Gap factors already include one H per gap after denominator clearing.
LETTERS = {
    'Q': (('',1), None, None, None),
    'M': (('z',-1), ('v',1), ('w',1), ('z',1)),
    '0': (('H',1), None, None, ('H',1)),
    '+': (('HA',1), ('Hx',1), ('Hy',1), ('Hd',1)),
    '-': (('d',1), ('x',-1), ('y',-1), ('A',1)),
}


@cache
def paths(word):
    if not word:
        return ((('',1),), ())
    previous = paths(word[:-1])
    out = [Counter(), Counter()]
    for i, j in product(range(2),repeat=2):
        cell = LETTERS[word[-1]][2*i+j]
        if cell is not None:
            x,c = cell
            for word0, value in previous[i]:
                out[j][mon(word0+x)] += c*value
    return tuple(map(clean,out))


def pair(first, update=None, keep=True):
    rows = [(first, first)] if keep else []
    if update:
        rows.extend([(first, update), (update, first)])
    result = Counter()
    for left,right in rows:
        for x,a in left.items():
            for y,b in right.items():
                result[x,y] += a*b
    return clean(result)


def slots(first, second):
    # H=det K, L=H*lambda, W=H*s, Z=H*(lambda-s), P=lambda.
    # This local s is 2q-1 in the published slot notation.
    k = {'':1,'C':1}
    ops = {'H':pair(k), 'L':pair(k,{'C':-2,'CQ':2}),
           'W':pair(k,{'':-2,'Q':2,'C':-2,'CQ':2}),
           'Z':pair(k,{'':2,'Q':-2},False),
           's':pair({'':1},{'':-2,'Q':2}),
           'P':pair({'':1},{'R':-1,'RQ':1}),
           '':pair({'':1})}
    def reduce(w):
        if 'CR' not in w:
            return [(w,1)]
        return [(w.replace('CR','C'),2),(w.replace('CR','R'),-1)]
    total = Counter()
    for ((a,b),c), ((x,y),d) in product(ops[first],ops[second]):
        for (l,f),(r,g) in product(reduce(a+x),reduce(b+y)):
            total[l,r] += c*d*f*g
    return clean(total)


def isolated(x):
    b = [('',1),('Q',-1)]
    if not x:
        return b
    gap,price = {'s':('',-2),'P':('R',-1)}[x]
    return b+[(a+gap+c,price*i*j) for (a,i),(c,j) in product(b,repeat=2)]


def short_plan(j):
    recipes = [('H','')] if j == 0 else [('L','')] if j == 1 else (
        [('W','s'*(j-1))]+[('Z','P'*k+'s'*(j-1-k)) for k in range(j)])
    words = Counter()
    for name,later in recipes:
        for ((u,v),c),(a,x),(b,y),(d,z) in product(
                slots(name,later[:1]),isolated(''),isolated(''),isolated(later[1:])):
            words['M'+a+u+b+'M'+v+'M'+d+'M'] += c*x*y*z
            words['M'+a+u+'M'+d+'M'+v+b+'M'] -= c*x*y*z
    total = Counter()
    for word,c in words.items():
        marks = []
        last = ''
        for letter in word:
            if letter in 'RC':
                assert not last and marks
                last = letter
            else:
                marks.append(last+letter)
                last = ''
        assert not last and len(marks)<=10
        r,p = word.count('R'),word.count('C')
        assert (r == 0 and p <= 2) or (r <= 2 and p <= 1)
        total[tuple(marks)+('Q',)*(10-len(marks))] += c
    return clean(total)


def moments(plans,k,m,lam):
    f = add(scale(inverse(k),2),ID,-1)
    r = add(ID,f,-1)
    c = add(k,ID,-1)
    values = {'Q':Q,'M':m,'CQ':mul(c,Q),'CM':mul(c,m),
              'RQ':mul(r,Q),'RM':mul(r,m)}
    scale0 = lcm(*(Z(v).denominator for row in values.values() for v in row))
    letters = {key:tuple(int(v*scale0) for v in row) for key,row in values.items()}
    @cache
    def column(w):
        if not w:
            return 1,0
        u,v = column(w[1:])
        a,b,c,d = letters[w[0]]
        return a*u+b*v,c*u+d*v
    h = m[1]*m[2]
    for j,plan in enumerate(plans):
        actual = sum(coefficient*column(w)[0] for w,coefficient in plan)
        assert actual == scale0**10*h**2*det(k)*lam**j
    column.cache_clear()
    return len(plans)


def evaluations(n):
    k,m,_ = list(laws())[1]
    result = []
    for xi in (Z(0),Z(7,3),Z(-2,5)):
        change = (1,xi,0,1)
        left = mul(mul(change,k),inverse(change))
        mark0 = mul(mul(change,m),inverse(change))
        a,x,y,d = left
        u,v,w,z = mark0
        assert u == -z and v*y+w*x == -z*(d-a)
        result.append(({'Q':Q,'M':mark0,'0':ID,'+':left,'-':inverse(left)},
                       dict(T=det(mark0),z=z,E=v*y-w*x,A=a,d=d,H=det(left))))
    def compare(word,coeffs):
        for letters,params in result:
            matrix = ID
            for key in word:
                matrix = mul(matrix,letters[key])
            value = 0
            for key,c in coeffs:
                for x in key:
                    c *= params[x]
                value += c
            assert value == matrix[0]*params['H']**(n-1)
    return compare


def symbolic(n):
    compare = evaluations(n)
    count = surviving = max_degree = 0
    for marks, gaps in product(product('MQ',repeat=n),
                               product('0+-',repeat=n-1)):
        word = marks[0]+''.join(x+y for x,y in zip(gaps, marks[1:]))
        m = marks.count('M')
        reduced = Counter()
        for symbol,c in paths(word)[0]:
            plus(reduced, expand(symbol), c)
        compare(word,clean(reduced))
        shifted = Counter()
        for symbol,c in clean(reduced):
            surviving += 1
            i,l,e,a,d,h = (symbol.count(x) for x in 'TzEAdH')
            mu = 2*i+2*l+e
            kappa = 2*d+2*h+e
            assert mu >= abs(kappa-2*(n-1))
            assert 2*i+l+e == m and e+a+d+2*h <= 3*(n-1)
            # Laurent power of H before clearing the denominator.
            p = h-(n-1)
            assert -p <= gaps.count('-') and p+a+d+e <= gaps.count('+')
            quota = min(gaps.count('-'), gaps.count('+'))
            assert p >= -quota or p+a+d+e <= quota
            rest = symbol.replace('d','')
            for j in range(d+1):
                shifted[mon(rest+'I'*(d-j)+'A'*j)] += (-1)**j*comb(d,j)*c
        for symbol,c in clean(shifted):
            degree = sum(symbol.count(x) for x in 'zEA')
            assert degree <= n-m+1
            max_degree = max(max_degree,degree)
        count += 1
    assert count == 2**n*3**(n-1)
    return count, surviving, max_degree


def rank(rows):
    # Small exact eliminations over rationals.
    basis = {}
    for row in rows:
        a = list(row)
        for i in range(len(a)):
            v = a[i]
            if not v:
                continue
            if i not in basis:
                basis[i] = [Z(b,v) for b in a]
                break
            a = [b-v*c for b,c in zip(a,basis[i])]
    return len(basis)


def lower(r, quota):
    # Independent check of the last degree count. Work at V, before
    # dividing by h. At each M degree apply the condition T=-z^2.
    n = 2*r-1
    g = max(r,n-quota)
    width = max(n, 2*(n-quota))
    N = n+2*g+2+2*(g%2)
    limit = N-n-3
    basis = [[],[]]
    for m,e in product(range(N+1),range(2)):
        possibilities = []
        for i in range(m//2+1):
            l = m-2*i-e
            if l>=0 and 2*i+2*l+e>=width-2 and m+l+e<=limit:
                possibilities.append((i,l))
        # At T=-z^2 a singleton must vanish. With two terms the
        # only possible combination is proportional to T+z^2.
        assert len(possibilities)<=2
        if len(possibilities)==2:
            (i,k),(j,l) = possibilities
            assert j==i+1 and k==l+2
            basis[e].append((i,l))
    s = g-1
    if g%2 == 0:
        assert basis == [[],[]]
        return N,0,0,0
    counts = (s, 0) if quota < r else (s, s-1)
    assert all(len(basis[e])==counts[e] and all(i+l==s-1-e for i,l in basis[e])
               for e in range(2))
    assert s % 2 == 0
    # Rational rotations around E=z*(right-left). Both orientations
    # admit opposite points (T,z) and (-T,-z) at the same K.
    left, right = Z(8,5), Z(2001,1000)
    a = left*right/2
    d = left+right-a
    x = Z(1,50)
    y = (a-left)*(right-a)/x
    k = a,x,y,d
    rows = [[],[]]
    examined = 0
    for j in range(1,s+1):
        p = Z(j,10**6*s)
        c,b = (1-p*p)/(1+p*p),2*p/(1+p*p)
        z0 = Z(1,3000)
        t0 = z0*z0*(right-left)**2*c*b/(2*x*y)
        assert 0<t0<z0*z0
        for direction,orientation in product((-1,1),repeat=2):
            z = direction*z0
            E = orientation*z0*(right-left)*(c+direction*b)
            m = mark(z,E,k)
            check_law(k,m,0)
            T = det(m)
            assert T == direction*t0 and m[1]*m[2] != 0
            for e in range(2):
                vec = [T**i*z**l for i,l in basis[e]]
                assert vec == [direction**(s-1-e)*t0**i*z0**l for i,l in basis[e]]
                if direction == orientation == 1:
                    rows[e].append(vec)
            examined += 1
    assert all(rank(rows[e])==len(basis[e]) for e in (0,1))
    return N,len(basis[0]),len(basis[1]),examined


def main():
    assert rank([[0,1],[1,1],[2,2]]) == 2
    assert rank([[1,2,3],[2,4,6],[3,6,9]]) == 1
    panel = list(laws())
    signs = Counter()
    checks = 0
    for j,(k,m,lam) in enumerate(panel):
        result = check_law(k, m, lam)
        h = m[1]*m[2]
        signs[(h>0)-(h<0)] += 1
        if j in (0, 1, 2, 20, 40, 100, 140, 144, 145, 147, 150, 155):
            checks += transcripts(k, result)
    print('Synthetic cases',len(panel),'with h negative / zero / positive',
          *(signs[k] for k in (-1,0,1)))
    print('Exact length-four word and answer comparisons',checks)
    print('Exact interpolation grids',interpolate())
    plans = [short_plan(j) for j in range(4)]
    print('Upper construction at r=2, length 10, distinct words per moment',
          *(len(row) for row in plans))
    print('Exact moment checks',sum(moments(plans,*case) for case in panel))
    print('N  words  surviving monomials  largest shear degree')
    for n in range(1,6):
        print(n,*symbolic(n))
    print('r  n  t  marks from published upper construction  lower-bound target')
    for r in range(2,11):
        n = 2*r-1
        t = r-1
        upper = n+2*r+(5 if r%2 else 3)
        candidate = 2*n+(4 if n%4==3 else 6)
        assert upper == candidate
        print(r,n,t,upper,candidate)
    print('r | minimum lengths for J=0,...,r | ranks at J=r without / with E')
    total = checks = 0
    for r in range(2,11):
        n = 2*r-1
        values = []
        for quota in range(r+1):
            t = min(quota,r-1)
            g = n-t
            # The two published offers fit the quota.
            assert min(0,2*t) <= quota and min(n-t,t) <= quota
            assert g == max(r,n-quota)
            upper = n+2*g+(5 if g%2 else 3)
            N, x, y, tested = lower(r,quota)
            assert upper == N+1
            total += 1
            checks += tested
            values.append(upper)
        assert values[0] == 3*n+5
        assert values[-1] == 4*r+(4 if r%2 else 2)
        print(r, '|', *values, '|', x, y)
    print(total, 'quota cases |', checks, 'boundary evaluations, with repeats')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    main()
