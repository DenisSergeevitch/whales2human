"""Can cue reassignment reach the planned error reduction on a fixed sample?"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import choice
import third_click
import weights


def group_rows(rows):
    groups = {}
    for f in rows:
        q = f.case
        key = (q.day, q.b.rec, q.a.role, q.b.role)
        groups.setdefault(key, []).append(f)
    return groups


def transfer(root, train):
    import third_click_transfer as other
    import timing_labels

    selected, _ = other.inputs(root)
    cases = []
    for _, recs in groupby(sorted(selected.values(), key=lambda g: g[0].date),
                           lambda g: g[0].date):
        cases.extend(third_click.opportunities({group[0].rec: group for group in recs}))
    rows = third_click.predict(cases, train)
    print("transfer counts", dict(Counter(f.case.day for f in rows)))
    print("S05 rows, inclusive, strict, targets, changed at B2",
          *timing_labels.check(root / "S05/Haifa_annotations.csv", rows))
    return rows


def choice_digest(groups):
    """Match #308 without needing to run an unmerged PR to use this program."""
    lines = []
    for group in groups.values():
        for f in group:
            q = f.case
            opening, target = q.b.gaps[:2]
            previous, cue = q.p.gaps[1], q.a.gaps[1]
            fields = (q.day, q.p.row, q.a.row, q.b.row, opening, previous, cue, target,
                      choice.choose(opening, previous, cue), abs(f.base - target), int(q.clear()))
            lines.append(",".join(map(str, fields)) + "\n")
    if len(set(lines)) != len(lines):
        raise ValueError("repeated development row")
    return sha256("".join(sorted(lines)).encode("ascii")).hexdigest()


def development_checks(groups, details):
    print("#308 projection SHA-256", choice_digest(groups))
    choice.summarize(groups, details=details)
    choice.supply(groups)
    choice.summarize(groups, clear=True)
    reduced = {key: [f for f in g if f.case.clear()] for key, g in groups.items()}
    print("clear targets and clear donors")
    choice.summarize({k: g for k, g in reduced.items() if g})
    for radius in (0, 500):
        gains = choice.target_stress(groups, radius)
        print("radius us", radius, "best gains vs context by date",
              *(f"{float(v):+.6f}" for v in gains.values()),
              "wins", sum(v > 0 for v in gains.values()), "average", f"{float(mean(gains.values())):+.6f}")
    if details:
        print("day P A B opening previous cue target context selected assigned_A",
              "shift_err assigned_err reuse_err free_err")
        for group in groups.values():
            _, chosen = choice.assignment(choice.matrix(group))
            for f, j, row in zip(group, chosen, choice.alternatives(group)):
                q = f.case
                print(q.day, q.p.row, q.a.row, q.b.row, q.b.gaps[0], q.p.gaps[1],
                      q.a.gaps[1], q.b.gaps[1], f.base,
                      choice.choose(q.b.gaps[0], q.p.gaps[1], q.a.gaps[1]),
                      group[j].case.a.row, *row[5:])


def run(args):
    train = third_click.opportunities(third_click.read(args.data / "S01/sperm-whale-dialogues.csv"))
    rows = third_click.predict(train)
    if len(rows) != 509:
        raise ValueError("check #88 development selection")
    groups = group_rows(rows)
    print("development, 7 dates")
    base, best, w = weights.evaluate(groups)
    if args.lean:
        import proof_inputs
        if args.lean.resolve().is_relative_to(HERE.parents[1]):
            raise ValueError("keep local proof inputs outside the checkout")
        args.lean.mkdir(parents=True, exist_ok=True)
        if any(args.lean.iterdir()):
            raise ValueError("choose an empty directory for generated proof inputs")
        proof_inputs.emit(args.lean, "Development",
                          proof_inputs.continuous(groups, "Development", base-best))
        proof_inputs.emit(args.lean, "Discrete", proof_inputs.discrete(groups))
    for day in sorted({key[0] for key in groups}):
        keep = {k: v for k, v in groups.items() if k[0] != day}
        reduced = weights.prepare(keep, "original")
        minimum = min(weights.optimize(weights.prepare(keep, "any"), 0, None),
                      weights.optimize(weights.prepare(keep, "negative"), None, 0))
        print("omit", day, "#88 best signed gain ms",
              f"{float(weights.loss(reduced, 0)-minimum[0]):+.6f}")
    development_checks(groups, args.details)
    if args.transfer:
        rows = transfer(args.data, train)
        if len(rows) != 750:
            raise ValueError("check #88 original transfer selection")
        for title, subset in (("original table, annotation diagnostic only", rows),
                              ("without S05, below four-date support",
                               [f for f in rows if f.case.day != "2023-07-08"])):
            print(title)
            panel = group_rows(subset)
            base, best, _ = weights.evaluate(panel)
            if args.lean:
                name = "Stress" if len(subset) == 750 else "Retained"
                proof_inputs.emit(args.lean, name, proof_inputs.continuous(panel, name, base-best))
            actual = weights.loss(weights.prepare(panel, "original"), w)
            print("development weight, original order, gain ms", f"{float(base-actual):+.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--transfer", action="store_true", help="also run #88's four-date table")
    parser.add_argument("--details", action="store_true", help="print development rows locally")
    parser.add_argument("--lean", type=Path, help="write local proof inputs to a fresh directory")
    run(parser.parse_args())
