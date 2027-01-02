"""Post hoc review check. Keep the original rules fixed under a shared shift."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import POLICIES, POWER, SIZE, counts, fixed, masses, policy, solve, tails
from state import blocks


def independent_mix(m, n, rules):
    a, b, _, _ = zip(*(policy(m, n, *rule) for rule in rules))
    weights = solve([[1]*len(rules), a, b], [1, SIZE, POWER])
    assert min(weights) >= 0 and sum(weights) == 1
    return weights


def fixed_tie(total):
    """Independent full-read test. Spend exactly 5% including a randomized tie."""
    target = SIZE * 20**total
    cut = next(i for i, (p, _) in enumerate(tails(total)) if p <= target) - 1
    fraction = (target - tails(total)[cut+1][0]) / masses(total)[cut][0]
    assert 0 <= fraction <= 1
    return cut, fraction


def rejection(first, second, rules, weights):
    """Numerator for each stop rule using the current two independent block laws."""
    tail = [0]
    for v in reversed(second):
        tail.append(tail[-1]+v)
    tail.reverse()
    denominator = sum(first)*tail[0]
    numerators = []
    for low, high, total in rules:
        early = sum(first[high:])*tail[0]
        later = sum(first[i]*tail[min(len(second), max(0, total-i))]
                    for i in range(low, high))
        numerators.append(early+later)
    return sum(w*x for w, x in zip(weights, numerators))/denominator


def main():
    m, n = counts()
    assert (m, n) == (405, 237)
    mix_a = independent_mix(m, n, POLICIES[0])
    mix_b = independent_mix(n, m, POLICIES[1])
    k, tie = fixed_tie(m+n)
    print("Full read: boundary", k, "tie probability", float(tie))
    # Always read the second block. Randomize between adjacent thresholds.
    full = [(0, m+1, k), (0, m+1, k+1)]
    for d in (0, 1, 2, 3, 5):
        rates = []
        for law in (0, 1):
            a = [p[law] for p in masses(m)]
            b = [p[law] for p in blocks(n, d, False)]
            assert sum(a) == 20**m and sum(b) == 2*100**n
            rates.append((rejection(a, b, POLICIES[0], mix_a),
                          rejection(b, a, POLICIES[1], mix_b),
                          rejection(a, b, full, (tie, 1-tie))))
        if d == 0:
            assert rates[0] == (SIZE, SIZE, SIZE)
            assert rates[1] == (POWER, POWER, fixed(m+n))
        print("Shift", d, "points, false alarms and power (%)")
        for name, (a, b) in zip(("405 first", "237 first", "all 642"), zip(*rates)):
            print(f"  {name:9s} {float(a*100):.6f} {float(b*100):.6f}")


if __name__ == "__main__":
    main()
