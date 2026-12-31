"""Exact role reassignment with one count per annotated call."""
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def scores(cell, fixed, cyclic):
    small, large = sorted((cell[0].p.label, cell[0].a.label))
    roles = [t.p.label == small for t in cell]
    free = [i for i, t in enumerate(cell) if t.p.row not in fixed]
    k = sum(roles[i] for i in free)
    locked = sum(t.margin for t in cell if t.p.row in fixed)

    def margin(low):
        total = locked
        for i in free:
            p, a = (small, large) if i in low else (large, small)
            q = cell[i].q.label
            total += (q == p) - (q == a)
        return total

    if cyclic:
        values = []
        for j, score in enumerate(audit.rotations(cell)):
            shifted = roles[j:] + roles[:j]
            if all(x == y or i in free for i, (x, y) in enumerate(zip(roles, shifted))):
                values.append(score)
    else:
        values = [margin(set(low)) for low in combinations(free, k)]
        # Independent extrema: start with every free P large, then flip k.
        gains = sorted(2 * ((cell[i].q.label == small) - (cell[i].q.label == large))
                       for i in free)
        base = locked - sum(gains) // 2
        assert min(values) == base + sum(gains[:k])
        assert max(values) == base + sum(gains[len(gains)-k:])
    assert sum(t.margin for t in cell) in values
    return min(values), max(values), Fraction(sum(values), len(values))


def report(name, trials, lock=True, cyclic=False):
    fixed = {t.q.row for t in trials} if lock else set()
    hits = Counter(t.margin for t in trials)
    low = high = groups = rows = 0
    mean = Fraction()
    for cell in audit.groups(trials, "section").values():
        a, b, m = scores(cell, fixed, cyclic)
        low += a
        high += b
        mean += m
        if a != b:
            groups += 1
            rows += len(cell)
    print(name, len(trials), hits[1], hits[-1], hits[0],
          sum(t.p.row in fixed for t in trials), low, high, round(float(mean), 4),
          groups, rows)
    return low, high, groups, rows


def main(root):
    calls, links = audit.read(root)
    trials, _ = audit.reconstruct(calls, False)
    assert Counter(t.margin for t in trials) == {1: 101, -1: 21, 0: 34}
    print("Distinct calls", len({c.row for t in trials for c in (t.p, t.a, t.q)}))
    for field in ("p", "a", "q"):
        assert len({getattr(t, field).row for t in trials}) == len(trials)
    disputed = audit.disputes(calls)
    flags = {t: audit.exclusion(t, links, disputed) for t in trials}
    print(Counter(flags.values()))
    for cell in audit.groups(trials, "section").values():
        if len(set(audit.rotations(cell))) > 1:
            print("Variable group: P A Q lines, margin")
            for t in cell:
                print(t.p.row, t.a.row, t.q.row, t.margin)
    for name, sample in [('all', trials), ('strict', [t for t in trials if flags[t] == 'keep'])]:
        print(name, "N P A neither locked min max mean variable_groups rows")
        original = report("free", sample, False)
        if name == 'all':
            assert original == (64, 82, 5, 18)
        report("linked", sample)
        report("cyclic-linked", sample, cyclic=True)
        for day in audit.DATES:
            report(day, [t for t in sample if t.day == day])
        report("omit-March2", [t for t in sample if t.day != "2015-03-02"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
