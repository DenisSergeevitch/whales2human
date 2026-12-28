"""Exact primal and dual for the post hoc common waiting-time question."""
from fractions import Fraction as F

a = F(2, 11)
c = 1-2*a
price = F(122, 29)
optimum = F(251891, 77198)


def certificate():
    # For S surviving mass, L eligible mass before tick j, use V=A*S+B*L.
    # A lower certificate relaxes some constraints, never strengthens them.
    # coeff on x in S + price*odd*x + Vnext - V determines which side to use.
    odd = (F(22,9),F(847,261))
    even = (F(1592,261),-F(1331,261))

    def step(j, after, active):
        A,B = after
        C = 1+A+(1-a)*B
        D = -c*B
        w = price*(j%2)-A-a*B
        print('slope',j,w,'binding',active)
        if active=='zero':
            assert w>0
        elif active=='free':
            assert w==0
        else:
            assert w<0
            if active=='half':
                C+=w/2
            else:
                assert active=='eligible'
                D+=w
        return C,D

    assert step(6,odd,'eligible')==even
    assert step(5,even,'half')==odd
    now=odd
    for j,choice in [(4,'half'),(3,'free'),(2,'half'),(1,'zero')]:
        now=step(j,now,choice)
    print('lower',now[0]+a*now[1]-price/4)
    assert now[0]+a*now[1]-price/4==optimum


def construct():
    # Absolute masses before each step. For the sticky world accept a
    # fraction x/L of eligible candidates. For iid use 2x/S, for strict x/S.
    S,L=F(1),a
    switch=mean=F(0)
    for j in range(1,9):
        if j==7:
            scale=S
            z=L/S
            early=switch,mean
        if j==1:
            x=F(0)
        elif j==3:
            x=S*F(75203,308792)
        elif j%2==0 and j>=6:
            x=L
        else:
            x=S/2
        assert 0<=x<=min(S/2,L) and 0<L<=S
        print('tick',j,'hazard',x/S,'eligible',L/S,
              'accept eligible',x/L,2*x/S,x/S)
        switch+=x*(j%2)
        mean+=S
        S,L=S-x,(1-a)*S-c*L-a*x
    assert L/S==z
    ratio=S/scale
    assert ratio==F(71,242)
    switch,mean=[b+(t-b)/(1-ratio) for t,b in zip((switch,mean),early)]
    assert switch==F(1,4) and mean==optimum
    print('joint switch',switch,'mean',mean,'rate',1/mean,'tail ratio',ratio)


if __name__=='__main__':
    certificate()
    construct()
