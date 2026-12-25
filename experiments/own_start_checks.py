"""T02 #1341. Post hoc sensitivity checks for the immediate window."""

from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_start as study  # noqa: E402


def role_check(rows, groups, label):
    """Condition on future onset for this diagnostic of specificity only."""
    sole = []
    both = neither = 0
    for r in rows:
        other = any(a.role == 0 and r.t <= a.at < r.t + study.H for a in groups[r.rec])
        if other != bool(r.near):
            sole.append(r)
        elif r.rec[:5] in study.LATE:
            both += int(other)
            neither += int(not other)
    print(label, "later both, neither", both, neither)
    study.evaluate(label, sole, "near")


def main(root, other):
    mats, tables = study.inputs(root, other)
    groups = study.labels(tables, "S19A")

    def full(data):
        return [r for r in data if r.status == "full"]

    def compare(label, rows):
        study.evaluate(label, rows, "near")

    issued = study.sample("original", groups, mats)
    rows = full(issued)
    role_check(rows, groups, "role")
    compare("edge", issued)
    compare("prior", [r for r in rows if r.state[0]])
    compare("clear2", [r for r in rows if r.state[2] > 2])
    compare("quiet", [r for r in rows if r.state[6] > 1])
    compare("stride", [r for r in rows if r.t % study.T == 0])
    compare(
        "nonfocal",
        [
            replace(
                r, near=int(any(a.role == 0 and r.t <= a.at < r.t + study.H for a in groups[r.rec]))
            )
            for r in rows
        ],
    )
    for bit, label in enumerate(("acceleration", "magnetic")):
        compare(
            label,
            [
                replace(
                    r, movement=tuple(x if i % 2 == bit else 0.0 for i, x in enumerate(r.movement))
                )
                for r in rows
            ],
        )
    id_by_tag = defaultdict(set)
    for r in tables["S19A"]:
        if r["Focal"] and float(r["Focal"]) == 1:
            id_by_tag[r["Tag"]].add(r["IDN"])
    known = {tag: next(iter(v)) for tag, v in id_by_tag.items() if len(v) == 1 and "9999" not in v}
    previous = {v for tag, v in known.items() if tag[:5] not in study.LATE}
    fresh = {tag for tag, v in known.items() if tag[:5] in study.LATE and v not in previous}
    print("new focal tags", sorted(fresh))
    independent = [r for r in rows if r.rec[:5] not in study.LATE or r.rec[:6] in fresh]
    compare("distinct", independent)
    study.evaluate("distinct-lead", independent, "ahead")
    for tenths in (1, 2, 5, 10):
        label = f"delay{tenths}"
        moved = full(study.sample(label, groups, mats, delay=tenths * study.T // 10))
        a = {(r.rec, r.t) for r in rows if r.rec[:5] in study.LATE}
        b = {(r.rec, r.t) for r in moved if r.rec[:5] in study.LATE}
        print(label, "later membership changes", len(a ^ b))
        compare(label, moved)
        if tenths == 2:
            role_check(moved, groups, "role-guard")
    compare("phase", full(study.sample("phase", groups, mats, phase=study.T // 4)))
    if other:
        for name in ("S01", "S81A"):
            compare(name, full(study.sample(name, study.labels(tables, name), mats)))


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--other" in sys.argv[2:])
