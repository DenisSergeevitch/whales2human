"""T-4890 independent minimax check with rational arithmetic. Only Python stdlib."""

import csv
import gzip
import hashlib
import io
import json
import sys
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path


def load(root, name, digest):
    data = (root / name).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Check {name} at T-4535 268f1a2")
    return data.decode()


def fraction_text(x, digits=3):
    n = (x * (10**digits)) // 1
    ip, fp = divmod(abs(n), 10**digits)
    return f"{'-' if n < 0 else ''}{ip}.{fp:0{digits}d}"


def up(x, digits=3):
    # Round toward positive infinity. Intended for positive baseline thresholds.
    n = -((-x * (10**digits)) // 1)
    return fraction_text(Q(n, 10**digits), digits)


def credit(floor, signed):
    # Recover the positive range credit, in scaled metres, from the constraint on
    # a station. Even a station with no range information has nonnegative credit.
    return max(0, 20 + Q(147, 100) * floor + Q(29, 320) * (signed + 64))


def gain_bound(signed, known_length):
    return (known_length - 20 - Q(29, 320) * (signed + 464)) * Q(100, 147)


def reduce_full(floor, gaps, radius, gate):
    # For each possible winning station the 2 unknown gaps are independent.
    # Hence min_{a,b} max{f(a), g(b)} = max{min f, min g}.
    choices = [[g + j for j in range(-radius, radius + 1) if g + j > gate] for g in gaps]

    def direction(sign):
        witnesses = []
        for winner in (0, 1):
            station = []
            for i, allowed in enumerate(choices):
                station.append(
                    min(
                        gain_bound(
                            sign * t, Q(29, 27) * credit(floor, sign * t) if i == winner else Q(0)
                        )
                        for t in allowed
                    )
                )
            witnesses.append(max(station))
        return min(witnesses)

    both = direction(1), direction(-1)
    return len(choices[0]) * len(choices[1]), both


def grid_check(floor, gaps, radius, gate):
    # Integer comparator cross-check without separability or a closed form.
    # 16 ticks/ms, 16000 length units per metre, then denominator 27.
    choices = [[g + j for j in range(-radius, radius + 1) if g + j > gate] for g in gaps]
    res = [None, None]
    for d, sgn in enumerate((1, -1)):

        def pair(g):
            c = 320000 + 1450 * (sgn * g + 64)
            plain = -27 * (c + 1450 * 400)
            return plain, plain + 29 * max(0, c + 1470 * 16 * floor)

        one, two = ([pair(x) for x in column] for column in choices)
        z = min(min(max(i[0], j[1]), max(i[1], j[0])) for i in one for j in two)
        res[d] = Q(z, 27 * 1470 * 16)
    return tuple(res)


def check_controls():
    # Exact uniform identity including zeros. L^2 - (x - R + kR)^2 = k(2-k)R^2.
    count = 0
    for x in (0, 1, 2, 17, 500):
        for R in (0, 1, 3, 19, 300):
            for k in map(Q, ("0", "1/4", "1", "3/2", "2")):
                lhs = (x - (1 - k) * R) ** 2 + k * (2 - k) * R**2
                assert lhs == (x - R) ** 2 + 2 * x * R * k
                assert lhs >= (x - R + k * R) ** 2
                count += 1
    # At the fast interface y*=hm/sqrt(1-m^2) is strictly interior.
    m = Q(29, 31)
    f = 10**22
    n = (1 - m * m) * f * f
    t = Q(isqrt(n.numerator // n.denominator), f)
    assert t * t <= 1 - m * m < (t + Q(1, f)) ** 2
    assert 0 < 70 * m < 400 * t
    assert (400 * m + 70 * t) + 300 * m == 700 * m + 70 * t
    # Slow ball: BX and AB can stay in fast water; every AX pays extra.
    assert min((m + Q(1, 10) * (1 - m)) ** 2, m * m * Q(101, 100)) > m * m
    print(
        "uniform checks",
        count,
        "AX BX AB (truncated to 6)",
        *[fraction_text(x, 6) for x in (400 * m + 70 * t, 300 * m, 700 * m + 70 * t)],
    )


def verify(root):
    parent = json.loads(
        load(
            root,
            "expected.json",
            "47a9167ad91368537f7b4904a354f0c31f4b760fb232c39bbbd8a488cd1565c2",
        )
    )
    a = load(root, "angles.csv", "848aba6e00eec2dc87b0f1e911ed71164042eb9235cbc21e84a4dc7b474f5c43")
    b = load(
        root, "exclusions.csv", "b609ab691b0d6f96c16f5edb25ab46d9c3214858d4e82b09c3506bc69d57b042"
    )
    table = {
        (r["case"], r["view"], r["station"]): int(r["gap_ticks"])
        for r in csv.DictReader(io.StringIO(a))
    }
    rows = {r["case"]: r for r in csv.DictReader(io.StringIO(b)) if r["group"] == "close"}
    panel = parent["panels"]["close"]
    layers = parent["layers"]["close"]
    print(
        "selection",
        *[panel[k] for k in ["initial", "eligible", "same", "strict15"]],
        layers["counts"]["layers"],
        layers["counts"]["late25"],
    )
    assert set(layers["floors"]) == {"9", "18"} and len(rows) == 3
    for key in sorted(layers["floors"], key=int):
        f = layers["floors"][key]
        gap = [table[key, "rays", s] for s in ("384", "705")]
        assert gap == [table[key, "second", s] for s in ("384", "705")]
        assert gap == [16 * Q(rows[key]["gap" + s + "_ms"]) for s in ("384", "705")]
        print("case", key, "D0 floor", f, "ticks", *gap)
        for radius, gate in [(0, 0), (64, 0), (64, 64)]:
            n, bounds = reduce_full(f, gap, radius, gate)
            assert bounds == grid_check(f, gap, radius, gate)
            crit = 25 + (min(bounds) - 15) * Q(147, 145)
            print(
                "radius",
                radius,
                "gate",
                gate,
                "pairs",
                n,
                "ms",
                *map(str, bounds),
                "down",
                *map(fraction_text, bounds),
                "Dcrit",
                fraction_text(crit),
                "passes",
                min(bounds) > 15,
            )
    check_controls()
    file_overlap(root.parent)


def file_overlap(root):
    """Join recording pairs, never presumed animals or calls, at the T-4535 snapshot."""

    def rows(name, digest):
        data = (root / name).read_bytes()
        if name.endswith(".gz"):
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Check {name} at T-4535 268f1a2")
            content = gzip.decompress(data).decode()
        else:
            content = load(root, name, digest)
        return list(csv.DictReader(io.StringIO(content)))

    cases = [
        (r["file384"], r["file705"])
        for r in rows(
            "ble-missing-middle/cases.csv",
            "dfd878c3e373af23e338fe56591aa994475a7f765d92cd00d5b518657af93a6e",
        )
        if r["shift"] == "0"
    ]
    landers = rows(
        "two-landers/table.csv.gz",
        "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee",
    )
    windows = rows(
        "two-track-minutes/audit/windows.csv",
        "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49",
    )
    transfer = rows(
        "ble-baseline-transfer/pair-scores.csv",
        "8db5621d67b45ec0e590e944f1af4917c29c8bff01dd7ebbe307b4402a7a03c3",
    )
    assert tuple(map(len, (cases, landers, windows, transfer))) == (24, 824, 570, 60)
    for key in (9, 18):
        pair = cases[key - 1]
        members = [i + 1 for i, p in enumerate(cases) if pair == p]
        length = sum(
            pair
            == (
                r["recording_384"].removeprefix("AMAR384."),
                r["recording_705"].removeprefix("AMAR705."),
            )
            for r in landers
        )

        def count(table):
            return sum((r["A"], r["B"]) == pair for r in table)

        print(
            "same recording pair as",
            key,
            "T3326",
            members,
            "T3512",
            length,
            "T3063",
            count(windows),
            "T3612",
            count(transfer),
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify(Path(sys.argv[1]))
