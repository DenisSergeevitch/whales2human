"""T-4549. One mixed favorable comparison on each fixed true word."""
from fractions import Fraction as F
from itertools import combinations, product


def check(word):
    n = len(word)
    near = list(zip(word,word[1:]))
    far = [(u,v) for (i,u),(j,v) in combinations(enumerate(word),2) if j>i+1]
    assert 2*len(far)==(n-1)*(n-2)
    rate = F(sum(x!=y for x,y in near),len(near))
    prob = (rate+F(sum(x==y for x,y in far),len(far)))/2
    before = sum(x!=y for x,y in near)
    permuted = n - F(sum(word.count(x)**2 for x in set(word)),n)
    scale = F((n-1)*(n-2),n)
    assert scale*(2*prob-1)==before-permuted
    return before-permuted


if __name__ == "__main__":
    for k in (3,4):
        counts = [0,0,0]
        for n in range(3,8):
            for word in product(range(k),repeat=n):
                value = check(word)
                counts[1+(value>0)-(value<0)] += 1
        print("roles",k,"negative, zero, positive",*counts,"total",sum(counts))
