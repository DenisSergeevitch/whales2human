"""Finite exact grid verification of the mixed-boundary one-versus-two converse."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement


def canonical(counts):
    return tuple(sorted((k, v) for k, v in counts.items() if v))


def sum_signatures(a, b):
    result = Counter(dict(a))
    result.update(dict(b))
    return canonical(result)


def comb_signature(M, H, z):
    """Evenization of the signed image measure on the circle of length 4M."""
    atoms = ((z, 1), (2 * M - z, 1), (2 * M + z, -1), (4 * M - z, -1))
    values = Counter()
    for pos, sign in atoms:
        values[pos % (4 * M)] += sign
        values[(2 * H - pos) % (4 * M)] += sign
    return canonical(values)


def arrival_signature(M, H, z):
    """Directly enumerate the unfolded image paths, including zero displacement."""
    limit = 12 * M
    values = Counter()
    for n in range(-8, 9):
        gain = (-1) ** abs(n)
        for image, sign in ((2 * n * M + z, gain), (2 * n * M - z, -gain)):
            u = abs(image - H)
            if u <= limit:
                values[u] += sign
    return canonical(values)


def search(M, method):
    found = set()
    probes = 0
    for H in range(1, M):
        signatures = {z: method(M, H, z) for z in range(1, M)}
        inverse = defaultdict(list)
        for z, sig in signatures.items():
            inverse[sig].append(z)
        for p, q in combinations_with_replacement(range(1, M), 2):
            sig = sum_signatures(signatures[p], signatures[q])
            probes += 1
            for s in inverse.get(sig, ()):
                found.add((H, s, p, q))
    return found, probes


def anticipated(M):
    if M % 3:
        return set()
    H = 2 * M // 3
    return {(H, H + d, *sorted((H - d, d))) for d in range(1, M // 3)}


def zero_range_signature(M, H, z, onset):
    """Three late periods of exact weighted arrivals at horizontal range zero."""
    assert z != H
    values = Counter()
    for n in range(-14, 15):
        gain = (-1) ** abs(n)
        for image, sign in ((2 * n * M + z, gain), (2 * n * M - z, -gain)):
            u = abs(image - H)
            t = onset + u
            if 12 * M <= t < 24 * M:
                values[t] += Fraction(sign, u)
    return canonical(values)


def zero_range_search(M):
    found = set()
    probes = 0
    for H in range(1, M):
        depths = [z for z in range(1, M) if z != H]
        variants = {
            (z, t): zero_range_signature(M, H, z, t)
            for z in depths
            for t in range(-M, M + 1)
        }
        inverse = defaultdict(list)
        for z in depths:
            inverse[variants[z, 0]].append(z)
        for p, q in combinations_with_replacement(variants, 2):
            sig = sum_signatures(variants[p], variants[q])
            probes += 1
            for z in inverse.get(sig, ()):
                found.add((H, z, p, q))
    expected = {(H, z, (p, 0), (q, 0)) for H, z, p, q in anticipated(M)}
    assert found == expected, (M, found ^ expected)
    print(
        f"zero range grid L={M}: {probes} depth/onset pair signatures; {len(found)} equalities, all at common onset"
    )


def main():
    for M in (3, 6, 12, 24, 30, 60, 61):
        comb, probes = search(M, comb_signature)
        paths, path_probes = search(M, arrival_signature)
        expected = anticipated(M)
        assert comb == paths == expected, (M, comb ^ expected, paths ^ expected)
        assert probes == path_probes
        print(
            f"grid L={M}: {probes} pair signatures, {probes * (M - 1)} possible triples, {len(comb)} equalities; both methods match"
        )
    # Endpoint degeneracies are outside the strict-depth theorem. These are
    # formal comb identities, not a physical boundary-source prescription.
    M = 12
    H = 8
    assert comb_signature(M, H, 0) == ()
    assert comb_signature(M, H, M) == sum_signatures(
        comb_signature(M, H, M // 3), comb_signature(M, H, M // 3)
    )
    print("Formal d=0 and d=L/3 boundary identities verified (excluded).")
    for M in (4, 6, 9):
        zero_range_search(M)


if __name__ == "__main__":
    main()
