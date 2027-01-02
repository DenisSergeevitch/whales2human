"""T-3921. Run from a directory containing the two released peak tables."""
from collections import Counter
import csv
from datetime import date, timedelta
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import exact, positive
from compare import (change, clean_pairs, draws, heterogeneous, interval, opposite,
                     point, single, sweep, thinning, total)
from sample import RULES, files


def counts(x):
    return (int(x[:12].sum()), int(x[12:].sum()))


def inspect(f, old, fixed, new, info):
    shared = old.keys() & new.keys()
    lost, gained = old.keys() - shared, new.keys() - shared
    if lost or gained:
        info["files changed"] += 1
        info["starts changed"] += len(f.starts)
    for name, centres, scores in (("same before", shared, old), ("same after", shared, new),
                                   ("lost before", lost, old), ("lost fixed", lost, fixed),
                                   ("gained after", gained, new)):
        n, b, a = total({c: scores[c] for c in centres})
        info[name + " N"] += n
        info[name + " D"] += a-b
    for c in old:
        assert (fixed[c] <= old[c]).all()
        d, e = change(old[c]), change(fixed[c])
        info["any loss"] += int(np.any(fixed[c] != old[c], axis=1).sum())
        info["changed D"] += int((d != e).sum())
        info["to zero"] += int(((d != 0) & (e == 0)).sum())
        info["from zero"] += int(((d == 0) & (e != 0)).sum())
    info["opposite fixed"] += len(opposite(old, fixed))
    info["opposite shared"] += len(opposite(old, new))


def grid_cases(f, scores, at_t, tag, lines):
    cases = set(opposite(scores, at_t))
    if f.stamp == "20220901T100110Z":
        cases.add((-122, 0))
    for c, j in sorted(cases):
        before = counts(scores[c][j]) if c in scores else None
        after = counts(at_t[c][j]) if c in at_t else None
        lines.append(f"{f.stamp} {f.starts[j]} {c} {tag} {before} {after}")


def trace(f, lines):
    """Follow the known pair, an outside change and the shortest reversal."""
    if f.stamp == "20220901T100110Z":
        for tick in (3922594, 3922724):
            keep = f.all.copy()
            keep[f.tick == tick] = False
            assert (~keep).sum() == 1
            grid, aligned = [counts(f.score(keep, None, a)[-122][0]) for a in (False, True)]
            lines.append(f"{f.stamp} -122 first start, delete {tick} alone, {grid} {aligned}")
    if f.stamp == "20240621T232124Z":
        lines.append(f"{f.stamp} outside D example, scored seconds {f.edges[:, [0,-1]].tolist()}")
    if f.stamp == "20240812T130124Z":
        c = -179
        p = f.index[c+180]
        for b in (160, 215):
            j = p[(f.t[p] >= b) & (f.t[p] < b+5)]
            lines.append(f"{f.stamp} {c} {b}s ticks {f.tick[j].tolist()} "
                         f"tenths of dB {[f.level[i] for i in j]}")
        for rule in RULES:
            keep = f.merge(rule=rule)
            lines.append(f"{f.stamp} {c} {rule} first start {counts(f.score(keep)[c][0])}")


def scan_cases(f, old, cube, lines):
    for r, rule in enumerate(RULES):
        cuts = np.flatnonzero(cube[r, :, 5]) + 128
        for run in np.split(cuts, np.flatnonzero(np.diff(cuts) > 1) + 1):
            if not len(run):
                continue
            for cut in run:
                scores = f.score(f.merge(int(cut), rule))
                cases = [(c, j, counts(old[c][j]), counts(scores[c][j]))
                         for c, j in opposite(old, scores)]
                if cut == run[0]:
                    first = cases
                assert cases == first
            lines.append(f"{f.stamp} {rule} cuts {run[0]}..{run[-1]} {first}")


def table(path, ids, scores, bound, n_starts):
    with path.open("w", encoding="ascii", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow("date,files,starts,printed_N,printed_D,strict_N,strict_D,"
                     "fixed_D,reselected_N,reselected_D,min_fixed_D,max_fixed_D".split(","))
        for day in sorted(set(ids)):
            take = ids == day
            values = []
            for tag in ("printed", "strict", "fixed", "reselected"):
                n, b, a = scores[tag][take].sum(0)
                if tag != "fixed":
                    values.append(n)
                values.append(a-b)
            out.writerow([day, take.sum(), n_starts[take].sum(), *values, *bound[take].sum(0)])


def paired(week, before, after):
    """Reweight whole weeks identically, keeping each roster's denominator."""
    u = np.unique(week[before[:, 0] > 0])
    assert np.array_equal(u, np.unique(week[after[:, 0] > 0]))
    weights = np.vstack((np.ones(len(u), int), draws(len(u))))

    def series(data):
        weeks = np.array([data[week == w].sum(0) for w in u])
        n, b, a = (weights @ weeks).T
        return 100 * (a-b) / (12*n)

    diff = series(after) - series(before)
    return diff[0], *np.percentile(diff[1:], [2.5, 97.5])


def report(week, ids, starts, scores, bound, expected, clean, scan):
    printed = scores["printed"]
    big = int(np.bincount(week, weights=printed[:, 0]).argmax())
    print("Largest printed week begins", date(1970, 1, 1) + timedelta(days=7*big),
          "pairs", printed[week == big, 0].sum())
    print("set, run, files with pairs, dates, starts with pairs, N, before, after, weeks,"
          " pp, low, high, inside with support")
    for tag, take in (("pooled", week >= 0), ("2022", ids < "2023"),
                      ("2024", ids >= "2024"), ("omit-largest", week != big)):
        for name, data in scores.items():
            if tag != "pooled" and name not in ("printed", "strict", "fixed", "reselected"):
                continue
            use = take & (data[:, 0] > 0)
            n, b, a, k, avg, lo, hi, small = point(week[take], data[take])
            print(tag, name, use.sum(), len(set(ids[use])), starts[use].sum(), n, b, a, k,
                  f"{avg:+.6f} {lo:+.6f} {hi:+.6f}", small)
    delta = paired(week, scores["strict"], scores["reselected"])
    print("Paired change from strict to reselected, pp and week interval",
          *(f"{v:+.6f}" for v in delta))
    n, before, after = scores["strict"].T
    observed = before + after - scores["fixed"][:, 1:].sum(1)
    x = interval(week, observed - expected, n)
    print("Losses observed, matched expectation, difference per pair and week interval",
          observed.sum(), f"{expected.sum():.6f}", *(f"{v:+.6f}" for v in x[1:]))
    print("Bin pairs outside printed bouts plus 0.5 s, strict before/after, fixed before/after",
          *clean.sum(0))
    for d, tag in zip(bound.T, ("min", "max")):
        k, avg, lo, hi = interval(week, d, 12*n)
        print("Frozen", tag, "D weeks pp low high", d.sum(), k,
              *(f"{100*v:+.6f}" for v in (avg, lo, hi)))

    print("Reselection scan. rule, passing cuts, N range, pp range, outer interval,"
          " max opposite, at 400 ticks (deleted, same, opposite, pp, low, high)")
    for r, rule in enumerate(RULES):
        data = scan[:, r]
        values = np.array([point(week, data[:, j, :3]) for j in range(273)])
        n, _, _, _, avg, lo, hi, passed = values.T
        print(rule, int(passed.sum()), int(n.min()), int(n.max()),
              *(f"{v:+.6f}" for v in (avg.min(), avg.max(), lo.min(), hi.max())),
              data[:, :, 5].sum(0).max(), *data[:, -1, 3:].sum(0),
              *(f"{v:+.6f}" for v in values[-1, 4:7]))
    print("Post hoc file-specific enclosure. N, D, weeks, pp, interval",
          *heterogeneous(week, scan))


def main(folder, dates):
    tally, info, one, cert = Counter(), Counter(), Counter(), Counter()
    examples, grid, flips, witnesses, menus = {}, [], [], [], []
    ids, weeks, starts, scans, expected, clean, bounds = [], [], [], [], [], [], []
    details = []
    ledger = np.zeros((4, 5))
    scores = {name: [] for name in ("printed", "strict", "fixed", "reselected",
                                     "strict-at-t", "fixed-at-t", "merged-at-t",
                                     "inside-only", "outside-only")}
    for f in files(folder, tally):
        ids.append(f.day)
        weeks.append(f.week)
        starts.append(len(f.starts))
        old = f.score(f.all)
        keep = f.merge()
        fixed = f.score(keep, old)
        new = f.score(keep)
        aligned = f.score(f.all, old, True)
        held_at_t = f.score(keep, old, True)
        shifted = f.score(keep, new, True)
        inside = ((f.t[:, None] >= f.edges[:, 0]) & (f.t[:, None] < f.edges[:, -1])).any(1)
        # Post hoc. Apply the original deletion list on just one side of this partition.
        inner, outer = f.score(keep | ~inside), f.score(keep | inside)
        runs = (f.printed, old, fixed, new, aligned, held_at_t, shifted, inner, outer)
        for tag, score in zip(scores, runs, strict=True):
            scores[tag].append(total(score))
        tally["links"] += sum(len(js) for _, js in f.graph)
        tally["removed"] += int((~keep).sum())
        tally["outside removed"] += int((~keep & ~inside).sum())
        tally["outside changed files"] += old.keys() != outer.keys()
        tally["inside changed files"] += old.keys() != inner.keys()
        inspect(f, old, fixed, new, info)
        trace(f, details)
        info["aligned strict"] += len(opposite(old, aligned))
        info["aligned fixed"] += len(opposite(fixed, held_at_t))
        info["aligned merged"] += len(opposite(new, shifted))
        grid_cases(f, old, aligned, "strict", grid)
        grid_cases(f, new, shifted, "merged", grid)
        expected.append(thinning(f, old, keep, ledger))
        clean.append(clean_pairs(f, old, fixed))
        states = exact(f, old, cert, witnesses)
        menus.append((f.stamp, states))
        _, b, a = total(old)
        bounds.append((a-b + min(states), a-b + max(states)))
        _, bb, aa = total(fixed)
        assert aa-bb-(a-b) in states
        single(f, old, ~inside, one, examples)
        cube = sweep(f, old)
        assert (cube[:, 0, :3] == total(old)).all()
        assert tuple(cube[0, -1, :3]) == total(new)
        scan_cases(f, old, cube, flips)
        scans.append(cube)
    scores = {key: np.array(v) for key, v in scores.items()}
    assert (len(ids), len(set(ids)), sum(starts)) == (470, 182, 512)
    assert tuple(scores["printed"].sum(0)) == (1047, 3399, 3274)
    assert tuple(scores["strict"].sum(0)) == (1038, 3364, 3229)
    print("Eligible files, dates, starts, weeks", len(ids), len(set(ids)), sum(starts), len(set(weeks)))
    for name, data in (("Screen", tally), ("Centres", info), ("Fixed", cert)):
        print(name, dict(sorted(data.items())))
    report(np.array(weeks), np.array(ids), np.array(starts), scores, np.array(bounds),
           np.array(expected), np.array(clean), np.array(scans))
    table(dates, np.array(ids), scores, np.array(bounds), np.array(starts))
    n0, b0, a0 = scores["strict"].sum(0)
    print("Peaks before thinning, nonempty bin uses, deleted rows and expected,"
          " lost active uses and expected")
    for key, (uses, removed, average, loss, chance) in zip(("1", "2", "3+"), ledger[1:]):
        print(key, int(uses), int(removed), f"{average:.3f}", int(loss), f"{chance:.3f}")
    assert abs(ledger[:, 4].sum()-sum(expected)) < 1e-8
    print("First positive D witness from strict", positive(int(a0-b0), menus))
    print("Frozen reversals. UTC, begin centiseconds, centre, strict, min, max,"
          " attained, minimum cost, after reselection, removed ticks")
    for row in witnesses:
        print(*row)
    print("Scan reversals. UTC, rule, exclusive cuts, (centre, zero-based start, old, new)")
    print(*flips, sep="\n")
    print("Single removals. Count and first example. UTC, deleted/other tick, old/new centres,"
          " old/new (N,D). Zero strict reversals at an identical centre.")
    for key in sorted(one):
        print(key, one[key], *examples[key])
    print("Anchor reversals plus the known September example. UTC, begin centiseconds,"
          " centre, run, grid and aligned (before,after)")
    print(*grid, sep="\n")
    print("Examples. Counts in order before, after. September shows grid then aligned.")
    print(*details, sep="\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
