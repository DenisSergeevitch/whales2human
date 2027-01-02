"""Recheck nominal forecasts with the label crosswalk from #4319."""

import runpy
import sys
from fractions import Fraction as Q
from pathlib import Path

here = Path(__file__).resolve().parent
score = runpy.run_path(str(here / "score.py"))
audit = runpy.run_path(str(here.parent / "pass-levels/score.py"))


def sensitivity(path):
    data = score["parent"]["load"](path)
    labels, _ = audit["panels"](audit["inputs"](path), 0)
    matched = {}
    for group, tags in score["PAIRS"].items():
        cases, _, _ = score["panel"](data, group)
        for c in cases:
            donor = next(k for k in tags if k != c.tag)
            key = (f"{group[:3]}/{c.pas}", donor[-4:], c.slot)
            assert labels[key].mark == c.mark and key not in matched
            matched[key] = c
    assert len(matched) == 126 and matched.keys() == labels.keys()
    conflicts = sorted(k for k, z in labels.items() if z.mark != z.listed)
    affected = sorted(k for k, z in labels.items() if z.conflict)
    assert conflicts == [("244/1", "244a", 5), ("244/2", "244a", 6)]
    assert len(affected) == 7 and all(k[0].startswith("244/") for k in affected)
    print("changed cues (pass, donor, slot)", conflicts)
    print("affected histories", affected)
    compare = score["comparisons"]

    def show(tests):
        return score["ranges"](score["wins"](tests))

    fixed = compare([c for k, c in matched.items() if k[0].startswith("241/")])
    second = [(c, labels[k]) for k, c in matched.items() if k[0].startswith("244/")]
    for name, rows in [
        ("original", [c for c, z in second]),
        ("listed", [c._replace(mark=z.listed) for c, z in second]),
        ("exclude", [c for c, z in second if not z.conflict]),
    ]:
        tests = compare(rows)
        print(name, "244-245 eligible, marked", len(rows), sum(c.mark for c in rows))
        curves = [tests[0][0]] + [r for _, r in tests]
        print(
            "MAE at 0.1 (m)",
            *[
                f"{n}={float(score['loss'](v, Q(1, 10))):.6f}"
                for n, v in zip(score["NAMES"], curves)
            ],
        )
        print("beats repeat", show(tests[:1]), "beats always-brake", show(tests[3:4]))
        print("beats all", show(tests), "both encounters", show(fixed + tests))


if __name__ == "__main__":
    sensitivity(Path(sys.argv[1]))
