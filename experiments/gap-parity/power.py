"""T-4317. A first difference in population and limits for testing it.

Run with assertions enabled. All arithmetic is rational. The tester sees
every retained state and is allowed to pick the next transition category.
The four categories are stay/change times previous state sign.
"""
from fractions import Fraction as F
from math import comb, factorial


A = F(3, 7)
U = 1+A
FLOOR = F(6, 25)


def family(n):
    eta = F(1, 20*n)
    d = F(1, 2)+eta**2/(2*U)
    for i in range(-n, n+1):
        z = i*eta
        s = d-z**2/U
        lam = (1-2*s)/(1+s)
        weight = (-1)**abs(i)*F(comb(2*n, n+i), 2**(2*n-1))
        assert (lam < 0) == (i == 0) and lam != 0
        yield z, weight, lam, d


def check(n, atoms):
    m = 2*n
    assert sum(w for _, w, _, _ in atoms if w > 0) == 1
    assert sum(w for _, w, _, _ in atoms if w < 0) == -1
    for positive in (True, False):
        ls = {x for _, w, x, _ in atoms if (w > 0) == positive}
        assert len(ls) == (n+1)//2 and (min(ls) < 0) == positive and max(ls) > 0
    for k in range(m):
        assert sum(w*z**k for z, w, _, _ in atoms) == 0
    delta = sum(w*z**m for z, w, _, _ in atoms)
    assert delta == -F(factorial(m), 2**(m-1)*(20*n)**m)
    # Check F, RQ, and the alternative using adjacency in physical coordinates.
    for z, w, lam, d in atoms:
        s = d-z*z/U
        a = F(3, 5)-2*z*z/(U*U*(1+s))
        b = 2*z/(U*(1+s))
        c = 2*s/(1+s)
        assert 1-F(3, 2)*c == lam
        for x, y, t in ((a, b, c), (U/2, z/2, (1+d)/2)):
            assert t > x and 2 > x+t+2*abs(y)
            assert x-t/2 > abs(y)/2 and x+t/2 > 3*abs(y)/2
        assert 1-F(3, 4)*(1+d) < 0
    return delta


def even(z, d, category):
    sign = -1 if category % 2 else 1
    c = 2*A-d if category < 2 else (2*A+d)/3
    prob = (1+c+sign*z)/2
    assert FLOOR <= prob <= 1-FLOOR
    return prob


def test_tree(atoms, budget, policy, target):
    # Evaluate both probabilities separately, with the same policy.
    # History includes a leading sentinel one to encode its length.
    table = [[even(z, d, cat) for z, _, _, d in atoms] for cat in range(4)]
    stack = [(1, 0, tuple(w for _, w, _, _ in atoms))]
    total_left = total_right = tv = count = 0
    while stack:
        history, depth, masses = stack.pop()
        if depth == budget:
            p = sum(v for v in masses if v > 0)
            q = -sum(v for v in masses if v < 0)
            assert p >= FLOOR**budget and q >= FLOOR**budget
            assert abs(p-q)*2**budget == target
            total_left += p
            total_right += q
            tv += abs(p-q)
            count += 1
            continue
        category = policy(history, depth)
        new = tuple(p*w for p, w in zip(table[category], masses))
        old = tuple(w-v for w, v in zip(masses, new))
        stack.extend(((2*history, depth+1, old), (2*history+1, depth+1, new)))
    assert total_left == total_right == 1 and count == 2**budget and tv == target


def main():
    for r in (2, 3):
        n = 2*r-1
        m = 2*n
        atoms = list(family(n))
        diff = check(n, atoms)
        policies = [lambda h, j: 0, lambda h, j: j % 4,
                    lambda h, j: (h.bit_count()+h+3*j) % 4]
        for rule in policies:
            test_tree(atoms, m-1, rule, F(0))
            test_tree(atoms, m, rule, abs(diff))
        one_word = sum(w*F(1, 2)*(even(z, d, 0)/4)**m for z, w, _, d in atoms)
        assert one_word == diff/(2*8**m)
        eps = diff**2/(8*(2*FLOOR)**m)
        necessary = -(-F(81, 100)//(2*eps))
        assert necessary > 10**15
        print('r', r, 'budgets', m-1, m, 'policies', len(policies))
        print('one word difference', one_word)
        print('full budget total variation', abs(diff)/2)
        print('windows necessary for both errors <= 5%', necessary)
        print('if even is misread as adjacent, single level', 1-F(3, 4)*(1+atoms[0][3]))


if __name__ == '__main__':
    main()
