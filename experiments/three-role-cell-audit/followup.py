"""Exact post hoc check of an unknown common adjudication flip rate."""

from fractions import Fraction


def posterior_cells():
    """Return probabilities for true roles 0 and 2, in plus/minus order."""
    t = Fraction(1, 800)
    scale = 1 / (1 + 8 * t)
    a = (1 - 2 * t**2) / (1 + 2 * t**2)
    b = 2 * t / (1 + 2 * t**2)
    off_diagonal = 1 - scale * a
    shift = scale * b
    return {
        0: (off_diagonal / 2 - shift, off_diagonal / 2 + shift),
        2: (off_diagonal / 4 + shift, off_diagonal / 4 - shift),
    }


def observed(p, flip):
    return p + flip * (1 - 2 * p)


def main():
    cells = posterior_cells()
    limit = Fraction(1, 100)
    matches = {0: Fraction(1600, 321599), 2: Fraction(320000, 64640001)}
    for role, pair in cells.items():
        lower, higher = sorted(pair)
        assert 0 < lower < higher < Fraction(1, 2)
        match = (higher - lower) / (1 - 2 * lower)
        assert 0 < match < limit and match == matches[role]
        assert observed(lower, match) == observed(higher, 0)
        assert higher < min(observed(lower, limit), observed(higher, limit))
        print(f"role={role} matching flip={match}")

    for rotation, p0, p2, direction in zip(("plus", "minus"), cells[0], cells[2], (1, -1)):
        gap = p2 - p0
        endpoints = [observed(p2, flip) - observed(p0, flip) for flip in (0, limit)]
        assert endpoints == [gap, (1 - 2 * limit) * gap]
        assert all(direction * endpoint > 0 for endpoint in endpoints)
        print(f"{rotation}: q2-q0 in [{min(endpoints)}, {max(endpoints)}]")
    print("CHECK PASS: single-target overlap and two-target sign separation")


if __name__ == "__main__":
    main()
