"""Exact two-role population bridge. See README.md for identification limits."""
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import argparse
import json
import sys

if not __debug__:
    raise RuntimeError("The rational fitter needs assertions enabled.")
root = Path(__file__).resolve().parent
lib = root.parent
sys.path.insert(0, str(lib))
from fit import I, add, sub, mm, inv, det, row, fit, times
from replay import stationary, observe

bits = range(2)
masks = range(8)


def exact(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, F)):
        raise ValueError("Use exact fractions or integers")
    r = F(x)
    if not 0 <= r <= 1:
        raise ValueError("Probability outside the unit interval")
    return r


def as_matrix(v):
    if not isinstance(v, (list, tuple)) or len(v) != 4:
        raise ValueError("Expected four cells")
    return tuple(map(exact, v))


def read_tables(raw):
    if set(raw) != {"kind", "no", "triples"} or raw["kind"] != "exact_population":
        raise ValueError("Only declared exact population tables are supported")
    no = list(map(as_matrix, raw["no"]))
    triples = list(map(as_matrix, raw["triples"]))
    if len(no) != 8 or len(triples) != 2 or sum(no[0]) != 1:
        raise ValueError("Counts, missing answers or malformed probabilities")
    if sum(map(sum, triples)) != 1:
        raise ValueError("Triple probabilities must sum to one")
    if any(not det(t) for t in no):
        raise ValueError("Singular no-find table")
    return no[0], triples, no


def hidden_pair(p, steps):
    """P(unequal endpoint roles) at a fixed stationary lag."""
    u, v = stationary(p)
    return 2*u*v*(1-det(p)**steps)


def label_pair(labels, n):
    """Observed disagreement by lag, allowing transition-dependent labels."""
    k = add(*labels)
    pi = stationary(k)
    left = [row(pi, m) for m in labels]
    for h in range(1, n):
        yield sum(sum(row(left[i], labels[1-i])) for i in bits)
        left = [row(v, k) for v in left]


def excess(lags, n):
    # 2/n times the number of unequal unordered pairs in each word.
    v = tuple(lags)
    if len(v) != n-1:
        raise ValueError("Missing lags")
    return (n-1)*v[0] - F(2, n)*sum((n-h)*q for h, q in enumerate(v, 1))


def contrasts(model, n):
    if type(n) is not int or not 2 <= n <= 500:
        raise ValueError("Choose length 2 to 500 for this exact implementation")
    f, labels, _, _ = model
    p = add(f, add(*labels))
    retained = [mm(inv(sub(I, f)), a) for a in labels]
    q = add(*retained)
    where = lambda a: excess((hidden_pair(a, h) for h in range(1, n)), n)
    return where(p), where(q), excess(label_pair(retained, n), n)


def extract(no, yes):
    """Inclusion-exclusion. Search i reports a find iff bit i is set in yes."""
    must_be_quiet = 7 ^ yes
    return sum((-1)**s.bit_count()*no[must_be_quiet | s]
               for s in masks if s & yes == s)


def breakdown(model, tables):
    """Unconditional masses indexed by (recorded left, right, exact search mask).
    Order inside each cell: adjacent/different, adjacent/same, gap/different, gap/same.
    """
    f, labels, sensitivity, alarms = model
    p = add(f, add(*labels))
    raw = [row(stationary(p), a) for a in labels]
    mass = sum(map(sum, raw))
    left = [times(1/mass, v) for v in raw]
    reservoirs = []
    for s in masks:
        tests = [k for k in range(3) if (1 << k) & s]
        quiet = prod(1-alarms[k] for k in tests)
        silent = tuple(x*prod(1-sensitivity[k][j] for k in tests)
                       for j, x in enumerate(f))
        missed = sub(inv(sub(I, silent)), I)
        reservoirs.append((times(quiet, I), times(quiet, missed)))
    ledger = {}
    for a, b in product(bits, repeat=2):
        cells = []
        for part in reservoirs:
            cells.append(tuple(
                sum(left[a][i]*mm(weight, labels[b])[2*i+j]
                    for i, j in product(bits, repeat=2) if (i == j) == same)
                for weight in part for same in [False, True]))
        for yes in masks:
            values = tuple(extract(v, yes) for v in zip(*cells, strict=True))
            reference = extract([t[2*a+b] for t in tables], yes)
            if min(values) < 0 or sum(values) != reference:
                raise ValueError("Impossible joint table")
            ledger[a, b, yes] = values
    assert sum(map(sum, ledger.values())) == 1
    return ledger


def conditional(ledger, yes=None, left=None):
    vs = [x for (a, b, y), x in ledger.items() if a != b and
          (yes is None or y == yes) and (left is None or a == left)]
    weights = tuple(map(sum, zip(*vs, strict=True)))
    prob = sum(weights)
    return prob, times(1/prob, weights) if prob else None


def analyze(raw, n=12):
    try:
        tables = read_tables(raw)
        rank, model = fit(*tables)
        if rank != 7 or model is None:
            return {"decision": "abstain", "reason": "rank " + str(rank)}
        if observe(model, flux=True) != tables:
            return {"decision": "abstain", "reason": "reconstruction mismatch"}
        ledger = breakdown(model, tables[2])
        contrasts_at_n = contrasts(model, n)
    except (ValueError, AssertionError, IndexError, ZeroDivisionError, TypeError) as e:
        return {"decision": "abstain", "reason": str(e) or "inadmissible mechanism"}
    return {"decision": "model conditional", "excess": contrasts_at_n, "ledger": ledger}


def show(answer):
    if answer["decision"] == "abstain":
        print("ABSTAIN", answer["reason"])
        return
    print("excess true retained reported", *(f"{float(x):+.6f}" for x in answer["excess"]))
    print("labels ABC  mass         adjacent/diff   adj/same   missed/diff  missed/same")
    for a, title in [(None, "both"), (0, "0->1"), (1, "1->0")]:
        for yes in [None, *masks]:
            prob, values = conditional(answer["ledger"], yes, a)
            mask = "any" if yes is None else format(yes, "03b")[::-1]
            print(title, mask, f"{float(prob):.8f}",
                  " ".join(f"{float(100*x):11.5f}%" for x in values) if values else "empty")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("-n", type=int, default=12)
    args = parser.parse_args()
    show(analyze(json.loads(args.data.read_text(encoding="utf-8-sig")), args.n))
