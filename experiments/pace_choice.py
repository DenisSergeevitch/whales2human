"""T-308. Compare two recipient rhythms at the second click."""
import runpy
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

parent = runpy.run_path(str(Path(__file__).with_name("third_click.py")))


def choose(opening, previous, cue):
    return min((opening, previous), key=lambda gap: abs(gap - cue))


def report(label, blocks):
    scores = [[mean(column)/1000 for column in zip(*rows)] for rows in blocks if rows]
    print(label, sum(map(len, blocks)), *(round(mean(c), 4) for c in zip(*scores)))


def main(path):
    forecasts = parent["predict"](parent["opportunities"](parent["read"](path)))
    groups = defaultdict(list)
    for f in forecasts:
        q = f.case
        groups[q.b.rec, q.a.role, q.b.role].append(f)

    days, clear = defaultdict(list), defaultdict(list)
    print("day,p,a,b,opening,previous,cue,actual,choice,open_err,prev_err,context_err,choice_err,shift_err,best_err,clear")
    for group in groups.values():
        for f in group:
            q = f.case
            opening, actual = q.b.gaps[:2]
            previous, cue = q.p.gaps[1], q.a.gaps[1]
            choice = choose(opening, previous, cue)
            # Each other cue reaches this target once over all nonzero shifts.
            shifted = [abs(choose(opening, previous, g.case.a.gaps[1]) - actual)
                       for g in group if g is not f]
            errors = [abs(x - actual) for x in (opening, previous, f.base, choice)]
            errors.extend([mean(shifted or [errors[3]]), min(errors[:2])])
            days[q.day].append(errors)
            if q.clear():
                clear[q.day].append(errors)
            print(q.day, q.p.row, q.a.row, q.b.row, opening, previous, cue, actual,
                  choice, *errors, int(q.clear()), sep=",")
    print("groups", len(groups), "singletons", sum(len(g) == 1 for g in groups.values()))
    print("sample N opening previous context choice shifted hindsight (ms)")
    for day, rows in days.items():
        report(day, [rows])
    report("all", days.values())
    report("clear", clear.values())
    for day in days:
        report("omit-"+day, [rows for d, rows in days.items() if d != day])


if __name__ == "__main__":
    assert choose(100, 200, 150) == 100 and choose(100, 200, 151) == 200
    main(Path(sys.argv[1]))
