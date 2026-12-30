"""Finite testing difficulty in the total-budget example. Python 3.11+."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, factorial, prod


def contrast(xs, n, delta):
    """Two word laws. Coordinates count ordered yes and no answers on each gap."""
    k = len(xs)
    assert n >= 3 and n % 2 == 1 and len(set(xs)) == k
    b = tuple(1 / prod(x-y for y in xs if x != y) for x in xs)
    for j in range(k):
        assert sum(u*x**j for u, x in zip(b, xs)) == int(j == k-1)
    w0 = (F(1, 3*(k-1)),)*(k-1) + (F(2, 3),)
    levels = tuple((2*i-1)*delta for i in range(n+1))
    w = []
    for lam in levels:
        t = F(2, 3)*(1-lam)
        v = tuple(y+(t-w0[-1])*z/b[-1] for y, z in zip(w0, b))
        assert min(v) > 0 and sum(v) == 1 and v[-1] == t
        w.append(v)

    @cache
    def answer(i, a, c):
        return sum(m*x**a*(1-x)**c for m, x in zip(w[i], xs))

    @cache
    def laws(state):
        s = [F(), F()]
        for i in range(n+1):
            s[i % 2] += F(comb(n, i), 2**(n-1))*prod(
                answer(i, a, c) for a, c in state)
        return tuple(s)

    gap = abs(factorial(n)*(2*delta)**n*(-F(2, 3)/b[-1])**n / 2**(n-1))
    return laws, gap


def extend(state, at, yes):
    changed = list(state)
    a, b = changed[at]
    changed[at] = (a+yes, b+1-yes)
    return tuple(sorted(changed))


def optimize(law, budget, cap):
    """Optimize TV and the two chi-squared divergences separately."""
    @cache
    def visit(state):
        p, q = law(state)
        d = p-q
        best = (abs(d)/2, d*d/q, d*d/p)
        if sum(a+b for a, b in state) == budget:
            return best
        # Try one representative of each gap type plus one new gap.
        for pair in sorted(set(state) | {(0, 0)}):
            if sum(pair) >= cap:
                continue
            older = state if pair in state else state+(pair,)
            at = older.index(pair)
            children = [extend(older, at, bit) for bit in (0, 1)]
            for j in (0, 1):
                assert sum(law(child)[j] for child in children) == law(state)[j]
            left, right = map(visit, children)
            best = tuple(max(x, y+z) for x, y, z in zip(best, left, right))
        return best
    return visit(()), visit.cache_info().currsize


def fixed(law, lengths, predicted):
    # Literal binary words, with no compression by counts across leaves.
    tv = c1 = c2 = ptotal = qtotal = F()
    for word in product((0, 1), repeat=sum(lengths)):
        state = []
        start = 0
        for l in lengths:
            a = sum(word[start:start+l])
            state.append((a, l-a))
            start += l
        p, q = law(tuple(state))
        ptotal += p
        qtotal += q
        assert abs(p-q) == predicted
        tv += abs(p-q)/2
        c1 += (p-q)**2/q
        c2 += (p-q)**2/p
    assert ptotal == qtotal == 1
    return tv, c1, c2


def raw_histories(law, upto):
    # Order matters. Gaps are named by order of first use. Check every
    # interleaving, including revisits separated by other questions.
    counts = [0]*(upto+1)

    def visit(state, length):
        p, q = law(state)
        assert p == q
        counts[length] += 1
        if length == upto:
            return
        for i in range(len(state)+1):
            old = state if i < len(state) else state+((0, 0),)
            a, b = old[i]
            for bit in (0, 1):
                visit(old[:i]+((a+bit, b+1-bit),)+old[i+1:], length+1)
    visit((), 0)
    return counts


def main():
    for k, n, spacing in [(2, 3, 200), (3, 3, 200), (3, 3, 400), (3, 5, 400),
                          (4, 3, 100000)]:
        xs = tuple(F(i, 5*(k-1)) for i in range(1, k))+(F(19, 20),)
        B = n*(k-1)
        print('K r delta', k, (n+1)//2, F(1, spacing), 'B', B)
        if k == 3 and n == 3:
            xs = (F(1, 20), F(1, 5), F(19, 20))
        law, gap = contrast(xs, n, F(1, spacing))
        if k == 3 and n == 3:
            print('matched histories by length', *raw_histories(law, B-1))
        assert optimize(law, B-1, B-1)[0] == (0, 0, 0)
        fixed_scores = fixed(law, (k-1,)*n, gap)
        assert fixed_scores[0] == 2**(B-1)*gap
        print('all yes difference', gap, 'max TV', fixed_scores[0])
        if n == 3 and k == 3:
            best, states = optimize(law, B, 2*k-1)
            assert best == optimize(law, B, B)[0]
            print('states', states, 'fixed optimal?', *(x == y for x, y in zip(fixed_scores, best)))
            assert best[0] == fixed_scores[0]
            print('max chi squared', *(format(float(z), '.10g') for z in best[1:]))
            # TV >= 9/10 required for both errors <= 5%. Coupling and
            # chi-squared composition give independent necessary conditions.
            chi = min(best[1:])
            print('windows TV lower bound', -(-F(9, 10)//best[0]))
            print('windows chi squared lower bound', 1//chi+1)


if __name__ == '__main__':
    main()
