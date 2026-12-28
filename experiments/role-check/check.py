"""Exact forward models and independent probability checks. No external files."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from algebra import add, column, diag, identity, inverse, mm, scale, stationary, sub, transpose
from recover import Tables, binary_range, current_only, flows, known, weights


class Law:
    def __init__(self, miss, marks):
        self.steps = [miss, *marks]
        self.p = add(*self.steps)
        n = len(self.p)
        self.one = column([1]*n)
        if any(min(row) < 0 for mat in self.steps for row in mat):
            raise ValueError("negative step probability")
        assert mm(self.p, self.one) == self.one
        self.pi = stationary(self.p)
        self.changes = 1-sum(self.pi[0][i]*self.p[i][i] for i in range(n))
        self.coverage = mm(self.pi, add(*marks), self.one)[0][0]
        self.joint = [scale(mm(self.pi, d), 1/self.coverage)[0] for d in marks]
        self.w = mm([[1]*len(marks)], self.joint)
        runs = inverse(sub(identity(n), miss))
        self.m = [mm(runs, d) for d in marks]
        self.q = add(*self.m)
        assert self.w == stationary(self.q)

        def pairs(events):
            return transpose([transpose(mm(self.joint, event, self.one))[0]
                              for event in events])

        self.middle = [pairs([mm(a, b) for b in self.m]) for a in self.m]
        first = mm(self.joint, self.one)
        self.tables = Tables(first, transpose(first), pairs(self.m), pairs(marks),
                             add(*self.middle))

    def anchored(self, c):
        """B = 1 and adjacent, retaining both marks. Direct hidden-state sum."""
        _, *marks = self.steps
        return [[sum(q*ci*sum(row) for q, ci, row in zip(left, c, event, strict=True))
                 for event in marks] for left in self.joint]

    def transform(self, s):
        assert mm(s, self.one) == self.one
        si = inverse(s)
        f, *d = [mm(si, mat, s) for mat in self.steps]
        other = Law(f, d)
        assert other.pi == mm(self.pi, s) and other.w == mm(self.w, s)
        assert other.joint == mm(self.joint, s)
        assert other.tables == self.tables and other.middle == self.middle
        # Compare words including all miss positions on the true step clock.
        for n in range(1, 5):
            for word in product(range(len(self.steps)), repeat=n):
                def probability(law):
                    return mm(law.pi, *(law.steps[j] for j in word), law.one)
                assert probability(self) == probability(other)
        return other


def current(p, r, accuracy):
    miss = mm(p, diag([1-x for x in r]))
    wrong = (1-accuracy)/(len(p)-1)
    marks = [mm(p, diag([x*(accuracy if i == j else wrong) for j, x in enumerate(r)]))
             for i in range(len(p))]
    return Law(miss, marks)


def check_full(law):
    pi, p = known(law.tables, law.joint)
    assert (pi, p) == (law.pi, law.p)


def check_current(law, retention):
    t = law.tables
    # Delete the second-mark identity from the adjacency audit.
    joint, q, r, p = current_only(t.first, t.pairs, t.lag_two, law.middle,
                                  mm(t.adjacent, column([1]*len(t.adjacent))))
    order = mm(inverse(law.joint), joint)
    assert all(x in (0, 1) for row in order for x in row)
    assert mm(order, law.one) == mm(transpose(order), law.one) == law.one
    assert mm(order, q) == mm(law.q, order)
    assert mm(order, p) == mm(law.p, order)
    assert mm(order, column(r)) == column(retention)


def witness(law, observed, joint, budget):
    # The first K rows form the nonsingular block throughout these examples.
    n = len(law.p)
    other = law.transform(mm(inverse(law.joint[:n]), joint[:n]))
    assert joint == other.joint
    errors = F(0)
    for (a, b), y in zip(other.joint, observed, strict=True):
        # Rows = true role. Columns = answer. Couple within a mark.
        match = min(b, y)
        cell = [[a-y+match, y-match], [b-match, match]]
        assert min(map(min, cell)) >= 0
        assert list(map(sum, cell)) == [a, b] and cell[0][1]+cell[1][1] == y
        errors += cell[0][1]+cell[1][0]
    assert errors <= budget
    return other.pi[0][1], other.changes


def binary():
    retention = (F(1, 3), F(2, 3))
    p = [[F(3, 4), F(1, 4)], [F(1, 2), F(1, 2)]]
    for accuracy in (F(5, 8), F(3, 4), F(9, 16), F(1, 2)):
        law = current(p, retention, accuracy)
        t = law.tables
        try:
            inverse(t.pairs)
        except ValueError:
            print("accuracy", accuracy, "rank failure, abstain")
            assert accuracy == F(1, 2)
            continue
        check_full(law)
        check_current(law, retention)
        f = weights(t)
        observed = [b for a, b in law.joint]
        assert mm(f, column(observed))[0][0] == law.pi[0][1]
        print("accuracy", accuracy, "weights", *f[0], "retained role 1", law.w[0][1],
              "true role 1", law.pi[0][1], "changes", law.changes)
        for eps in (F(1, 100), F(1, 200)):
            role, bounds, entries = binary_range(t, observed, eps)
            completed = []
            for joint in entries:
                try:
                    completed.append(witness(law, observed, joint, eps))
                except ValueError as exc:
                    print("failed witness", exc)
            if completed:
                for x, y in completed:
                    assert role[0] <= x <= role[1] and bounds[0] <= y <= bounds[1]
            sharp = all(y in {w[1] for w in completed} for y in bounds)
            print("error", eps, "role", *role, "changes", *bounds, "sharp extrema", sharp)
        if accuracy == F(5, 8):
            other = law.transform([[F(49, 50), F(1, 50)], [F(1, 50), F(49, 50)]])
            assert law.w == other.w
            assert all(min(row) > 0 for mat in other.steps for row in mat)
            print("same unlinked role", other.w[0][1], "true role", other.pi[0][1],
                  "changes", other.changes)
            check_full(other)


def check_bits(law, c):
    est = flows(law.tables, law.anchored(c))
    expected = {(a, b): sum(law.pi[0][i]*law.p[i][j]
                             for i, x in enumerate(c) for j, y in enumerate(c)
                             if x == a and y == b)
                for a in set(c) for b in set(c)}
    assert est == expected
    return sum(v for (i, j), v in est.items() if i != j)


def many():
    p = [[F(x, 10) for x in row] for row in ((6, 3, 1), (1, 6, 3), (2, 2, 6))]
    retention = (F(1, 2),)*3
    law = current(p, retention, F(1, 2))
    check_full(law)
    check_current(law, retention)
    c = [F(1, 4), F(1, 2), F(3, 4)]
    assert check_bits(law, c) == law.changes
    s = identity(3)
    s[1] = [F(1, 100), F(49, 50), F(1, 100)]
    other = law.transform(s)
    assert mm(law.joint, column(c)) == mm(other.joint, column(c))
    check_full(other)
    assert check_bits(other, c) == other.changes
    print("three, one-sided answer identical, changes", law.changes, other.changes,
          "paired table separates", law.anchored(c) != other.anchored(c))

    c = [F(1, 4), F(1, 4), F(3, 4)]
    a, b, _ = law.pi[0]
    s = [[1-b/20, b/20, 0], [a/20, 1-a/20, 0], [0, 0, 1]]
    other = law.transform(s)
    assert law.pi == other.pi and law.w == other.w and law.anchored(c) == other.anchored(c)
    assert mm(s, diag(c)) == mm(diag(c), s)
    grouped = check_bits(law, c)
    assert grouped == check_bits(other, c)
    check_full(other)
    print("three, tied responses, same proportions", *law.pi[0], "group changes", grouped,
          "all changes", law.changes, other.changes)


def without_adjacency():
    q = [[F(3, 4), F(1, 4)], [F(1, 4), F(3, 4)]]
    laws = []
    for r in (F(1, 2), F(3, 4)):
        p = mm(q, inverse(add(scale(identity(2), r), scale(q, 1-r))))
        law = current(p, (r, r), F(5, 8))
        assert law.q == q
        check_current(law, (r, r))
        laws.append(law)
    a, b = laws
    assert a.w == b.w and a.m == b.m
    print("same retained process, no adjacency or coverage, changes", a.changes, b.changes)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions for the replay.")
    binary()
    many()
    without_adjacency()
    print("current-role recovery matched all informative inputs")
