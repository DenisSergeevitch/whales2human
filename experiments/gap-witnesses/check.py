"""Independent exact check using the written T-4094 plans."""
from fractions import Fraction as R
from itertools import product

I = tuple(map(R, (1, 0, 0, 1)))
O = tuple(map(R, (0, 0, 0, 0)))
m = lambda s: tuple(map(R, s.split()))
sym = lambda x, y: (R(x), R(y), R(y), R(x))
const = lambda x: sym(x, x)
op = lambda A, B, fn: tuple(fn(x, y) for x, y in zip(A, B))
add = lambda A, B: op(A, B, R.__add__)
sub = lambda A, B: op(A, B, R.__sub__)
mul = lambda A, B: op(A, B, R.__mul__)
scale = lambda s, A: mul(const(s), A)
det = lambda A: A[0]*A[3]-A[1]*A[2]
inv = lambda A: scale(1/det(A), (A[3], -A[1], -A[2], A[0]))
mm = lambda A,B: tuple(A[2*i]*B[j]+A[2*i+1]*B[2+j] for i,j in product(range(2),repeat=2))
trace = lambda A: A[0]+A[3]
show = lambda A: ','.join(map(str,A))


def operators(F,D,A,B,C,false=R(0)):
    # A,B,C include the true missed transition. Bits A=1 and B=2.
    H = [sub(F,sub(add(A,B),C)), sub(A,C), sub(B,C), C]
    assert all(min(T)>=0 for T in H+D)
    P = add(F,add(*D))
    assert sum(P[:2]) == sum(P[2:]) == 1
    bound = max(sum(F[:2]),sum(F[2:]))
    assert bound < 1

    # Route 1. Sum every sequence of exactly 0,...,20 misses by running OR.
    T = [I,O,O,O]
    partial = [O]*4
    for _ in range(21):
        U = [O]*4
        for k in range(4):
            partial[k] = add(partial[k],T[k])
            for z in range(4):
                U[k|z] = add(U[k|z],mm(T[k],H[z]))
        T = U

    # Route 2. First-step solution with neither, only A allowed, only B, any.
    neither, a, b, all_ = (inv(sub(I,X)) for X in (H[0],sub(F,B),sub(F,A),F))
    exact = [neither,sub(a,neither),sub(b,neither),add(sub(all_,add(a,b)),neither)]
    def report(T):
        out = list(T)
        for k in (0,2):
            out[k] = scale(1-false,T[k])
            out[k+1] = add(T[k+1],scale(false,T[k]))
        return [[mm(L,M) for L in out] for M in D]
    full, cut = report(exact), report(partial)
    for x,k in product(range(2),range(4)):
        E = sub(full[x][k],cut[x][k])
        assert min(E)>=0 and max(E)<=bound**21
    return full


def tables(ops,reverse=False):
    if reverse:
        ops = ops[::-1]
    M = [add(add(a,b),add(c,d)) for a,b,c,d in ops]
    Q = add(*M)
    s = Q[1]+Q[2]
    w = (Q[2]/s,Q[1]/s)
    X = tuple(w[0]*T[j]+w[1]*T[j+2] for T in M for j in (0,1))
    Y = tuple(T[2*i]+T[2*i+1] for i in (0,1) for T in M)
    G = mm(X,Y)
    H = mm(mm(X,Q),Y)
    assert det(G)
    def no(mask):
        cols = tuple(sum(T[2*i]+T[2*i+1] for k,T in enumerate(mark) if not k&mask)
                     for i in (0,1) for mark in ops)
        return mm(X,cols)
    return G,H,[no(mask) for mask in (1,2,3)],X,Y


def recover(ops,F,reverse=False,cal=R(1),truth=True):
    G,H,N,X,Y = tables(ops,reverse)
    N = [scale(cal,N[0]),N[1],scale(cal,N[2])]
    A,B,U = [sub(mm(inv(T),G),I) for T in N]
    overlap = sub(add(A,B),U)
    a = next(x/y for x,y in zip(overlap,B) if y)
    if overlap != scale(a,B):
        return None
    W = scale(1/a,A)
    direct = mm(mm(X,sub(I,F)),Y)
    perfect = mm(G,inv(add(I,W)))
    if truth:
        assert direct == perfect
    def inference(E):
        p = G[0]+G[1]
        z = (1-p,-p)
        c = lambda T: sum(z[i]*T[2*i+j]*z[j] for i,j in product((0,1),repeat=2))
        lam1 = 1+(c(H)-c(G))*c(E)/c(G)**2
        lam2 = 1+trace(mm(mm(inv(G),E),sub(mm(inv(G),H),I)))
        assert lam1 == lam2
        return lam1
    return a,det(B),inference(perfect),inference(N[2]),show(perfect)


def asymmetric():
    P,F = m("2/5 3/5 1/2 1/2"),m("1/10 1/5 1/8 1/10")
    plus = mul(sub(P,F),m("1/5 4/5 1/4 2/3"))
    D = [plus,sub(sub(P,F),plus)]
    for B in (m("1/5 3/4 0 1/2"),m("1/2 0 0 0")):
        A = scale(R(2,5),F)
        out = operators(F,D,A,mul(B,F),mul(A,B))
        for rev in (False,True):
            ans = recover(out,F,rev)
            assert ans[0]==R(2,5) and ans[2]==det(P)
            print("asymmetric a, det LB, calibrated, naive, perfect",*ans)


def currents(D,error):
    plus = mul(D,(error,1-error,error,1-error))
    return [plus,sub(D,plus)]


def heterogeneity():
    Q,F = sym("1/4","3/4"),sym("2/5","1/10")
    a,b = sym("4/5","1/10"),sym("3/4","1/8")
    A,B,C = mul(F,a),mul(F,b),mul(mul(F,a),b)
    D = mm(sub(I,F),Q)
    # Ratio z = T_01 / T_00 comes from the off-diagonal independence equation.
    z = (C[0]*F[1]+C[1]*(F[0]-1)-A[0]*B[1]-A[1]*B[0])/(A[0]*B[0]+C[0]*(1-F[0]))
    d = 1/(1-F[0]-z*F[1]+(A[0]+z*A[1])*(B[0]+z*B[1])/(C[0]+z*C[1]))
    T = sym(d,d*z)
    print("T",show(T))
    results = []
    for S in (I,T):
        J = sub(I,mm(S,sub(I,F)))
        E,H,K,L = (mm(S,V) for V in (D,A,B,C))
        assert mul(K,H)==mul(L,J)
        assert all(min(V)>0 for V in [J,E,L,sub(H,L),sub(K,L),add(sub(J,add(H,K)),L)])
        P = add(J,E)
        assert P[1] == P[2] and min(P)>0
        out = operators(J,currents(E,R(1,10)),H,K,L)
        assert recover(out,J) is None
        print("heterogeneous lambda, F, a, b",det(P),show(J),show(op(H,J,R.__truediv__)),show(op(K,J,R.__truediv__)))
        results.append(out)
    assert results[0] == results[1]


def balanced(k,t,a,b,c,false=R(0),smooth=R(0)):
    W = scale(t,sym(1-smooth,smooth))
    F = sub(I,inv(add(I,W)))
    D = mm(sub(I,F),sym((1+k)/2,(1-k)/2))
    E = operators(F,currents(D,2*smooth),scale(a,F),scale(b,F),scale(c,F),false)
    return E,F,det(add(F,D))


def other():
    k = R(-1,2)
    for eps in (R(0),R(1,20)):
        answers = []
        for t in (R(1,3),R(2,3)):
            a = 1/(6*t)
            E,F,lam = balanced(k,t,a,a,1/(18*t),smooth=eps)
            answers.append(E)
            print("shared misses perturbation, lambda, fitted",eps,lam,recover(E,F,truth=False)[2])
        assert answers[0]==answers[1]
    clean,_,fitted = balanced(k,R(1),R(1,2),R(1,6),R(1,12))
    for t in (R(1,3),R(2,3)):
        q = R(1,2)+1/(1+t)
        a,b = 1-1/(2*q),1/(6*t)
        E,F,lam = balanced(k,t,a,b,a*b,1-1/q)
        assert E==clean and recover(E,F,cal=q)[2] == lam
        print("false probability, lambda, fitted",1-1/q,lam,fitted)
    for lam in (R(1,10),R(-1,10)):
        k = (4*lam-1)/3
        E,F,truth = balanced(k,R(1,3),R(1,5),R(1,5),R(1,25))
        ans = recover(E,F)
        assert truth == lam == ans[2]
        print("balanced lambda, naive",lam,ans[3])
        for r in (R(1,2),R(2)):
            out,_,l = balanced(k,r/3,1/(5*r),1/(5*r),1/(25*r))
            assert E == out
            print("ratio, lambda",r,l)
    for t in (R(5,18),R(1)):
        E,F,l = balanced(R(-1,2),t,1/(6*t),1/(6*t),1/(18*t))
        print("Frechet adjusted t and lambda",t,l)


def blind():
    F = scale(R(1,104),sym(25,1))
    D = mm(sub(I,F),sym('1/4','3/4'))
    A = scale(R(1,2),F)
    B = A[:3]+(R(0),)
    C = scale(R(1,2),B)
    results = []
    for S in (I,m('1 0 0 2/3')):
        J = sub(I,mm(S,sub(I,F)))
        E,H,K,L = (mm(S,V) for V in (D,A,B,C))
        assert mul(K,H)==mul(L,J)
        assert all(min(V)>0 for V in [J,E,H,sub(J,H),sub(J,K)])
        labels = currents(E,R(1,10))
        assert all(min(V)>0 for V in labels)
        out = operators(J,labels,H,K,L)
        ans = recover(out,J,truth=S==I)
        assert ans[0]==R(1,2) and ans[1] and ans[2]==R(-2,13)
        print("blind true, sensitivities A, det LB, fitted",det(add(J,E)),show(op(H,J,R.__truediv__)),ans[1],ans[2])
        results.append(out)
    assert results[0]==results[1]


if __name__ == "__main__":
    asymmetric()
    heterogeneity()
    other()
    blind()
