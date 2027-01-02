"""Exact inequalities behind layers.md, including the worst observed marginals."""

import csv
from fractions import Fraction as Q
from pathlib import Path
from itertools import product


def certify(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert {row["pair"] for row in rows} == {"BD", "CD"}
    expected = set(
        product(
            ("2-24", "3-15", "10-24"), ("51", "81"), ("best", "A"), ("aligned", "own"), ("BD", "CD")
        )
    )
    assert (
        len(rows) == 48
        and {tuple(r[k] for k in ("band", "width", "anchor", "mode", "pair")) for r in rows}
        == expected
    )
    for row in rows:
        assert Q(row["gmin"]) <= Q(row["gmax"]) and Q(row["fmin"]) <= Q(row["fmax"])
    for pair in ("BD", "CD"):
        group = [r for r in rows if r["pair"] == pair]
        lead = min(Q(r["lead"]) for r in group)
        shallow = min(Q(r["fmin"]) for r in group)
        deep = max(Q(r["gmax"]) for r in group)
        assert len(group) == 24
        assert lead >= 60 and shallow >= Q("7.706") and deep <= Q("8.634")
        print(pair, "min lead, min shallow, max deep in ms", *map(float, (lead, shallow, deep)))

    M = Q(30, 29)
    P = Q(".9285")
    g = Q("10.02")
    H = Q("10.96")
    J = 2 * H
    units = Q("1.5")
    motion = Q(5, 1450)
    # Twice 0.500 ms of timestamp uncertainty at the endpoints of each interval.
    assert units * (60 - 1) == Q("88.5")
    assert units * (Q("7.706") - 1) * (1 - motion) >= g
    assert (Q("8.634") + 1) * (1 + motion) < Q("9.67")

    # Large-range necessity and strict upper bound on the auxiliary slowness.
    assert M * M * (255**2 + J * J) < (255 + g) ** 2
    assert J * J * (M * M - P * P) < 10**2
    assert 0 < P < 1 and 1 - M * P > 0
    assert (1 - P * P) / (1 - M * P) < Q("3.5")
    assert M - 2 * P + M * P * P > 0 and M * P < 1
    alpha = Q(".54")
    assert P * P * (M * M - 1) < alpha**2 * (M * M - P * P)
    excess = Q("5.2")
    for i in range(16):
        lo = 1 + (M - 1) * i / 16
        hi = 1 + (M - 1) * (i + 1) / 16
        # sqrt(x) < sqrt(y) + excess
        x = (Q("3.5") * P) ** 2 / (lo * lo - P * P)
        y = alpha**2 / (hi * hi - 1)
        assert x - y - excess**2 < 0 or (x - y - excess**2) ** 2 < 4 * y * excess**2
    assert J * excess / (1 - alpha) < 248 < 255

    # Uniform lower bound on vertical slowness, upper bound on cost per vertical metre.
    assert 1 - P * P > Q(".371") ** 2
    for n in (Q(1), M):
        assert n**4 < Q("2.7") ** 2 * (n * n - P * P)
    assert Q("2.7") * (Q("20.76") + H) == Q("85.644") < Q("88.5") + g
    required = (g + 2 * (Q("17.74") - H) * Q(".371")) / units
    assert required > Q("10.03") > Q("9.67")
    print("Layered-water inequalities passed. Deep gap required in ms", float(required))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    certify(Path(__file__).with_name("gaps.tsv"))
