"""T-4506. Two transported mechanisms indistinguishable without middle labels."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from independent import (EYE, IX, PAIRS, data, mat, multi, total, solve,
                         observations, fit, reverse)


V = data((51,-1,-1,51),50)


def flip(m):
    return mat(lambda i,j:m[1-i][1-j])


def pair():
    p = data((51,49,49,51),100)
    f = data((1,2,2,1),10)
    d = mat(lambda i,j:p[i][j]-f[i][j])
    r = mat(lambda i,j:EYE[i][j]-f[i][j])
    r2,d2 = (multi(V,item,V) for item in (r,d))

    def transform(t):
        sensitivity = ((F(1,5),t),(t,F(7,10)))
        def transformed(m):
            return multi(V,mat(lambda i,j:m[i][j]*sensitivity[i][j]),V)
        u,v = transformed(f),transformed(d)
        z = mat(lambda i,j:v[i][j]/d2[i][j])
        w = mat(lambda i,j:u[i][j]+r2[i][j]*z[i][j])
        return sensitivity,z,w

    # Force the off-diagonal equalities by a single linear equation.
    a0,a1 = (transform(x)[2][0][1] for x in (0,1))
    t = a0/(a0-a1)
    sensitivity,z,w = transform(t)
    assert w[0][1]==w[1][0]==0
    scale = (z[0][0]-z[1][1])/(w[0][0]-w[1][1])
    ratio = 1-z[0][0]+scale*w[0][0]
    assert ratio == 1-z[1][1]+scale*w[1][1]

    label = data((8,2,7,3),10)
    marks = tuple(mat(lambda i,j:d[i][j]*(label[i][j] if k==0 else 1-label[i][j]))
                  for k in IX)
    alarm = (F(1,10),F(1,5))
    first = f,marks,(sensitivity,flip(sensitivity)),alarm
    new_f = mat(lambda i,j:EYE[i][j]-scale*r2[i][j])
    new_marks = tuple(mat(lambda i,j:scale*multi(V,m,V)[i][j]) for m in marks)
    new_a = mat(lambda i,j:1-(1-z[i][j])/ratio)
    second = new_f,new_marks,(new_a,flip(new_a)),tuple(1-(1-v)/ratio for v in alarm)
    return first,second


def operators(model):
    """Unrestricted and quiet operators, marginalizing each suppressed mark."""
    f,d,a,p = model
    r = mat(lambda i,j:EYE[i][j]-f[i][j])
    result = [solve(r,m) for m in d]
    for k in IX:
        failure = mat(lambda i,j:1-a[k][i][j])
        t = mat(lambda i,j:EYE[i][j]-f[i][j]*failure[i][j])
        for m in d:
            result.append(solve(t,mat(lambda i,j:(1-p[k])*m[i][j])))
        result.append(solve(t,mat(lambda i,j:(d[0][i][j]+d[1][i][j])*failure[i][j])))
    return result


def main():
    first,second = pair()
    print("first reviewer off-diagonal sensitivity",first[2][0][0][1])
    for m in (first,second):
        p = total(m[0],*m[1])
        lam = p[0][0]-p[1][0]
        obs = observations(m)
        assert fit(obs) in (m,reverse(m))
        print("lambda",lam,"switch probability",p[0][1],"full fit passed")
        assert p[0][1] == p[1][0]
        assert lam == (F(1,50) if m==first else F(-35603,2680565))

    for left,right in zip(operators(first),operators(second),strict=True):
        assert multi(left,V)==multi(V,right)
    print("eight operator conjugacies exact")
    a,b = observations(first), observations(second)
    count = 0
    differences = 0
    for k,h in PAIRS:
        assert a[k,2,h] == b[k,2,h]
        assert total(a[k,0,h],a[k,1,h]) == total(b[k,0,h],b[k,1,h])
        count += 8
    for k,x in PAIRS:
        assert total(a[k,x,0],a[k,x,1]) == total(b[k,x,0],b[k,x,1])
        for i,j in PAIRS:
            differences += a[k,x,0][i][j] != b[k,x,0][i][j]
    print("ordinary and unlinked planted cells",count,"all equal")
    print("unrestricted primary triples all equal")
    print("planted quiet cells differing when linked",differences,"of 16")
    assert differences


if __name__=="__main__":
    main()
