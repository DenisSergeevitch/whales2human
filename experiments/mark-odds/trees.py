"""Rational checks of the one-step test and a previsible time selection."""
from fractions import Fraction as F

def factor(y,p):
    return F(2-y)/(2-p)

grid=0
for i in range(51):
    p=F(i,50)
    for j in range(51):
        q=F(j,50)
        one=(1-q)*factor(0,p)+q*factor(1,p)
        assert (one<=1)==(q>=p)
        assert (one==1)==(q==p)
        grid+=1

# At each opportunity, the next arrival branch is selected before
# the role branch. Labels determine later opportunities, not this one.
def tree(seed,strict):
    checked=[0]
    def visit(state,left,capital,hit):
        checked[0]+=1
        hit=hit or capital>=2
        if hit or not left or (left<4 and state%9==0):
            return capital,F(hit)
        expected=threshold=F(0)
        chance=F(1+state%5,6)
        for t,r in enumerate((chance,1-chance)):
            code=state*37+11*t+left
            p=F(1+code%7,8)
            q=p+(1-p)*F((code//3)%5,4) if strict else p
            bet=(code//5)%4!=0
            for y,w in enumerate((1-q,q)):
                c=capital*(factor(y,p) if bet else 1)
                v,h=visit(code+13*y,left-1,c,hit)
                expected+=r*w*v
                threshold+=r*w*h
        return expected,threshold
    terminal,peak=visit(seed,4,F(1),False)
    assert terminal<=1 and peak<=F(1,2)
    assert strict or terminal==1
    return checked[0]
count=sum(tree(i,i%2) for i in range(200))
print('one step',grid,'trees',200,'nodes',count)
p=F(1,2)
print('same event twice',sum(factor(y,p)**2/2 for y in range(2)))
print('selection after role',F(1,2)*(factor(0,p)+1))
