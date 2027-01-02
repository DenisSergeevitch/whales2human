"""Independent synthetic checks for T-4409. No research files needed."""

from decimal import Decimal as D
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forecast as F


def direct(past, target):
    """Expand the squared prediction errors in every category."""
    assert len(past) == 4
    out = Q(0)
    for k in {v for group in past for v in group} | {target}:
        v = [Q(group.count(k), len(group)) for group in past]
        a = sum(v)/4
        b = (7*sum(v[:3])+11*v[3])/32
        y = int(k == target)
        out += (a-y)**2-(b-y)**2
    return out


def draw(groups):
    return [F.Stamp(i*4, tuple(g), D(4*i+1), D(4*i+1)) for i, g in enumerate(groups)]


def four_bands():
    s = draw(["A", "B", "C", "D"])
    q, p, _ = F.forecast(s)
    choices = tuple("ABCD")
    delta = [direct([x.labels for x in s], t) for t in choices]
    assert delta == [a-b for a, b in zip(F.losses(q, choices), F.losses(p, choices))]
    for name, masses in [("uniform", (1, 1, 1, 1)), ("recent", (7, 7, 7, 11)),
                         ("newest", (0, 0, 0, 1)), ("oldest", (1, 0, 0, 0)),
                         ("repeat .28", (24, 24, 24, 28))]:
        exp = sum(w*d for w, d in zip(masses, delta))/sum(masses)
        print(name, exp, F.fmt(exp))
        assert (exp > 0) == (name in ["recent", "newest"])
    # Change every aspect of a target without changing the issued laws.
    for t, labels in product([13, 14, 15, 23], ["", "B", "AD", "D"]):
        future = F.Stamp(t, tuple(labels), D(t+500), D(t+500))
        status, _ = F.score(s, F.forecast(s), future, "main")
        want = ("later" if t == 23 else "barred" if not labels
                else "overlap" if t <= 14 else "scored")
        assert status == want
        assert F.forecast((s+[future])[:4])[:2] == (q, p)
    print("Future edits and timing cases", 16)


def brute(groups, used):
    choices = [set((p[0], p[-1]) for p in permutations(g)) if g else {("", "")}
               for g in groups]
    totals = []
    for order in product(*choices):
        value = sum(direct([(order[i][1],) for i in range(j-4, j)], order[j][0]) for j in used)
        totals.append(value)
    return min(totals), max(totals)


def tied():
    rng = Random(4409)
    both = windows = strict = 0
    for _ in range(120):
        n = rng.randrange(5, 10)
        groups = [rng.choice(["A", "B", "C", "AB", "AA", "BB", "ACC"]) for _ in range(n)]
        if rng.randrange(4) == 0:
            groups[0] = ""
        use = [j for j in range(4, n) if all(groups[j-4:j+1]) and rng.randrange(5)]
        if not use:
            use = [n-1]
            if n == 5 and not groups[0]:
                groups[0] = "BA"
        stamps = draw(groups)
        low, high = F.ordered(stamps, use)
        assert (low, high) == brute(groups, use)
        bounds = [F.ordered(stamps, [j]) for j in use]
        relaxed = tuple(sum(col) for col in zip(*bounds))
        assert relaxed[0] <= low <= high <= relaxed[1]
        strict += relaxed != (low, high)
        both += 1
        for j in use:
            r = [direct(groups[j-4:j], target) for target in groups[j]]
            issued = F.forecast(stamps[j-4:j])
            _, score = F.score(stamps[j-4:j], issued, stamps[j], "main")
            assert score[:3] == (min(r), mean(r), max(r))
            windows += 1
    print("Order exhaustions, fractional windows, strict joint bounds", both, windows, strict)
    assert strict > 0


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    four_bands()
    tied()
