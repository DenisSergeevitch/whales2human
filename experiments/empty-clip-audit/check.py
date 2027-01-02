"""Exact examples for rechecking triple flags. No recordings or dependencies."""

from fractions import Fraction as F
from itertools import product
from math import prod

Law = dict[str, F]
PATTERNS = ["".join(bits) for bits in product("01", repeat=3)]


def check(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


def independent(a: F, b: F, c: F) -> Law:
    return {
        k: prod(
            (p if bit == "1" else 1 - p for bit, p in zip(k, (a, b, c), strict=True)),
            start=F(1),
        )
        for k in PATTERNS
    }


def mix(off: Law, q: F, on: str) -> Law:
    return {k: (1 - q) * off[k] + q * (k == on) for k in PATTERNS}


def rates(law: Law) -> tuple[F, F]:
    """One clip and three independent clips from this law, respectively."""
    check(sum(law.values()) == 1 and min(law.values()) >= 0, "invalid law")
    marginals = [sum((law[k] for k in PATTERNS if k[j] == "1"), F(0)) for j in range(3)]
    return law["111"], prod(marginals, start=F(1))


def ambiguity() -> None:
    off = independent(F(7, 97), F(17, 97), F(22, 97))
    q = F(3, 100)
    fresh = mix(off, q, "111")
    # Before selection: accept every empty clip and half of those with starts.
    kept = {k: F(97, 103) * off[k] + F(6, 103) / 2 * (k == "111") for k in PATTERNS}
    total = sum(kept.values(), F(0))
    missed = {k: kept[k] / total for k in PATTERNS}
    check(missed == fresh, "one-clip mismatch")
    s, x = rates(missed)
    shared_x = F(0)
    count = 0
    for a, b, c in product(PATTERNS, repeat=3):
        p = fresh[a] * fresh[b] * fresh[c]
        check(p == missed[a] * missed[b] * missed[c], f"mismatch: {a} {b} {c}")
        count += 1
        if a[0] == b[1] == c[2] == "1":
            # With one switch for the whole encounter, mix after multiplying.
            shared_x += (1 - q) * off[a] * off[b] * off[c] + q * (a == b == c == "111")
    r = (F(6, 103) / 2 / total) / s
    check(count == 512 and shared_x == s > x, "crossed comparison")
    check((s, x, 1 - x / s) == (F(6169, 188180), F(1, 200), F(52281, 61690)), "rates")
    check(r == F(28227, 30845) and r >= 1 - x / s, "start fraction")
    print(f"Fresh vs missed: {len(fresh)} patterns, {count} sequences equal")
    print(f"S={s} X={x} (shared switch: X={shared_x})")
    print(f"Required under the assumptions: {1 - x / s}; missed-start example: {r}")


def weights() -> None:
    off = independent(F(1, 10), F(1, 10), F(1, 10))
    q = F(1, 10)
    s1, x1 = rates(mix(off, q, "111"))
    s2, x2 = rates(off)
    check(q / s1 >= 1 - x1 / s1 and x2 == s2, "single encounters")
    s, x = (s1 + s2) / 2, (x1 + x2) / 2
    weighted, naive = q / (s1 + s2), (q / s1 + 0) / 2
    check((s, x) == (F(1019, 20000), F(7859, 2000000)), "encounter means")
    check(naive < 1 - x / s <= weighted, "weighting reversal")
    print(f"Two encounters: naive={naive} required={1 - x / s} weighted={weighted}")


def suppression() -> None:
    off = independent(F(1, 5), F(1, 5), F(1, 5))
    s, x = rates(mix(off, F(1, 2), "000"))
    check((s, x) == (F(1, 250), F(1, 1000)), "suppression rates")
    r = (s - off["111"] / 2) / s
    check(r == 0 < 1 - x / s, "suppression counterexample")
    print(f"Starts always give 000: apparent bound={1 - x / s} actual={r}")


if __name__ == "__main__":
    ambiguity()
    weights()
    suppression()
