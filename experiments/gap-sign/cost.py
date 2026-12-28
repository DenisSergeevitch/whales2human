"""Information cost when previous verifications must also be paid for."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement, product
from math import ceil
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from budgets import divergence_limit
from family import ALTERNATIVES, HALF, TIE, truth
from history import bounds, side_bounds


# Digits 0,1,2 encode equal reports with status unknown, yes, no.
# Digits 3,4,5 are the same states for unequal reports.
SCALE = 10**12
SIDES = [s for n in range(4) for s in product(range(6), repeat=n)]
WINDOWS = [s for s in SIDES if s <= s[::-1] and any(x % 3 for x in s)]


def key(window):
    return min(window, window[::-1])


@cache
def change(left, center, right, answer):
    """Signed multiplicities of changed windows. Each side runs outward."""
    delta = Counter()
    for i in range(len(left)+1):
        for j in range(len(right)+1):
            if i+j > 2:
                continue
            a, b = left[:i][::-1], right[:j]
            delta[key(a+(center,)+b)] -= 1
            delta[key(a+(center+answer,)+b)] += 1
    return {s: v for s, v in delta.items() if v and any(x % 3 for x in s)}


def test_changes():
    """Compare local changes to a full recount on every short list."""
    def recount(seq):
        return Counter(key(seq[i:j]) for i in range(len(seq))
                       for j in range(i+1, min(i+3, len(seq))+1)
                       if any(x % 3 for x in seq[i:j]))
    count = 0
    for n in range(1, 6):
        for seq in product(range(6), repeat=n):
            before = recount(seq)
            for i, x in enumerate(seq):
                if x % 3:
                    continue
                context = seq[:i][::-1][:2], x, seq[i+1:i+3]
                for answer in (1, 2):
                    after = recount(seq[:i]+(x+answer,)+seq[i+1:])
                    after.subtract(before)
                    assert {s: v for s, v in after.items() if v} == change(*context, answer)
                    count += 1
    return count


@cache
def signature(side, inside):
    """Recover labels and flag states in the orientation used by side_bounds."""
    labels = [inside]
    for digit in side:
        labels.append(labels[-1] ^ (digit//3))
    return tuple(reversed(labels)), tuple(x % 3 for x in reversed(side))


def rows(z):
    """Yield constraints. Flipping all reports or reversing the list is immaterial."""
    alt, tie = (side_bounds(HALF, model, 4) for model in (z, TIE))
    for left, right in combinations_with_replacement(SIDES, 2):
        for bit in (0, 1):
            a, b = signature(left, 0), signature(right, bit)
            context = left[:2], 3*bit, right[:2]
            ps, qs = bounds(alt, a, b, z), bounds(tie, a, b, TIE)
            for p in ps:
                yield context, p, max(divergence_limit(p, q) for q in qs)


def fit(z):
    """Propose a nonnegative potential from the model, starting at zero."""
    import numpy as np
    from scipy.optimize import linprog

    groups = defaultdict(list)
    for context, p, d in rows(z):
        groups[context].append((float(p), 1000*float(d)))
    data = []
    for context, pairs in groups.items():
        yes, no = (change(*context, answer) for answer in (1, 2))
        a, b = (np.array([delta.get(s, 0) for s in WINDOWS]) for delta in (yes, no))
        ps, ds = np.asarray(pairs).T
        data.append((a-b, b, ps, ds))
    # Add a most constraining line from each group at every iteration.
    weights = np.zeros(len(WINDOWS))
    active = {}
    for _ in range(8):
        old = len(active)
        for i, (slope, base, ps, ds) in enumerate(data):
            j = int(np.argmax(ds+ps*(slope @ weights)))
            active[i, j] = (np.append(base+ps[j]*slope, -1), -ds[j])
        if old == len(active):
            break
        matrix, rhs = zip(*active.values())
        fit = linprog(np.append(np.zeros(len(weights)), 1), A_ub=matrix,
                      b_ub=rhs, bounds=(0, None), method="highs")
        if not fit.success:
            raise RuntimeError(fit.message)
        weights = fit.x[:-1]
    return [max(0, round(float(x)*SCALE/1000)) for x in weights]


def verify(z, weights):
    """Maximize information plus expected potential increment using fractions."""
    assert set(weights) == set(WINDOWS) and min(weights.values()) >= 0

    @cache
    def update(context):
        return tuple(sum(weights[s]*v for s, v in change(*context, answer).items())
                     for answer in (1, 2))

    raw = adjusted = F(0)
    count = 0
    for context, p, d in rows(z):
        yes, no = update(context)
        raw = max(raw, d)
        adjusted = max(adjusted, d+F(no, SCALE)+p*F(yes-no, SCALE))
        count += 1
    assert count == 4*259*260//2
    for name, value in (("local", raw), ("with cost", adjusted)):
        # Round the reported upper bound outward, also use that number for n.
        upper = F(ceil(value*SCALE), SCALE)
        required = ceil(F(19, 10)/upper)
        print(truth(z), name, "rows", count, "upper", f"{float(upper):.12f}",
              "required", required)
    return upper


def common_cap(uppers):
    """Post hoc implication for one rule required to succeed at both signs."""
    def log_lower(x):
        assert 1 <= x <= 2
        y = (x-1)/(x+1)
        return 2*sum(y**j/j for j in (1, 3, 5, 7, 9))

    cuts = (F(487, 10000), F(13, 10000))
    assert sum(cuts) == F(1, 20)
    required = []
    for alpha, u, k in zip(cuts, uppers, (13, 34)):
        # 5 kl(.8,alpha) = log(2**k * x) with 1 <= x <= 2.
        x = (F(4, 5)/alpha)**4 / (5*(1-alpha)*2**k)
        lower = (k*log_lower(F(2))+log_lower(x))/(5*u)
        required.append(ceil(lower))
    return min(required)


def main():
    if sys.argv[1:]:
        sys.exit("Run without arguments. The search and verification run together.")
    import numpy as np
    import scipy

    print("Python", sys.version.split()[0], "NumPy", np.__version__, "SciPy", scipy.__version__)
    print("full-list changes checked", test_changes())
    uppers = []
    for z in ALTERNATIVES:
        # Keep the proposal in memory only. Rebuild all inequalities using
        # exact fractions, independent of the solver's claimed objective.
        proposal = dict(zip(WINDOWS, fit(z), strict=True))
        uppers.append(verify(z, proposal))
    print("post hoc common integer cap at least", common_cap(uppers))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions for the replay.")
    main()
