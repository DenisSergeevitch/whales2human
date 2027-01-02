#!/usr/bin/env python3
"""The public paired starts of W03 (#1258) under five screens for copies. Rules: plan.md.

  python3 -I experiments/paired-starts-copies/copies.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"

Pairs, dates, joint rule and Fisher p are those of w03-part5-date-split.py, which is run first. Standard library only."""

import contextlib
import io
import itertools
import pathlib
import random
import runpy
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import coda_pairs  # noqa: E402

BIG = "2015-03-02"
if len(sys.argv) != 3:
    sys.exit(__doc__)
printed = io.StringIO()
with contextlib.redirect_stdout(printed):
    old = runpy.run_path(str(ROOT / "experiments/w03-part5-date-split.py"))
if printed.getvalue() != (ROOT / "experiments/w03-part5-date-split-output.txt").read_text():
    sys.exit("the published program no longer prints the published output")
tag, date, close, joint, summary = (old[k] for k in ("tag", "date", "close", "joint", "summary"))
line = {id(r): i for i, r in enumerate(old["rows"], 2)}
same, leave = coda_pairs.other("dialogues"), coda_pairs.second("dialogues")


def lines(pair):
    return tuple(line[id(r)] for r in pair)


def clicks(r):
    return list(itertools.accumulate((old["gap"](r, k) for k in range(1, old["ncl"](r))), initial=old["to"](r)))


def by_list(pairs):
    kept = {}
    for p in sorted(pairs, key=lambda o: (tag(o[0]), o[0]["REC"], old["to"](o[0]))):
        a, b = (same.get(n, ()) for n in lines(p))
        if not any(frozenset((x, y)) in kept for x in a for y in b):
            kept[frozenset(lines(p))] = p
    return list(kept.values())


def copied(pair):
    """T-2524: at one delay all clicks of the shorter call but one, and at least four, have a partner within 2 ms"""
    x, y = map(clicks, pair)
    need = max(4, min(len(x), len(y)) - 1)
    return min(len(x), len(y)) >= 4 and any(
        sum(any(abs(u + b - a - w) <= 0.002 for u in x) for w in y) >= need for a in x for b in y
    )


def shared(pair):
    x, y = map(clicks, pair)
    return any(abs(u - w) <= 0.001 for u in x for w in y)


a = old["f2"]
b = old["kept"]
c = by_list(a)
c2 = [p for p in a if not set(lines(p)) & leave]
d = [p for p in c if not copied(p)]
e = [p for p in d if not shared(p)]
screens = [("A  nothing removed", a), ("B  published, 3 ms", b), ("C  list (main)", c), ("C2 list, stricter", c2), ("D  C, no copied rhythm", d), ("E  D, no shared click", e)]
groups = [
    ("development dates", lambda p: date(p) < old["DEV_BOUNDARY"]),
    ("development dates without " + BIG, lambda p: date(p) < old["DEV_BOUNDARY"] and date(p) != BIG),
    ("dates scored before", lambda p: date(p) >= old["DEV_BOUNDARY"]),
]
print("The published program gives the published output: yes\n")
for title, inside in groups:
    print(title)
    print(f"  {'screen':<24}{'pairs':>6}{'close joint':>13}{'far joint':>12}{'Fisher p':>10}")
    for name, pairs in screens:
        n, cj, cn, fj, fn, p = summary([q for q in pairs if inside(q)])
        print(f"  {name:<24}{n:>6}{f'{cj}/{cn}':>13}{f'{fj}/{fn}':>12}{p:>10.4f}")
    print()

print("Taken out, all dates: pairs (joint among them)")
print(f"  {'step':<24}{'close':>12}{'far':>12}")
for name, before, after in [("A to B", a, b), ("A to C", a, c), ("A to C2", a, c2), ("C to D", c, d), ("D to E", d, e)]:
    ids = set(map(id, after))
    out = [p for p in before if id(p) not in ids]
    cells = [f"{len(s)} ({sum(map(joint, s))})" for s in ([p for p in out if close(p)], [p for p in out if not close(p)])]
    print(f"  {name:<24}{cells[0]:>12}{cells[1]:>12}")
print("  C to D, lines (difference of the starts in ms, j = joint): " + ", ".join(
    f"{'/'.join(map(str, lines(p)))} ({1000 * abs(old['to'](p[1]) - old['to'](p[0])):.0f}{' j' if joint(p) else ''})"
    for p in c if copied(p)))

gone_b, gone_c = ({id(p) for p in a} - {id(p) for p in kept} for kept in (b, c))
print(f"  Taken out by B and C: {len(gone_b & gone_c)}, by B only: {len(gone_b - gone_c)}, by C only: {len(gone_c - gone_b)}")

print("\nAll dates together, added after a review")
for name, pairs in ("A", a), ("B", b), ("C", c):
    lag = {j: [abs(old["to"](p[1]) - old["to"](p[0])) for p in pairs if joint(p) == j] for j in (True, False)}
    auc = statistics.mean((x > y) + (x == y) / 2 for x in lag[True] for y in lag[False])
    near = [p for p in pairs if close(p)]
    early = sum(old["to"](p[1]) - old["to"](p[0]) < old["gap"](p[0], 1) for p in near)
    print(f"  {name}: AUC of the lag {auc:.3f}, close pairs that start before click two of the earlier call {early}/{len(near)} ({100 * early / len(near):.1f}%)")

print("\nMain screen C by date")
print(f"  {'date':<12}{'close joint':>12}{'far joint':>12}{'difference, points':>20}")
diff = {}
for day in sorted(set(map(date, a))):
    _, cj, cn, fj, fn, _ = summary([p for p in c if date(p) == day])
    if cn and fn:
        diff[day] = 100 * (cj / cn - fj / fn)
    print(f"  {day:<12}{f'{cj}/{cn}':>12}{f'{fj}/{fn}':>12}{f'{diff[day]:+.1f}' if day in diff else 'none':>20}")
print("\nMean of the dates, each counted once, and its range when one date is left out")
for title, inside in ("development dates", lambda x: x < old["DEV_BOUNDARY"]), ("dates scored before", lambda x: x >= old["DEV_BOUNDARY"]):
    v = {k: x for k, x in diff.items() if inside(k)}
    left = {k: statistics.mean(x for j, x in v.items() if j != k) for k in v}
    low, high = min(left, key=left.get), max(left, key=left.get)
    print(f"  {title}: {statistics.mean(v.values()):+.2f} points on {len(v)} dates, {left[low]:+.2f} (without {low}) to {left[high]:+.2f} (without {high})")

PAUSE, DRAWS = 60, 20000  # s without a call that ends an exchange, and draws
print("\nPairs of one exchange are not independent. Screen C with whole exchanges, or whole days, drawn again with replacement.")
print("Added after the review of #4038. Idea and first count by @sergey-nechaev, the days are ours. An exchange ends when nobody has called for 60 s.")
exchange, last, number = {}, {}, 0
for r in sorted(old["rows"], key=lambda r: (r["REC"], old["to"](r))):
    number += old["to"](r) - last.get(r["REC"], -PAUSE - 1) > PAUSE or r["REC"] not in last
    last[r["REC"]] = max(last.get(r["REC"], 0), old["end"](r))
    exchange[id(r)] = number


def excess(units):
    """Close minus farther joint share in points. No pairs count as a share of 0"""
    cj, cn, fj, fn = map(sum, zip(*units))
    return 100 * (cj / max(cn, 1) - fj / max(fn, 1))


print(f"  {'dates':<38}{'unit':<11}{'units':>6}{'with a close joint':>20}{'excess, points (95% range)':>30}{'draws at 0 or below':>21}")
for title, inside in groups:
    for unit, of in ("exchange", lambda p: exchange[id(p[0])]), ("day", date):
        parts = {}
        for p in filter(inside, c):
            part = parts.setdefault(of(p), [0] * 4)
            part[0 if close(p) else 2] += joint(p)
            part[1 if close(p) else 3] += 1
        units, rng = list(parts.values()), random.Random(4038)
        draws = sorted(excess(rng.choices(units, k=len(units))) for _ in range(DRAWS))
        span = f"{excess(units):+.1f} ({draws[DRAWS // 40]:+.1f} to {draws[-DRAWS // 40 - 1]:+.1f})"
        print(f"  {title:<38}{unit:<11}{len(units):>6}{sum(u[0] > 0 for u in units):>20}{span:>30}{sum(x <= 0 for x in draws) / DRAWS:>21.1%}")
