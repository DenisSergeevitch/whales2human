"""Sharp hidden-truth completion on a finite tree with arbitrary stopping."""
from dataclasses import dataclass
from fractions import Fraction as Q


@dataclass(frozen=True)
class Leaf:
    zero: Q
    one: Q
    hidden: Q


@dataclass(frozen=True)
class Node:
    left: object
    right: object
    review: bool = True   # False indicates an unconstrained administrative split.


class Tape:
    """Linear forms in the observed cells. Choose an active branch, then backpropagate."""
    def __init__(self):
        self.items = []
        self.labels = {}

    def add(self, value, terms=()):
        z = len(self.items)
        self.items.append((value, terms))
        return z

    def cell(self, name, value):
        if value < 0:
            raise ValueError('Negative mass')
        k = self.add(Q(value))
        self.labels[k] = name
        return k

    def val(self, k):
        return self.items[k][0]

    def linear(self, *terms):
        return self.add(sum(factor*self.val(i) for factor, i in terms), terms)

    def witness(self, z):
        weights = [Q(0)]*len(self.items)
        weights[z] = Q(1)
        for k in reversed(range(len(self.items))):
            for factor, j in self.items[k][1]:
                weights[j] += weights[k]*factor
        return {name: weights[k] for k, name in self.labels.items() if weights[k]}


@dataclass
class Fit:
    total: Q
    low: Q
    high: Q
    error: Q
    children: tuple = ()
    review: bool = False

    def allocate(self, mass, prefix=''):
        """One completion at any feasible root mass. Return class-one mass at leaves."""
        assert self.low <= mass <= self.high
        if not self.children:
            return {prefix: mass}
        left, right = self.children
        z = max(right.low, mass-left.high)
        if self.review:
            e = self.error
            z = max(z, (1-e)*mass, right.total-e*(self.total-mass))
            assert mass-z <= e*mass
            assert right.total-z <= e*(self.total-mass)
        return left.allocate(mass-z, prefix+'0') | right.allocate(z, prefix+'1')


class Incompatible(Exception):
    """The returned linear functional has expectation <= 0 under every completion."""
    def __init__(self, value, certificate):
        super().__init__('Incompatible with the conditional error bound')
        self.value = value
        self.certificate = certificate


def solve(root, error=Q(1, 5)):
    """Use exact arithmetic. An absent branch is a zero-mass leaf."""
    e = Q(error)
    assert 0 < e < Q(1, 2)
    tape = Tape()
    add, value = tape.linear, tape.val

    def walk(v, name):
        if isinstance(v, Leaf):
            a = tape.cell(name+'0', v.zero)
            low = tape.cell(name+'1', v.one)
            u = tape.cell(name+'?', v.hidden)
            high = add((1, low), (1, u))
            total = add((1, a), (1, high))
            fit = Fit(value(total), value(low), value(high), e)
        else:
            p, l, u, left = walk(v.left, name+'0')
            q, r, w, right = walk(v.right, name+'1')
            total = add((1, p), (1, q))
            low = add((1, l), (1, r))
            high = add((1, u), (1, w))
            if v.review:
                low = max(low, add((1/e, l)),
                          add((1/(1-e), q), (-e/(1-e), total), (1/(1-e), l)),
                          key=value)
                high = min(high, add((1/(1-e), w)),
                           add((1/e, w), (-1/e, q), (1, total)), key=value)
            fit = Fit(value(total), value(low), value(high), e,
                      (left, right), v.review)
            if value(low) > value(high):
                diff = add((1, low), (-1, high))
                raise Incompatible(value(diff), tape.witness(diff))
        return total, low, high, fit

    return walk(root, '')[-1]
