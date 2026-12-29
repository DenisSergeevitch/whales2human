"""Recount the reported intervals without audio or site coordinates, using rational arithmetic."""

import argparse
import csv
from fractions import Fraction as F
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import sine, angle

HERE = Path(__file__).resolve().parent
COLS = ["case", "view", "station", "gap_ticks", "aperture_mdeg", "to_A_mdeg", "to_B_mdeg"]


def regenerate(run):
    data = json.loads((run / "fits/main.json").read_text())
    rows = []
    for r in data:
        if r["group"] != "close":
            continue
        for name in ("rays", "second"):
            for i in range(2):
                u, v = r[name][2 * i : 2 * i + 2]
                axis = ((-1.0) ** i, 0.0, 0.0)
                a, b, c = [
                    round(1000 * t) for t in (angle(u, v), angle(axis, u), angle(axis, v))
                ]
                rows.append(
                    dict(
                        zip(
                            COLS,
                            [
                                r["index"],
                                name,
                                (384, 705)[i],
                                round(16000 * r["gap"][i]),
                                a,
                                b,
                                c,
                            ],
                            strict=True,
                        )
                    )
                )
    with (run / "angles.csv").open("x") as out:
        w = csv.DictWriter(out, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def bound(rows, heading=15, late=0):
    # +2 millidegrees outward covers rounding to the nearest millidegree.
    slack = []
    for view in ("rays", "second"):
        a, b = sorted([r for r in rows if r["view"] == view], key=lambda r: r["station"])
        assert (a["station"], b["station"]) == (384, 705)
        for direction, target in [(1, "to_B_mdeg"), (-1, "to_A_mdeg")]:
            letters = [r[target] for r in (a, b)]
            low = [max(0, i - 1000 * heading - 2) for i in letters]
            high = [min(180000, i + 1000 * heading + 2) for i in letters]
            v = min(90000, sum(high), 180000 - sum(low))
            if v <= 0:
                return None
            radius = 250 / sine(v)[1]
            attempts = []
            for i, r in enumerate((a, b)):
                j = 1 - i
                lower = radius * sine(min(low[j], 180000 - high[j]))[0]
                k = 2 * sine(max(0, (r["aperture_mdeg"] - 10002) // 2))[0] ** 2
                dt = direction * F(r["gap_ticks"], 16000) + F(19 + late, 1000)
                attempts.append(k * lower - max(1450 * dt, 1550 * dt) - F(203, 10))
            slack.append(max(attempts))
    return math.floor(15 + min(slack) * 1000 / 1570) if min(slack) > 0 else None


def check(path, heading=15, late=0):
    with path.open() as f:
        data = [
            {k: int(v) if k != "view" else v for k, v in r.items()} for r in csv.DictReader(f)
        ]
    assert len(data) == 32
    groups = {k: [r for r in data if r["case"] == k] for k in sorted({v["case"] for v in data})}
    assert all(len(g) == 4 for g in groups.values())
    return {
        i: bound(g, heading, late)
        for i, g in groups.items()
        if min(r["gap_ticks"] for r in g) > 64
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--angle",
        type=int,
        choices=[10, 15, 20, 25],
        default=15,
        help="Degrees of total line error",
    )
    cli.add_argument(
        "--late",
        type=int,
        choices=[0, 10, 25, 50, 75],
        default=0,
        help="Extra signal lateness in ms",
    )
    args = cli.parse_args()
    result = check(HERE / "angles.csv", args.angle, args.late)
    for i, value in result.items():
        print(
            "Case",
            i,
            ("lower bound " + str(value) + " ms") if value is not None else "no exclusion",
        )
    if (args.angle, args.late) == (15, 0):
        assert result == {1: None, 3: 24, 9: 73, 18: 61, 24: None}
