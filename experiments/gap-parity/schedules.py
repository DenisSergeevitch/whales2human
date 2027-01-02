"""An explicit implementation of the ten-mark score. No data or dependencies."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product

from free import short_plan


FULL = sorted((
    'RRCCRRCCC', 'CRCRCRRRC', 'CRRRRCCRC', 'RRRCCRRCC',
    'RCCRRRRCC', 'RCRRCCRRC', 'CCRCRRCRC',
))


def schedule(word):
    # C = parity, R = true adjacency. No question is asked before the first mark.
    assert len(word) == 10 and len(word[0]) == 1
    return ''.join(x[0] if len(x) == 2 else '.' for x in word[1:])


def covers(row, need):
    return all(y == '.' or x == y for x, y in zip(row, need))


def no_six(needs):
    """Enumerate all multisets of six rows by adding one column at a time."""
    options = {('',)*6}
    sizes = [1]
    for j in range(1, 7):
        required = {w[:j] for w in needs}
        choices = product('CR', repeat=j)
        seen = {''.join(s): {w for w in required if covers(s, w)} for s in choices}
        new = set()
        for partial in options:
            for end in product('CR', repeat=6):
                rows = tuple(sorted(x+y for x, y in zip(partial, end)))
                if set().union(*(seen[z] for z in rows)) == required:
                    new.add(rows)
        options = new
        sizes.append(len(options))
    assert not options
    print('Six rows | prefix counts', *sizes)


def menus(words):
    needs = {schedule(w) for w in words}
    main = sorted(w for w in needs if not any(w != v and covers(v, w) for v in needs))
    assert all((s.count('R') == 0 and s.count('C') <= 2)
               or (s.count('R') <= 2 and s.count('C') <= 1) for s in main)
    # Check that any two maximal needs cannot share a schedule under this menu.
    for i, x in enumerate(main):
        for y in main[:i]:
            if any(set(z) == {'C', 'R'} for z in zip(x, y)):
                continue
            merged = ''.join(a if a != '.' else b for a, b in zip(x, y))
            a, p = merged.count('R'), merged.count('C')
            assert (a > 0 or p > 2) and (a > 2 or p > 1)
    for menu in (main, FULL):
        assert all(any(covers(row, need) for row in menu) for need in needs)
    print('Distinct words', len(words), '| question patterns', len(needs),
          '| restricted schedules', len(main), '| full schedules', len(FULL))
    no_six(needs)
    return main, FULL


def proof_values(lam):
    # Symmetric chain with independent retention 3/4 and flip probability 1/10.
    q = 3*lam/(4-lam)
    h = F(16, 25)*q
    H = 4/((1+F(1, 4))*(1+lam/4))
    weight = (1-q)**3*h**2*H
    return [weight*lam**j for j in range(4)]


def masks(word):
    # Bits describe the marks, the parity checks and the adjacency checks.
    return tuple(sum(1 << i for i, z in enumerate(word) if a in z) for a in 'MCR')


def law(lam):
    # In the retained eigenbasis each signed mark swaps coordinates.
    q = 3*lam/(4-lam)
    parity = (F(3, 5), (4-lam)/(4+lam))
    adjacent = (F(3, 4), 1-lam/4)
    factors = {}
    for i, marked, odd, check in product(range(2), repeat=4):
        if odd and check:
            continue
        x = q if i else F(1)
        if marked:
            x *= F(4, 5)
        if odd:
            x *= parity[i]
        if check:
            x *= adjacent[i]
        factors[i, marked, odd, check] = x

    @cache
    def expectation(m, c, r):
        assert not c & r
        x, i = F(1), 0
        for _ in range(10):
            x *= factors[i, m & 1, c & 1, r & 1]
            i ^= m & 1
            m, c, r = m >> 1, c >> 1, r >> 1
        return x if not i else F()

    return expectation


def evaluate(terms, mean):
    return sum(k*mean(*w) for w, k in terms)


def square(terms, mean):
    # A signed mark or parity squares to one. An adjacency bit squares to itself.
    pairs = Counter()
    for i, ((m, c, a), x) in enumerate(terms):
        for (u, v, b), y in terms[:i]:
            pairs[m ^ u, c ^ v, a | b] += 2*x*y
        pairs[0, 0, a] += x*x
    return evaluate(pairs.items(), mean)


def contrast(menu, moments, mean, truth, direction):
    polys = {row: Counter() for row in menu}
    for terms, scale in zip(moments, (0, 1, 4*direction, 4)):
        for w, k in terms:
            row = next(s for s in menu if covers(s, schedule(w)))
            polys[row][masks(w)] += k*scale
    margin = variance = budget = 0
    for series in polys.values():
        terms = [(w, k) for w, k in series.items() if k]
        value = evaluate(terms, mean)
        var = square(terms, mean)-value**2
        bound = sum(abs(k) for _, k in terms)
        assert 0 <= var <= bound**2
        margin += value
        variance += var
        budget += bound**2
    assert margin == truth[1]+4*direction*truth[2]+4*truth[3]
    assert direction*margin > 0
    # log 80 < 22/5. Strictly more windows per row than the bound.
    target = int(8*F(22, 5)*budget/margin**2)+1
    print('  Direction', direction, '| margin', margin, '| sum L^2', budget,
          '| variance per batch', f'{float(variance):.6f}', '| per-row target', target)
    return target


def run():
    plans = [short_plan(j) for j in range(4)]
    words = {w for plan in plans for w, _ in plan}
    offers = menus(words)
    laws = []
    actual = []
    for lam in (F(-1, 2), F(1, 2)):
        expected = proof_values(lam)
        operator = law(lam)
        values = [evaluate([(masks(w), k) for w, k in plan], operator) for plan in plans]
        assert values == expected
        print('Level', lam, '| moment weight', values[0])
        laws.append(operator)
        actual.append(values)
    truth = [(x+y)/2 for x, y in zip(*actual)]
    print('Mixed moments', *truth)

    @cache
    def mean(m, c, a):
        return sum(f(m, c, a) for f in laws)/2

    for menu in offers:
        number = sum(9-row.count('.') for row in menu)
        print('Schedules', len(menu), '| checks per batch', number)
        target = max(contrast(menu, plans, mean, truth, sign) for sign in (-1, 1))
        print('  Sufficient total windows', target*len(menu), '| checks', target*number)
        print('  Schedules', *menu)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run()
