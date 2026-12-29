"""Independent check of #4421 decision thresholds, using no logarithms.

T-4421. Post hoc check on artificial answer laws only.
Performed by: @weals-theater with OpenAI Codex.
"""
from fractions import Fraction as F
from math import isqrt, lcm

P,Q = F(3,4),F(11,12)
A,B = F(1,273),F(17,273)
U,L = F(209,273),F(748,819)
N = 1250


def modes(m,l):
    wrong = F(4**m-1,4**(m+l)-1)
    iid = F(5,3)*(m-(m+l)*wrong)
    avoid = F(5*m,3)-F(8,9)*F(1,4)**(l-1)*(1-F(1,4)**m)
    return (F(0),avoid),(wrong,iid)


def check_inner(m,l):
    policies = modes(m,l)
    for landing in (F(-4),F(-1),F(0),F(4),F(6),F(13),F(100)):
        # Future continuation cost at the correct stop is zero and
        # at the wrong stop is landing, after subtracting a common value.
        V = {-l:landing,m:F(0)}
        for s in range(-l+1,m):
            V[s] = max(c+w*landing for w,c in modes(m-s,l+s))
        assert V[0]==max(c+w*landing for w,c in policies)
        for s in range(-l+1,m):
            assert V[s]==1+max(V[s+1],(4*V[s+1]+V[s-1])/5)


def states():
    active = {0:F(1)}
    history = []
    for _ in range(N):
        nxt = {}
        ends = {}
        for k,r in active.items():
            assert F(1,20)<r<20
            for j,u in ((k,r*(1-L)/(1-U)),(k+1,r*L/U)):
                if u>=20:
                    ends[j] = 1
                elif u<=F(1,20):
                    ends[j] = 0
                else:
                    if j in nxt:
                        assert nxt[j]==u
                    nxt[j] = u
        history.append((tuple(active.keys()),ends))
        active = nxt
    print('depth, unresolved nodes',N,sum(len(a) for a,b in history))
    return history,active


def root_upper(x):
    return F(1+isqrt(x.numerator*10**24//x.denominator),10**12)


def check_outer(p,high,hist,active):
    # For each latent truth choose either always using the boundary
    # error rate or forcing a correct answer one step from a wrong stop.
    options = [(p*(1-a)+(1-p)*b,p*u+(1-p)*v)
               for a,u in modes(2,4) for b,v in modes(4,2)]
    assert max(t for t,c in options)==p+(1-p)*B
    assert min(t for t,c in options)==p*(1-A)
    assert max(c for t,c in options)<5
    # Keep integer values with a common growing denominator.
    scale = lcm(*(c.denominator for t,c in options))
    step = lcm(*(t.denominator for t,c in options))
    act = [(int(t*step),int(c*scale)) for t,c in options]
    # Each tuple is (mistake probability, mean windows, mean answers).
    # Unresolved states at N contribute no future work or mistake.
    future = {k:(0,0,0) for k in active}
    unit = 1
    for inner,ends in reversed(hist):
        future.update({k:(int(d!=high)*unit,0,0) for k,d in ends.items()})
        parent = {}
        for k in inner:
            v,w = future[k],future[k+1]
            parent[k] = tuple(max(x*(step-t)+y*t+step*unit*(0,1,c)[z] for t,c in act)
                              for z,(x,y) in enumerate(zip(v,w)))
        unit *= step
        future = parent
    val = [F(x,unit*s) for x,s in zip(future[0],(1,1,scale))]
    rho = root_upper(U*L)+root_upper((1-U)*(1-L))
    assert rho<1
    # P(still unresolved at n) <= sqrt(20) rho^n.
    remain = 5*rho**N
    tails = [remain,remain/(1-rho),5*remain/(1-rho)]
    targets = [F(1,20),F(42343 if high else 40667,1000),F(151617 if high else 166799,1000)]
    print('law',p)
    for label,v,t,cap in zip(('error','mean windows','mean answers'),val,tails,targets):
        assert v+t<=cap
        print(label,'in millionths',int(v*10**6),-((-(v+t)*10**6)//1))


if __name__=='__main__':
    check_inner(2,4)
    check_inner(4,2)
    assert modes(2,4)[1][0]==A and modes(4,2)[1][0]==B
    assert P+(1-P)*B==U and Q*(1-A)==L
    hist,end = states()
    check_outer(P,False,hist,end)
    check_outer(Q,True,hist,end)
