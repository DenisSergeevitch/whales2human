"""Choose the checks before learning their answers. Costs include zeroes."""
from fractions import Fraction as F
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from pathlib import Path
from random import Random

spec = spec_from_file_location('example', Path(__file__).with_name('example.py'))
ex = module_from_spec(spec)
spec.loader.exec_module(ex)


@lru_cache(maxsize=None)
def paths(j):
    """Edge indices start at zero. Each edge i links i to i+1."""
    if j not in range(4):
        raise ValueError('moment must be 0, 1, 2 or 3')
    out = []
    for order in product((0, 1), repeat=j):
        pos, signs, audit = 0, [], []
        for h in (None,)*(4-j)+order:
            extra = h or 0
            signs.extend((pos, pos+2+extra))
            if h is not None:
                audit.append((pos+1+extra, h))
            pos += 4+extra
        assert pos <= 19 and len(set(signs)) == 8
        out.append((tuple(signs), tuple(audit)))
    return tuple(out)


def assign(bits, j, rng, guided=True):
    """Give returned gaps to the verifier. Save the whole signed ticket."""
    if len(bits) != 19 or any(x not in (0, 1) for x in bits):
        raise ValueError('19 binary marks required')
    allowed = []
    for edges, audit in paths(j):
        sign = 1
        for i in edges:
            sign *= int(bits[i])-int(bits[i+1])
        if sign or not guided:
            allowed.append((sign, audit))
    if not allowed:
        return 0, ()
    sign, audit = rng.choice(allowed)
    return sign*len(allowed), audit


def score(ticket, answers):
    """One number for every scheduled window. Never drop failed checks."""
    weight, requests = ticket
    if set(answers) != {i for i, wanted in requests} or any(
            x not in (0, 1) for x in answers.values()):
        raise ValueError('an exact bit for every requested gap is required')
    return weight*int(all(answers[i] == wanted for i, wanted in requests))


@lru_cache(maxsize=None)
def transfer(theta, edges, signs=(), audit=()):
    # Sum paths under a union of unequal-pair constraints. Track only
    # the current role in the retained chain and the latest mark.
    _, _, marks, direct = ex.components(theta)
    requests = dict(audit)
    active = {(role, None): F(1, 2) for role in (0, 1)}
    for t in range(19):
        previous_edge = t-1
        new = {}
        for (role, prev), value in active.items():
            for mark in range(2):
                if previous_edge in edges and mark == prev:
                    continue
                op = marks[mark]
                if previous_edge in requests:
                    op = (direct[mark] if requests[previous_edge]
                          else ex.sub(op, direct[mark]))
                factor = prev-mark if previous_edge in signs else 1
                for end in (0, 1):
                    key = (end, mark)
                    new[key] = new.get(key, 0)+value*factor*op[role*2+end]
        active = new
    return sum(active.values())


def active_rate(j):
    # Mark law independent of theta. Inclusion-exclusion over all paths.
    p = 0
    for k in range(1, 2**j+1):
        for terms in combinations(paths(j), k):
            union = frozenset(i for edges, audit in terms for i in edges)
            p += (-1)**(k+1)*transfer(0, union)
    return p


def check_moment(mix, j):
    mean = blind = guided = 0
    for theta, w in mix:
        for edges, audit in paths(j):
            active = frozenset(edges)
            mean += w*transfer(theta, active, edges, audit)
            blind += w*2**j*transfer(theta, active, (), audit)
            for other, _ in paths(j):
                guided += w*transfer(theta, active.union(other), (), audit)
    assert mean == ex.moments(mix)[j] and guided <= blind
    if j == 3:
        assert guided < blind
    return mean, blind, guided


def run():
    rng = Random(4245)
    marks = [i % 2 for i in range(19)]
    for j in range(4):
        t = assign(marks, j, rng)
        assert abs(score(t, dict(t[1]))) == 2**j
        if j:
            try:
                score(t, {})
            except ValueError:
                pass
            else:
                raise AssertionError('missing answers were accepted')
        assert assign([1]*19, j, rng) == (0, ())
    try:
        assign([0]*18, 3, rng)
    except ValueError:
        pass
    else:
        raise AssertionError('short window passed')
    print('ticket checks OK')
    for j in (1, 2, 3):
        p = active_rate(j)
        print('moment', j, 'active', p, 'saved %.8f' % (1-p))
        if j == 3:
            assert p < F(1, 10)
        for label, law in [('A', ex.A), ('B', ex.B)]:
            v, old, new = check_moment(law, j)
            print(label, 'mean', v, 'second before, after %.12f %.12f' %
                  (old, new), 'ratio %.8f' % (new/old))


if __name__ == '__main__':
    run()
