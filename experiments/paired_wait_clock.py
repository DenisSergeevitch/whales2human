"""Cross the training-only perturbation with candidate April pressure clocks."""
from math import fsum
from pathlib import Path
import json
import runpy
import sys

base = runpy.run_path(str(Path(__file__).with_name("paired_wait.py")))
A, B = "sw091a", "sw091b"
CS = 10**7


def shift(row, known, levels, delta):
    call = known[row.origin]
    b = call.tag
    assert b in (A, B)
    a = B if b == A else A
    t = call.marks[-1] + row.h * base["Q"]
    values = []
    for tag in (b, a):
        stamp = t + base["OFFSETS"][tag] + delta[tag]*CS
        values.extend(base["motion"](levels[tag], stamp))
    return row._replace(x=row.x[:4] + tuple(values) + row.x[8:])


def fits(days, affected):
    scores = {}
    for d, test in days.items():
        train = [r for day, rows in days.items() if day != d for r in rows]
        mass = [1 if r.origin in affected else 2 for r in train]
        models = [base["fit"](train, w, mass=mass) for w in (6, 9)]
        assert max(m[2] for m in models) < 1e-8
        n = len({r.origin for r in test})
        values = [fsum(v)/n for v in zip(*base["predict"](test, models), strict=True)]
        scores[d] = dict(zip(base["FIELDS"], values, strict=True))
    mean = {k:fsum(s[k] for s in scores.values())/len(days) for k in base["FIELDS"]}
    return dict(mean=mean, days=scores)


def run(root, mode):
    calls = base["annotations"](root)
    known = {c.line:c for group in calls.values() for c in group}
    days, halves = {}, set()
    for day, a, b, _ in base["PAIRS"]:
        pressure = {t:base["pressure"](root, t) for t in (a, b)}
        rows, side, _ = base["panel"](calls[a], calls[b], pressure)
        days[day] = rows
        halves.update(side)
        if (a, b) == (A, B):
            levels, april = pressure, day
    assert len(halves) == 78
    assert sum(map(len, days.values())) == 4844
    reference = days[april]
    if mode == "omit":
        del days[april]
        left = fits(days, set())
        right = fits(days, halves)
        assert abs(left["mean"]["cross"] + .110228) < 5e-7
        yield dict(unit=left, half=right)
        return
    gap = 1123 if mode == "alternate" else 1127
    samples = (0, 281, 563, 845, 1127) if mode == "check" else range(gap+1)
    # All lookbacks on 091a follow the break reported in the revised #429.
    assert min(known[r.origin].marks[-1] + r.h * base["Q"] for r in reference) > 6437 * base["S"]
    for x in [None, *samples]:
        delta = {A:0, B:0} if x is None else {A:x, B:x-gap}
        days[april] = [shift(row, known, levels, delta) for row in reference]
        if x is None:
            assert days[april] == reference
        left = fits(days, set())
        right = fits(days, halves)
        change = {d:right["days"][d]["cross"] - left["days"][d]["cross"] for d in days}
        if x is None:
            assert abs(left["mean"]["cross"] - .000322846) < 1e-9
            assert abs(right["mean"]["cross"] + .007849342) < 1e-9
        yield dict(a_cs=delta[A], b_cs=delta[B], unit=left, half=right, change=change)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3 or sys.argv[2] not in ("check", "grid", "alternate", "omit"):
        raise SystemExit("Require assertions and DATA check|grid|alternate|omit")
    for result in run(Path(sys.argv[1]), sys.argv[2]):
        print(json.dumps(result, allow_nan=False), flush=True)
