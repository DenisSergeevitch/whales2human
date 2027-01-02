"""Direct path and marked-string checks. Run with python3 -IB check.py."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from construct import (PI, IX, I, BASE, pair, mul, inv, lin, norm, det,
                       diagonal, minimum)

START = (2,1,1)


def integer_matrices(matrices):
    scale = lcm(*(x.denominator for m in matrices for row in m for x in row))
    result = tuple(tuple(tuple(int(x*scale) for x in row) for row in m)
                   for m in matrices)
    return scale,result


def step(v,mat):
    return tuple(v[0]*mat[0][i]+v[1]*mat[1][i]+v[2]*mat[2][i] for i in IX)


def words(gap,marks):
    """Unconditional mass starting at an arbitrary true step with a mark."""
    scale,(miss,*label) = integer_matrices((gap,*marks))

    def visit(v,den,suffix):
        yield suffix,F(sum(v),den)
        if len(suffix)<7:
            for k in IX:
                for j in IX:
                    yield from visit(step(v,label[j]),den*scale,suffix+(k,j))
                v,den = step(v,miss),den*scale

    for i in IX:
        yield from visit(step(START,label[i]),4*scale,(i,))


def paths(p):
    """All true paths. Average changes minus the permutation mean by counts."""
    scale,(m,) = integer_matrices((p,))
    ans = {}
    for n in range(3,9):
        total = weighted = 0
        for path in product(IX,repeat=n):
            transitions = 0
            value = START[path[0]]
            for i,j in zip(path,path[1:]):
                value *= m[i][j]
                transitions += i != j
            counts = [path.count(i) for i in IX]
            total += value
            weighted += value*(n*transitions - n*n + sum(v*v for v in counts))
        assert total == 4*scale**(n-1)
        ans[n] = F(weighted,n*total)
    return ans


def calibration(gap,marks,r):
    # Report-by-destination joint frequencies, before conditioning on retention.
    joint = tuple(step(PI,m) for m in marks)
    z = sum(map(sum,joint))
    assert all(sum(joint[i]) == PI[i]*z for i in IX)
    assert all(joint[i][j] == sum(joint[i])*r[i][j] for i,j in product(IX,repeat=2))
    accuracy = tuple(joint[j][j]/sum(row[j] for row in joint) for j in IX)
    assert accuracy == tuple(r[i][i] for i in IX)
    specific = min(marks[j][i][j]/sum(mark[i][j] for mark in marks)
                   for i,j in product(IX,repeat=2))
    return accuracy,specific


def check_similarity(q,p,gap,marks,r):
    # Calculate reported pairs, lag two and direct probabilities by summing operators.
    direct = tuple(tuple(sum(m[i]) for m in marks) for i in IX)
    retain = lin(*((1,m) for m in marks))
    next_report = inv(lin((1,I),(-1,gap)))
    k = mul(next_report,direct)
    assert q == mul(r,k)
    c = mul(r,direct)
    h = mul(mul(mul(r,next_report),retain),k)
    assert h == mul(q,q)
    e = lin((1,I),(-1,mul(c,inv(q))))
    w = lin((1,e),(1,mul(mul(mul(c,inv(q)),h),inv(q))))
    assert p == mul(mul(inv(r),w),r) and det(p) == det(w)
    return w


def main():
    stats = Counter()
    seen = {}
    print("A all n. B fixed n=3. '+' and '-' specify rotation, not contrast.")
    print("family error mode min_class min_transition condQ detP")
    for family in ("A","B"):
        for denom in (10,100,1000,10000):
            err = F(1,denom)
            modes = ("none","quarter","edge") if family == "A" else ("none","quarter")
            for mode in modes:
                q,f,v,models = pair(err,family,mode)
                base_marks = tuple(tuple(tuple(v[i][j] if j == k else F(0) for k in IX)
                                         for i in IX) for j in IX)
                reference = dict(words(f,base_marks))
                assert len(reference) == 2460
                vals = []
                for side,(p,gap,marks,r) in zip((1,-1),models):
                    accuracy,specific = calibration(gap,marks,r)
                    vals.append((min(accuracy),specific))
                    assert min(accuracy)>1-err
                    assert reference == dict(words(gap,marks))
                    stats["string probabilities vs canonical law"] += len(reference)
                    w = check_similarity(q,p,gap,marks,r)
                    if p not in seen:
                        seen[p] = paths(p)
                        stats["weighted true paths"] += sum(3**n for n in range(3,9))
                    powers = [I]
                    for _ in range(7):
                        powers.append(mul(powers[-1],p))
                    c = [diagonal(m)-diagonal(BASE) for m in powers]
                    assert all(c[j] == -det(p)*c[j-2] for j in range(2,8))
                    for n,score in seen[p].items():
                        value = sum(F(2*(n-j),n)*(c[j]-c[1]) for j in range(2,n))
                        assert value == score
                        if family == "A" or n == 3:
                            assert value*side < 0
                        else:
                            assert value < 0
                    if mode == "none":
                        print(" ",family,err,("+" if side==1 else "-"),
                              "switch %.9f  H3 %+.9g  H8 %+.9g" %
                              (1-diagonal(p),seen[p][3],seen[p][8]))
                assert vals[0][0] == vals[1][0]
                print(family,err,mode,"%.8f %.8f %.6g %.9g" %
                      (vals[0][0],min(x[1] for x in vals),norm(inv(q)),det(w)))
                if mode == "edge":
                    assert norm(inv(q))<20
                if (family,mode) == ("B","none"):
                    assert norm(inv(q)) == 10
                stats["pairs"] += 1
    print("distinct true kernels",len(seen))
    for key,value in sorted(stats.items()):
        print(key,value)
    print("exact agreement before decimal display")


if __name__ == "__main__":
    main()
