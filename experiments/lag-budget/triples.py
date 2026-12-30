"""Audit the two examples from their input matrices. No recurrence or fitted lag weights."""
from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chain import examples


def determinant(a):
    if not a:
        return F(1)
    return sum((-1)**j * v * determinant([r[:j]+r[j+1:] for r in a[1:]])
               for j, v in enumerate(a[0]))


def audit(k):
    alpha, _, w, posteriors = examples(k)
    assert determinant(w)
    saved = []
    for r in posteriors:
        # Solve R B = W one column at a time by Cramer's rule.
        det = determinant(r)
        assert det
        states = range(k)
        b = [[determinant([[w[u][j] if v == i else r[u][v]
                           for v in states] for u in states])/det
              for j in states] for i in states]
        p = [[sum(b[i][l]*r[l][j] for l in states) for j in states]
             for i in states]
        pi = [sum(alpha[l]*r[l][j] for l in states) for j in states]
        assert all(min(row) > 0 and sum(row) == 1 for row in [*b,*r,*p,pi])
        assert [sum(pi[i]*p[i][j] for i in states) for j in states] == pi
        # Joint probability of reporting label j and entering state h
        # given previous state i. The remaining mass is a miss.
        hit = {(i,j,h): F(3,4)*b[i][j]*r[j][h]
               for i,j,h in product(states,repeat=3)}
        for i,h in product(states,repeat=2):
            assert sum(hit[i,j,h] for j in states) == F(3,4)*p[i][h]
        acc = [sum(pi[i]*hit[i,h,h] for i in states)/(F(3,4)*pi[h])
               for h in states]
        assert min(acc) > F(99,100)
        near = far = value = F(0)
        for x,y,z in product(states,repeat=3):
            mass = pi[x]*p[x][y]*p[y][z]
            near += mass*(x != y)
            far += mass*(x != z)
            perm = F(sum((a != b)+(b != c) for a,b,c
                         in permutations((x,y,z))),6)
            value += mass*((x != y)+(y != z)-perm)
        assert value == F(2,3)*(near-far)
        print(k, *(f"{float(v):+.12f}" for v in (near,far,value)))
        saved.append((acc,near,pi,value))
    a,b = saved
    assert a[:2] == b[:2] and (a[2] == b[2]) == (k == 4)
    assert a[3] < 0 and a[3] == -b[3]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions on")
    print("roles  switch(1)      switch(2)       expected excess")
    for count in (3,4):
        audit(count)
