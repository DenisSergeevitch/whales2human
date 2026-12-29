"""Smaller thresholds and a reflection pair for the central thresholds. Exact verification."""
from fractions import Fraction as F

N = 3109
CASES = (
    (7,52,(114,-270,413,-674,980,-564,13,-19,13,-6),
     ('0','.017543683848074','.065529494515611','.127104709577478','.1791',
      '.199903805618388','.800071009181406','.859189978126583','.961009268697707','1'),
     (0,4,9),False),
    (8,80,(447,-935,1057,-1273,1525,-822,36,-56,34,-23,10),
     ('0','.017153651163731','.063503495167544','.124995297139757','.178065595608274',
      '.199610584881309','.800405067264459','.83517','.910490115289183','.975538094201266','1'),
     (0,7,10),False),
    (10,1555,(308,-549,427,-332,281,-134),
     ('.600024162652516','.644794584169770','.754465930827546',
      '.875867431466160','.967316083258477','1'),(5,),True),
)


def inverse(nodes,weights):
    rows = []
    for i,xi in enumerate(nodes):
        poly = [F(1,weights[i])]
        for j,y in enumerate(nodes):
            if i==j:
                continue
            poly = [(r-y*l)/(xi-y) for r,l in zip([0]+poly,poly+[0])]
        assert all(w*sum(c*x**n for n,c in enumerate(poly))==int(i==j)
                   for j,(x,w) in enumerate(zip(nodes,weights)))
        rows.append(poly)
    return rows


def verify(k,T,w,proposal,locked,mirror):
    x = list(map(F,proposal))
    free = [i for i in range(len(x)) if i not in locked]
    degrees = list(range(1,k+1,2 if mirror else 1))
    assert len(free)==len(degrees)
    assert sum(w)==int(mirror)
    for step in range(3):
        J = inverse([x[i]**(2 if mirror else 1) for i in free],[w[i] for i in free])
        value = [sum(a*b**d for a,b in zip(w,x))/d for d in degrees]
        correction = [sum(a*b for a,b in zip(row,value)) for row in J]
        if step!=2:
            for i,c in zip(free,correction):
                x[i] = F(round((x[i]-c)*10**40),10**40)
    r = F(1,10**18)
    bound = max(sum(map(abs,row)) for row in J)
    assert max(map(abs,correction))<F(1,10**30)
    assert bound*(max(degrees)-1)*sum(abs(w[i]) for i in free)*r<F(1,10**6)
    assert min(y-a for a,y in zip(x,x[1:]))>2*r
    if mirror:
        assert x[0]-r>F(3,5) and x[-1]==1 and len(x)-1 in locked
        # The positive weight marks a positive x in B and its reflection in A.
        affected = sum(max(0,a) for a in w)
        size = sum(map(abs,w))
        assert affected-(size-affected)==1
    else:
        assert x[5]+r<F(1,5) and x[6]-r>F(4,5)
        assert x[0]==0 and x[-1]==1 and 0 in locked and len(x)-1 in locked
        affected = sum(max(0,a) for a in w[6:])
        size = sum(max(0,a) for a in w)
        assert sum(w[6:])==1
    add = T-affected
    rest = N-size-add
    assert min(add,rest)>=0
    assert not mirror or add==rest
    print('k',k,'T',T,'mirror',mirror,'orders',*degrees)
    print('signed counts',*w)
    print('fixed coordinate positions (zero-based)',*locked)
    print('center coordinates, denominator 10^40')
    print(*(int(y*10**40) for y in x),sep='\n')
    print('slots per side',size,'occupied',affected-1,affected)
    print('common added clean',rest,'occupied',add)
    print('possible transition thresholds',affected,affected+N-size)
    print('radius 1e-18, correction <1e-30, contraction <1e-6')


if __name__ == '__main__':
    for case in CASES:
        verify(*case)
