"""Select one informative off-diagonal cell from exact compatible inputs."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from construct import IX, PI, I, BASE, lin, mul, inv, pair
from recover import row, control_cases, check_case

CELLS = [(i,j) for i in IX for j in IX]


def reduce_system(system):
    """Return reduced augmented matrix and pivot columns."""
    a = [list(map(F,line)) for line in system]
    pivots = []
    for k in range(9):
        j = len(pivots)
        chosen = next((i for i in range(j,len(a)) if a[i][k]),None)
        if chosen is None:
            continue
        a[j],a[chosen] = a[chosen],a[j]
        a[j] = [v/a[j][k] for v in a[j]]
        for i in range(len(a)):
            if i != j:
                a[i] = [v-a[i][k]*u for v,u in zip(a[i],a[j])]
        pivots.append(k)
    assert all(not line[-1] for line in a[len(pivots):])
    return a,pivots


def choose(w,pi,alpha,k):
    """Inputs are exact W, all-true shares, reported shares and class accuracies."""
    assert sum(k) != 1
    rho = row(PI,inv(lin((1,I),(-1,w),(1,BASE))))
    assert row(rho,w) == rho
    system = []
    for t in IX:
        system.append([int(i==t) for i,j in CELLS]+[1])
        system.append([rho[i]*(j==t) for i,j in CELLS]+[pi[t]])
        system.append([alpha[i]*((i==t)-k[t])*(j==t) for i,j in CELLS]+[0])
    a,piv = reduce_system(system)
    assert len(piv) == 8
    free, = set(range(9))-set(piv)
    direction = [F(0)]*9
    direction[free] = F(1)
    for i,j in enumerate(piv):
        direction[j] = -a[i][free]
    pos = max((i for i,(a,b) in enumerate(CELLS) if a != b),
              key=lambda i:abs(direction[i]))
    scale = abs(direction[pos])
    assert 0 < scale and max(map(abs,direction)) <= 2*scale
    return CELLS[pos],system


def solve(selected,system,value):
    extra = [int(cell==selected) for cell in CELLS]+[value]
    reduced,piv = reduce_system(system+[extra])
    assert len(piv) == 9
    return tuple(tuple(reduced[3*i+j][-1] for j in IX) for i in IX)


def test(pi,p,gap,marks):
    # Construct the population inputs, then hide all but the accuracies.
    q,c,h,alpha,w = check_case(pi,p,gap,marks)
    joint = tuple(row(pi,m) for m in marks)
    k = tuple(joint[j][j]/sum(v[j] for v in joint) for j in IX)
    selected,system = choose(w,pi,alpha,k)
    i,j = selected
    measured = joint[i][j]/sum(joint[i])
    r = solve(selected,system,measured)
    assert all(r[u][v]*sum(joint[u]) == joint[u][v] for u,v in CELLS)
    assert mul(mul(inv(r),w),r) == p
    return selected,measured,r


def main():
    count = Counter()
    for family in ("A","B"):
        for denom in (10,100,1000,10000):
            modes = ("none","quarter","edge") if family=="A" else ("none","quarter")
            for mode in modes:
                *_,models = pair(F(1,denom),family,mode)
                (cell,x,r),(other,y,s) = [test(PI,p,gap,marks) for p,gap,marks,z in models]
                assert cell == other and x != y
                assert max(abs(r[i][j]-s[i][j]) for i,j in CELLS) <= 2*abs(x-y)
                count[cell] += 2
                if mode=="none" and denom==100:
                    print(family,"1% selected",cell,"probabilities",x,y,"distance",float(abs(x-y)))
    for args in control_cases():
        cell,x,r = test(*args)
        count[cell] += 1
    print("posterior and true chain recovered at rank 8 to 9",sum(count.values()))
    print("selected cell counts",sorted(count.items()))


if __name__ == "__main__":
    main()
