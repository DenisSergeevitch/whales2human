"""T-3831. Move the listener grid and keep the observed peaks and caller table fixed."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
from grid import MISSING, sweep
from source import AXES, activity, calendar, readings, verify

UNIT = 10**6


def original(files):
    weekly, active = [], np.zeros(2, dtype=int)
    for f in files:
        before, after = f.printed.sum((0, 1))
        active += [before, after]
        weekly.append([0, f.week, f.printed.size // 2, after - before])
    p = bounds.panel([np.array(weekly)])
    return p, active


def literal_zero(file, t, az):
    """Direct floating comparison at the published grid, before rounding."""
    g = np.arange(-180, 180)
    membership = abs((az[:, None] - g + 180) % 360 - 180) < 6
    count = membership.sum(0)
    result = np.zeros(3, int)
    accepted = []
    while count.max() >= 30:
        c = count.argmax()
        marks = t[membership[:, c]]
        d = np.diff(marks)
        if ((d > .25) & (d < 1.6)).sum() >= 20:
            accepted.append(c)
            bins = np.bincount((marks/5).astype(int), minlength=file.starts.max()+12)
            result += [len(file.starts), *activity(bins, file.starts).sum(0)]
        count[abs((g - g[c] + 180) % 360 - 180) < 13] = 0
    matched = sum(any(abs((c-o+180) % 360 - 180) <= 6 for c in accepted)
                  for o in file.original)
    return result, matched * len(file.starts)


def inspect(file, out, c):
    present = out.nearby != MISSING
    opened = out.key % 2 == 1
    plus = (out.nearby > 0) & present
    minus = out.nearby < 0
    both = plus.any(0) & minus.any(0)
    both_open = plus[opened].any(0) & minus[opened].any(0)
    always = present.all(0)
    c["cases"] += always.size
    c["at_zero"] += int(present[0].sum())
    c["ever"] += int(present.any(0).sum())
    c["always"] += int(always.sum())
    c["both"] += int(both.sum())
    c["both_open"] += int(both_open.sum())
    c["both_always"] += int((both & always).sum())
    c["both_open_always"] += int((both_open & always).sum())
    c["starts"] += len(file.starts)
    delta = out.after - out.before
    c["start_flips"] += int(((delta.min(0) < 0) & (delta.max(0) > 0)).sum())
    c["files"] += 1
    c["roster_size_changes"] += int(out.count.max() != out.count.min())
    return (both_open & always).any()


def series(out, week):
    """Retain changes, including the initial level at zero, by week."""
    n, pre, post = out.totals().T
    delta = np.diff(np.column_stack((n, post-pre)), axis=0, prepend=[[0, 0]])
    keep = np.any(delta != 0, axis=1)
    keep[0] = True
    return np.column_stack((out.key[keep], np.full(keep.sum(), week), delta[keep]))


def scan(files, folder, unit, reverse, compare, reader=readings):
    stats = Counter()
    changes = []
    dates, weeks, flip_dates, flip_weeks = set(), set(), set(), set()
    keys, at_zero, old = set(), [], []
    baseline, literal = np.zeros(3, int), np.zeros(3, int)
    for f, t, az in reader(files, folder):
        dates.add(f.day)
        weeks.add(f.week)
        out = sweep(f, t, az, unit, reverse)
        keys.update(out.key[::2].tolist())
        changes.append(series(out, f.week))
        first = out.totals()[0]
        baseline += first
        if first[0]:
            at_zero.append(f)
        if len(f.original):
            old.append(f)
        if compare:
            raw, same = literal_zero(f, t, az)
            literal += raw
            stats["matched_raw"] += same
            stats["zero_mismatches"] += int(not np.array_equal(raw, first))
        if inspect(f, out, stats):
            flip_dates.add(f.day)
            flip_weeks.add(f.week)
            stats["flip_files"] += 1
        stats["peaks"] += len(t)
    print(files[0].year, "file dates/weeks, boundaries, open cells",
          len(dates), len(weeks), len(keys), len(keys))
    for label, group in [("printed", old), ("zero", at_zero)]:
        print(label, "supported starts/files/dates/weeks",
              sum(len(f.starts) for f in group), len(group),
              len({f.day for f in group}), len({f.week for f in group}))
    print("zero N active before after", *baseline)
    if compare:
        print("unrounded zero N active before after", *literal)
    print("always matched and both signs in open cells, dates/weeks",
          len(flip_dates), len(flip_weeks))
    print(" ".join(f"{k}={v}" for k, v in sorted(stats.items())), flush=True)
    return bounds.panel(changes)


def values(case):
    n, w, x, lo, hi = case
    return f"{n} {w} {x:+.6f} {lo:+.6f} {hi:+.6f}"


def report(name, panels, unit):
    print(name, "phase units", 2*unit, "states", *(len(p.key) for p in panels))
    print("zero N weeks points low high", values(bounds.fixed(panels, (0,)*len(panels))))
    print("common point range %+.6f %+.6f" % bounds.common(panels))
    for group in product(*(bounds.blocks(p) for p in panels)):
        minimum = sum(int(p.n.sum(1).min()) for p in group)
        maximum = sum(int(p.n.sum(1).max()) for p in group)
        nweek = sum(len(p.weeks) for p in group)
        print("cases min max weeks", minimum, maximum, nweek)
        low, high, left, right, keys = bounds.envelope(group)
        print("points min max and outer limits %+.6f %+.6f %+.6f %+.6f" %
              (low, high, left, right))
        for where in keys:
            print("fixed", *where, ":", values(bounds.fixed(group, where)))
        print("every choice inside the margin by this bound",
              bool(minimum >= 300 and nweek >= 12 and left > -4 and right < 4),
              flush=True)


def main(folder):
    verify(folder)
    seasons = [calendar(y) for y in AXES]
    printed = [original(files) for files in seasons]
    tables = [x for x, _ in printed]
    print("Published N weeks points low high", values(bounds.fixed(tables, (0, 0))))
    print("active before after", *sum(x for _, x in printed))
    week = min((-int(n), int(w)) for p in tables for n, w in zip(p.n[0], p.weeks))[1]
    print("Most represented published week", week,
          "original cases", sum(int(p.n[0, p.weeks == week].sum()) for p in tables))
    for name, unit, reverse in [("primary", UNIT, False), ("reverse", UNIT, True),
                                 ("coarser", 10000, False)]:
        print("Search", name, flush=True)
        by_year = [scan(files, folder, unit, reverse, name == "primary")
                   for files in seasons]
        report(name, by_year, unit)
        if name == "primary":
            for year, p in zip(AXES, by_year):
                report(year, [p], unit)
            trimmed = [p.subset(slice(None), p.weeks != week) for p in by_year]
            report("without busiest week", trimmed, unit)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    main(Path(sys.argv[1]))
