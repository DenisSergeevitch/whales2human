"""Independently verify T-3840's loss bounds and exercise shared-target ties."""

from decimal import Decimal, localcontext
import json
from pathlib import Path
import subprocess
import sys

SUMMARY_OBJECT = "218e65730903fcb768118c58b278e27d53d8472b"
GROUPS = {"2014-04-29": 2, "2015-03-31/04-01": 21}
EPSILON = Decimal("1e-12")


def close(actual, expected):
    assert abs(actual - expected) <= EPSILON, (actual, expected)


def check_public():
    source = json.loads(
        subprocess.check_output(["git", "cat-file", "blob", SUMMARY_OBJECT]),
        parse_float=Decimal,
    )
    actual = json.loads(
        subprocess.check_output(
            [sys.executable, "-I", str(Path(__file__).with_name("score.py"))]
        ),
        parse_float=Decimal,
    )
    assert actual["cases"] == GROUPS
    checks = 0
    for arm in ("H1", "H2", "H3"):
        rows = source["results"][arm]
        budget = rows["view_discrepancy"]["max_abs_prediction"]
        for view in ("source", "receiver"):
            for basis in ("equal", "pooled", *GROUPS):
                if basis in GROUPS:
                    weights = {basis: 1}
                elif basis == "equal":
                    weights = dict.fromkeys(GROUPS, 1)
                else:
                    weights = GROUPS
                total = sum(weights.values())
                model = sum(rows["folds"][g][view] * n for g, n in weights.items()) / total
                simple = sum(rows["folds"][g]["simple"] * n for g, n in weights.items()) / total
                cross = sum(
                    (rows["folds"][g][view] * rows["folds"][g]["simple"]).sqrt() * n
                    for g, n in weights.items()
                ) / total

                # Expand the squared norm of the difference using the inner product.
                gap = model - simple
                lower = gap / (2 * (model + simple + 2 * cross).sqrt())
                upper = gap / (2 * (model + simple - 2 * cross).sqrt())
                match = actual["bounds"][arm][view][basis]
                close(match["excess_mse"], gap)
                close(match["lower"], lower)
                close(match["upper"], upper)
                close(match["budget"], budget)
                if budget:
                    close(match["lower_to_budget"], lower / budget)
                else:
                    assert match["lower_to_budget"] is None
                expected = "below" if budget < lower else "above" if budget > upper else "unresolved"
                assert match["classification"] == expected, (arm, view, basis)
                checks += 1
    assert checks == 24
    return checks


def mse(forecast, target):
    return sum((p - y) ** 2 for p, y in zip(forecast, target)) / len(target)


def check_geometry():
    target = [Decimal(10), Decimal(10)]
    augmented = [Decimal(14), Decimal(10)]
    simpler_forecasts = ([12, 10], [8, 10], [10, 12])
    tied_radii = []
    for simple in simpler_forecasts:
        gap = mse(augmented, target) - mse(simple, target)
        difference = [p - q for p, q in zip(augmented, simple)]
        difference_energy = sum(d * d for d in difference)
        shift = [gap * len(target) * d / (2 * difference_energy) for d in difference]
        tied = [y + e for y, e in zip(target, shift)]
        close(mse(augmented, tied), mse(simple, tied))
        for direction, expected_sign in ((Decimal("0.99"), 1), (Decimal("1.01"), -1), (-1, 1)):
            revised = [y + direction * e for y, e in zip(target, shift)]
            assert expected_sign * (mse(augmented, revised) - mse(simple, revised)) > 0
        tied_radii.append(mse(target, tied).sqrt())

    augmented_error = mse(augmented, target).sqrt()
    simple_error = mse(simpler_forecasts[0], target).sqrt()
    parallel, antiparallel, orthogonal = tied_radii
    close(parallel, (augmented_error + simple_error) / 2)
    close(antiparallel, (augmented_error - simple_error) / 2)
    assert antiparallel < orthogonal < parallel


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 55
        count = check_public()
        check_geometry()
    print(f"CHECK PASS | 23 cases | 2 encounters | {count} bounds | 3 synthetic geometries")
