"""A predeclared test on existing dates, after the all-label feasibility exercise."""

import itertools
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assess
import bounds
import monotone
import upper_set


def rates(rows, corners):
    def accept(q):
        return q["margin"] > assess.EPS and any(
            q["best"] >= s and q["margin"] >= m for s, m in corners
        )

    pos = [(r, w) for r, w in bounds.wt(rows) if accept(r)]
    z = bounds.statistics(pos)
    raw = [sum(r["part"] == k for r, _ in pos) for k in bounds.FIELDS]
    return tuple(z[k] for k in bounds.FIELDS), raw


def learn(grid):
    s, m, c, b, f = grid.rectangle()
    yield "rectangle", (c, b, f), [(s, m)] if c > 0 else [], "na", "na"
    win = (0, 0, 0, 0, 0, 0)
    selected = ((0, 0, 0), [], "none", "none")
    for i, j in itertools.product(range(33), (0, 1, 2, 4, 8, 16)):
        pf, pb = F(i, 4), F(j, 2)
        (c, b, f), verts = grid.optimize(pf, pb)
        if b * 20 > grid.den or f * 10 > grid.den:
            continue
        key = (c, -f, -b, -len(verts), -pf, -pb)
        if key > win:
            win = key
            selected = ((c, b, f), verts, pf, pb)
    yield "step", *selected


def run(d):
    rows = bounds.read(d)
    days = sorted({r["day"] for r in rows})
    training = []
    rules = []
    results = []
    for day in days:
        train = [r for r in rows if r["day"] != day]
        grid = upper_set.Grid(monotone.lamps(train))
        for method, mass, verts, pf, pb in learn(grid):
            z, _ = rates(train, verts)
            assert all(t * grid.den == v for t, v in zip(z, mass, strict=True))
            assert z[1] <= F(1, 20) and z[2] <= F(1, 10)
            training.append(
                {
                    "hold": day,
                    "rule": method,
                    "pf": str(pf),
                    "pb": str(pb),
                    "corners": len(verts),
                    "correct": z[0],
                    "bad": z[1],
                    "false": z[2],
                }
            )
            rules.extend(
                {"hold": day, "rule": method, "score": s, "margin": m} for s, m in verts
            )
    assess.dump(d / "learned.tsv", rules)
    assess.dump(d / "training.tsv", training)
    # Regroup the already fitted thresholds to evaluate every held day.
    for model in ("rectangle", "step"):
        daily = []
        for day in days:
            target = [r for r in rows if r["day"] == day]
            verts = [
                (r["score"], r["margin"])
                for r in rules
                if r["hold"] == day and r["rule"] == model
            ]
            quality, raw = rates(target, verts)
            daily.append((day, quality, raw, len(target) // 2))
        for label in ["all", *days, *["-" + q for q in days]]:
            selected = [
                (z, n, t)
                for q, z, n, t in daily
                if (
                    q == label
                    or label == "all"
                    or (label.startswith("-") and q != label[1:])
                )
            ]
            new = {
                "part": label,
                "rule": model,
                "opportunities": sum(v[2] for v in selected),
            }
            for i, stat in enumerate(bounds.FIELDS):
                new[stat] = sum(v[0][i] for v in selected) / len(selected)
                new[stat + "_n"] = sum(v[1][i] for v in selected)
            results.append(new)
    assess.dump(d / "held.tsv", results)
    for r in results:
        if r["part"] == "all":
            print(
                r["rule"],
                *[
                    f"{k} {float(r[k]):.8f} ({r[k + '_n']}/{r['opportunities']})"
                    for k in bounds.FIELDS
                ],
            )
            print(
                "Passed three requirements",
                r["correct"] >= F(1, 2)
                and r["bad"] <= F(1, 20)
                and r["false"] <= F(1, 10),
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
