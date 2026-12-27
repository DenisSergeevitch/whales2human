"""Exact interval identities. No sensor values, vertex enumeration or LP needed."""
from collections import Counter
from fractions import Fraction as F

from cohort import UNIT


R = F(3, 20)
HALF = F(1, 2)


def certificate(x, y, t, m):
    # Coordinates relative to 3 s. Each signed rectangle contributes two
    # opposite jumps. If the jumps cancel, so do all window integrals.
    jumps = Counter()

    def add(center, radius, sign):
        assert HALF <= radius <= 3*HALF
        jumps[center-radius] += sign
        jumps[center+radius] -= sign

    for k in range(m):
        u = t + 2*k*x
        add(x, u+x, 1)
        add(0, u, -1)
    add(y, m*x, -1)
    assert not any(jumps.values())


def tempo(i, j, p, q):
    # Exchange the two right endpoints. The resulting intervals have
    # the same summed indicator as the originals, including overlaps.
    def fits(left, right, d):
        return 1 <= right-left <= 3 and abs(left+right-2*d) <= 2*R

    def crossed(a, b, c, d, center):
        return fits(a, d, center) and fits(c, b, center)

    if any(crossed(p-1, p+1, q-1, q+1, center) for center in (i, j)):
        return "two-paces"
    # Seek one short-endpoint pulse and one pace pulse that become
    # two long-endpoint pulses upon exchanging ends.
    for r in (p, q):
        # The three width and center constraints bound a, b, a+b
        # and b-a. Use the smallest possible a, then the smallest b,
        # verifying every constraint directly on the chosen intervals.
        low_b = max(r, 2*(j-R)-r+1)
        high_b = min(r+2, 2*(j+R)-r+1)
        a = max(r-2, 2*(j-R)-r-1, 2*(i-R)-high_b, low_b-3, i-R-3*HALF)
        b = max(low_b, a+1, 2*(i-R)-a)
        if fits(a, b, i) and crossed(a, b, r-1, r+1, j):
            return "single-pace"
    return "unresolved"


def reason(a, b):
    i, j = sorted((F(a.d, UNIT), F(b.d, UNIT)))
    if j-i <= 2*R:
        return "shared"
    if i <= R:
        return "onset"
    if any(abs(d - F(p, UNIT)) <= R for d in (i, j) for p in (a.p, b.p)):
        return "pace"

    # This explanatory search is deliberately incomplete. A witness
    # rules out every positive linear margin, failure to find one does not.
    for m in (1, 2):
        x = max(i-R, HALF/m)
        y = max(j-R, HALF + m*x)
        if x <= i+R and y <= j+R and y + (m-1)*x <= 3*HALF:
            certificate(x, y, y-m*x, m)
            return f"chain-{m}"
    return tempo(i, j, F(a.p, UNIT), F(b.p, UNIT))


def audit(calls, links, retained):
    labels = {(i, j): reason(calls[i], calls[j]) for i, j in links}
    assert len(labels) == len(links)
    unresolved = {key for key, value in labels.items() if value == "unresolved"}
    assert unresolved == {(r.i, r.j) for r in retained}
    ids = {k for ij in unresolved for k in ij}
    print("Separate exact zero-margin check", sorted(Counter(labels.values()).items()))
    print("Unresolved events", len(ids), "dates", sorted({calls[k].date for k in ids}),
          "groups", len({calls[k].group for k in ids}))
