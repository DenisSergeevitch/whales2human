"""After the score, nothing here was in the plan. Is it the clicks, when the companion comes up, or stays that the lists miss?

after_score.py clall.txt S06 [--stays]

Use the 23 files named in pressure.sha256 for the original replay or all 27 S06 records for the review. Needs scipy. --stays also lists single stays: the click table has no licence, keep them local.
In step: a companion came up within 5 min of the whale, before or after it. Timing alike: two stays for which the nearest coming up of a companion was equally
far away and on the same side, within 5 min.
"""
import sys
from collections import defaultdict

import numpy as np
from companion_wait import CLOCKS, DRAWS, SPEED, both, hunts, moved, moves, pool, read, share, state, stays, sums, tail, true_clock, verdict
from companion_wait import cue as planned
from surface_time import at_surface, pressure


def listed(t, z):
    """When a tag came up after each hunt and when it left before each, from its click list. The last coming up can be false, if the list ends during a hunt."""
    first, last = hunts(t, z)
    return last + z[np.searchsorted(t, last)] / SPEED, first - z[np.searchsorted(t, first)] / SPEED


def recorded(p, fs):
    """The same from pressure, around dives of 10 min or more below 200 m: first and last second above 5 m. And the stays between two such dives.
    The last coming up can be that of a loose tag."""
    edge = np.flatnonzero(np.diff(np.r_[False, p > 200, False]))
    dive = edge[1::2] - edge[::2] >= 600 * fs
    came, left, table = [], [], []
    for a, b in zip(np.r_[0, edge[1::2][dive]], np.r_[edge[::2][dive], len(p)]):
        top = (a + np.flatnonzero(p[a:b] < 5)) / fs
        if len(top) and a:
            came.append(top[0])
        if len(top) and b < len(p):
            left.append(top[-1])
        if len(top) and a and b < len(p):
            table.append((top[0], (top[-1] - top[0]) / 60))
    return (np.array(came), np.array(left)), np.array(table).reshape(-1, 2).T


def cue(lists, records, date, i, when, shift):
    """The plan's cue. A companion in no clear state is settled by pressure, as long as its record is below 200 m at some later second:
    it counts as clicking below 200 m unless it is climbing, and as silent above 20 m. A climbing one stays unclear.
    A loose tag that drifts up after the last hunt counts as clicking until it passes 200 m."""
    own, found = CLOCKS[date], []
    for j in own:
        if j != i:
            at = when + own[i] - own[j] + shift
            s = state(lists[date + j][0], at)
            if date + j in records:
                p, fs = records[date + j]
                known = (at >= 60) & (at * fs < np.flatnonzero(p > 200)[-1])
                k = np.where(known, at * fs, 60 * fs).astype(int)
                deep = (p[k] > 200) & (p[k - int(60 * fs)] - p[k] < 30)
                s = np.where(np.isnan(s) & known, np.where(deep, 1, np.where(p[k] < 20, 0, np.nan)), s)
            found.append(s)
    clear = np.isfinite(found).sum(0)
    return np.nansum(found, 0) / np.where(clear, clear, np.nan)


def apart(times, date, i, when, shift):
    """Minutes from each moment to the nearest one at which a companion did the same, below zero if the companion was first."""
    own = CLOCKS[date]
    far = np.concatenate([times[date + j] - (when + own[i] - own[j] + shift)[..., None] for j in own if j != i], -1) / 60
    return np.take_along_axis(far, np.abs(far).argmin(-1)[..., None], -1)[..., 0]


def turned(whales, rng):
    """Date, tag, when it comes up and minutes it stays: the real day in the first column, then days with its own stays turned round."""
    for date, i, (up, y) in whales:
        if len(y):
            new = y[(np.arange(len(y))[:, None] + np.r_[0, rng.integers(0, len(y), DRAWS)]) % len(y)]
            yield date, i, moved(up[:, None], y[:, None], new), new


def days(data, whales, shift):
    """Date, minutes of each stay, share of companions clicking, minutes to the nearest coming up of one. One column per draw."""
    lists, records, ends, _ = data
    came = {tag: e[0] for tag, e in ends.items()}
    for date, i, up, y in whales:
        late = shift(date, i)
        yield date, y, cue(lists, records, date, i, up, late), apart(came, date, i, up, late)


def minutes(rows, found):
    """Minutes the cue adds and their 95% range, as in companion_wait.py."""
    grid = np.arange(-15, 15.01, .1)
    z = np.array([pool(sums(((date, y - k * on, on, gap) for date, y, on, gap in rows), same_side=True))[1][0] for k in grid])
    low, middle, high = np.array([np.nanpercentile(pool(x)[1], [2.5, 50, 97.5]) for x in found[1:]]).T
    inside, off = grid[(z >= low.min()) & (z <= high.max())], np.abs(z - middle[0])
    return grid[off <= off.min() + 1e-9].mean(), inside.min(), inside.max()


def each(data):
    """Tag, hour on the date's clock, minutes, minutes against the middle of all its stays, cue, minutes to a companion's coming up and to its leaving."""
    lists, records, ends, whales = data
    came, left = ({tag: e[k] for tag, e in ends.items()} for k in (0, 1))
    for date, i, (up, y) in whales:
        when, down = up[:, None], (up + 60 * y)[:, None]
        yield from zip([date + i] * len(y), (up + CLOCKS[date][i]) / 3600, y, y - np.median(y) if len(y) else y, cue(lists, records, date, i, when, 0)[:, 0],
                       apart(came, date, i, when, 0)[:, 0], apart(left, date, i, down, 0)[:, 0])


def report(name, data, rng):
    _, _, y, away, on, up, _ = (np.array(x) for x in zip(*each(data)))
    far = np.abs(up)
    print(f"\n{name}: {len(y)} stays, {np.isfinite(on).sum()} with a clear cue"
          f"\n{'its companions were':34s} stays   nearest coming up of one   against own middle, min (quarters)   over 15 min")
    for label, k in (("all clicking", on == 1), ("all silent, none in step", (on == 0) & (far >= 5)), ("all silent, one in step", (on == 0) & (far < 5))):
        print("{:34s} {:5d}   {:14.1f} min away   {:14.1f} ({:+.1f} to {:+.1f})   {:16d}".format(label, k.sum(), np.median(far[k]), *np.percentile(away[k], [50, 25, 75]), (y[k] > 15).sum()))
    turns = list(turned(data[3], rng))
    real, other = ([(date, i, up[:, part], y[:, part]) for date, i, up, y in turns] for part in (slice(1), slice(1, None)))
    worlds = [list(days(data, *how)) for how in ((real, true_clock), (other, true_clock), (real, lambda date, i: moves(rng, DRAWS)))]
    print(f"{'which stay is the longer?':58s} pairs whales weight share  chance p, turned / clock  minutes added")
    for label, rule, alike in (("more companions clicking, as in the plan", lambda on, gap, date: on, False),
                               ("  the same, no stay in step", lambda on, gap, date: np.where(abs(gap) >= 5, on, np.nan), False),
                               ("  the same, timing alike", lambda on, gap, date: on, True),
                               ("    2015-03-19 alone", lambda on, gap, date: on if date == "sw15_078" else on * np.nan, True),
                               ("    the other dates", lambda on, gap, date: on if date != "sw15_078" else on * np.nan, True),
                               ("  the same, only stays 5 to 15 min from one, either side", lambda on, gap, date: np.where((abs(gap) >= 5) & (abs(gap) < 15), on, np.nan), False),
                               ("one in step", lambda on, gap, date: abs(gap) < 5, False),
                               *((f"one within {m} min, all stays beside silent companions", lambda on, gap, date, m=m: np.where(on == 0, abs(gap) < m, np.nan), False) for m in (3, 5, 10))):
        rows, *others = ([(date, y, np.where(np.isnan(on), np.nan, rule(on, gap, date)), gap if alike else None) for date, y, on, gap in world] for world in worlds)
        pairs = np.array([share(y, on, gap, same_side=alike)[1, 0] * np.isfinite(on).sum() for _, y, on, gap in rows]).round()
        if not pairs.any():
            continue
        found = [sums(x, same_side=alike) for x in (rows, *others)]
        if label.startswith("one within 3 min"):
            print("  three-minute check, tails at higher precision: {:.8f} / {:.8f}".format(*verdict(found)[2:]))
        print("{:58s} {:5.0f} {:6d} {:6.1f}   {:.2f}   {:.2f}   {:.3f}   {:.3f}        {:+.1f} ({:+.1f} to {:+.1f})".format(
            label, pairs.sum(), (pairs > 0).sum(), sum(found[0].values())[1, 0], *verdict(found), *minutes(rows, found)))
    band = (far >= 5) & (far < 15)
    print("5 to 15 min from one, it came up after the whale: " + ", ".join(f"{(band & k & (up > 0)).sum()} of {(band & k).sum()} {what}" for what, k in (("clicking", on == 1), ("silent", on == 0))))


def waiting(lists, ends, whales, rng):
    """Does a stay begun beside clicking companions last until one of them stops, or until one comes up?"""
    stop, came = {tag: hunts(*rows)[1] for tag, rows in lists.items()}, {tag: e[0] for tag, e in ends.items()}
    count, total, more = np.zeros((2, 2, DRAWS + 1)), np.zeros((2, DRAWS + 1)), []
    for date, i, up, y in turned(whales, rng):
        own, until = CLOCKS[date], np.full((2, *up.shape), np.inf)
        for j in own:
            if j != i:
                at = up + own[i] - own[j]
                clicking = state(lists[date + j][0], at) == 1
                wait = [np.where(clicking, np.r_[times, np.inf][np.searchsorted(times, at - early)] - at, np.inf) for times, early in ((stop[date + j], 120), (came[date + j], 0))]
                until = np.minimum(until, wait)
                more.extend(wait[0][clicking[:, 0], 0] / 60)
        on = planned(lists, date, i, up, 0) == 1
        for k, chosen in enumerate((on, on & (until[0] > 0))):
            count[k] += (chosen & (60 * y > until)).sum(1)
            total[k] += chosen.sum(0)
    more = np.array(more)
    print(f"a clicking companion hunts on for {np.median(more):.1f} min (middle of {len(more)}), or {np.median(more[more > 0]):.1f} without the {(more <= 0).sum()} that had just stopped")
    for what, *numbers in zip(("stopped clicking", "came up"), *count):
        for name, n, of in zip((f"still up when a clicking companion {what}", "  without stays begun just after one had stopped"), numbers, total):
            print("{}: {:.0f} of {:.0f} stays, {:.0%}, by chance {:.0%} ({:.0%} to {:.0%})".format(
                name, n[0], of[0], n[0] / of[0], np.mean(n[1:] / of[1:]), *np.percentile(n[1:] / of[1:], [2.5, 97.5])))


def long_rests(data, rng):
    """Do stays over 15 min begin in step? Those that begin within 5 min of each other are one occasion."""
    came, starts = {tag: e[0] for tag, e in data[2].items()}, defaultdict(list)
    for date, i, up, y in turned(data[3], rng):
        starts[date].append(np.where((y > 15) & (np.abs(apart(came, date, i, up, 0)) < 5), up + CLOCKS[date][i], np.nan))
    starts = {date: np.sort(np.concatenate(x), 0) for date, x in starts.items()}
    print(f"\nLists filled in: {sum((y > 15).sum() for *_, (_, y) in data[3])} stays over 15 min. In step by date: "
          + ", ".join(f"{date} {n}" for date, x in starts.items() if (n := np.isfinite(x[:, 0]).sum())))
    for what, n in (("stays", sum(np.isfinite(x).sum(0) for x in starts.values())), ("occasions", sum(np.isfinite(x[0]) + (np.diff(x, axis=0) > 300).sum(0) for x in starts.values()))):
        print(f"  {n[0]} {what} in step, by chance {n[1:].mean():.1f}, p {tail(n[0], n[1:]):.3f}")


def limits(lists, data, records, rng):
    """Shared clicks, the longest stay, silences left out, the error of the estimate, one clock."""
    whales, clock = list(stays(lists)), CLOCKS["sw15_078"]
    rows, same = list(each(data)), np.concatenate([t[6] for *_, t in whales]) > 0
    tag, hour, _, away, on, up, down = (np.array(x)[same] for x in zip(*rows))
    k = on == 0
    rests = 1 + (np.diff(np.sort(hour[k] + 1000 * np.unique([x[:-1] for x in tag[k]], return_inverse=True)[1])) > 1 / 12).sum()
    print(f"stays that begin or end on clicks two lists share: {same.sum()}, with all companions clicking {(on == 1).sum()}, silent {k.sum()}, unclear {np.isnan(on).sum()}\n"
          f"  of the silent ones {(np.abs(up[k]) < 5).sum()} began within 5 min of a companion's and {(np.abs(down[k]) < 5).sum()} ended within 5 min of one; middle {np.median(away[k]):+.1f} min against the whale's own\n"
          f"  they are {rests} rests, if those that begin within 5 min of each other on one date count once")

    (a, deep), (b, other), own = lists["sw21_215a"], lists["sw21_215b"], CLOCKS["sw21_215"]
    n = np.searchsorted(a, next(up[np.argmax(y)] for date, i, (up, y, *_) in whales if date + i == "sw21_215a"))
    late = np.abs(a[n - 20:n, None] + own["a"] - b - own["b"])
    near, k = late.argmin(1), late.min(1) < .01
    first, last = hunts(b, other)
    m = np.searchsorted(first, a[n - 1] + own["a"] - own["b"])
    print(f"the stay of 54 min, sw21_215a: {k.sum()} of the last 20 clicks before it are also in the list of b, within 10 ms, and there the two whales' own depths differ by "
          f"{np.abs(deep[n - 20:n] - other[near])[k].max():.1f} m at most.\n  Meanwhile b hunted for {(last[m] - first[m]) / 60:.0f} min, and a clicked again {(a[n] + own['a'] - last[m] - own['b']) / 60:.0f} min later")

    left = [(date + i in records, planned(lists, date, i, t[0, t[4] >= 60, None], 0)[:, 0]) for date, i, t in stays(lists, limit=np.inf)]
    print(f"silences of an hour or more beside clicking companions: {sum((on == 1).sum() for _, on in left)}, on tags with pressure {sum((on == 1).sum() for known, on in left if known)}")
    error = {1: [], 0: []}
    for date, i, t in whales:
        for w, y, on in zip(*t[:2], planned(lists, date, i, t[0, :, None], 0)[:, 0]) if date + i in records else ():
            if on in error:
                a, b = at_surface(*records[date + i], w - 300, w + 60 * y + 300)
                error[on].append(y - (b - a) / 60)
    print("stay from clicks minus the same stay from pressure, middle: " + ", ".join(f"{np.median(error[on]):+.1f} min beside {name} companions ({len(error[on])})"
                                                                                     for on, name in ((1, "clicking"), (0, "silent"))))
    waiting(lists, data[2], data[3], rng)

    def line(name, chosen):
        print("{:58s} {:.2f}   {:.2f}   {:.3f}   {:.3f}".format(name, *verdict(both(lists, chosen, true_clock, rng))))

    def cues():
        return np.concatenate([planned(lists, date, i, t[0, :, None], 0)[:, 0] for date, i, t in stays(lists)])
    print()
    line("the score", whales)
    line("without the stay of 54 min", [(date, i, t[:, t[1] < 50]) for date, i, t in whales])
    right, record, before = clock["d"], lists["sw15_078c"], cues()
    for late in (-20, 20):
        # The record of c skips between 16,316 and 16,376 s. What it lists later, and d, whose clock hangs on it, move against a and b.
        after = record + np.array([[late], [0]]) * (record[0] > 16346)
        clock["d"], lists["sw15_078c"] = right + late, after[:, after[0].argsort()]
        line(f"sw15_078c after its skip, and d, {late:+d} s: {(~np.isclose(before, cues(), equal_nan=True)).sum()} cues change", list(stays(lists)))
    clock["d"], lists["sw15_078c"] = right, record


if __name__ == "__main__":
    clicks, draw = read(sys.argv[1]), np.random.default_rng(4)
    records = {tag: record for tag, record in pressure(sys.argv[2]) if tag in clicks}
    ends, short = {tag: listed(*rows) for tag, rows in clicks.items()}, [(date, i, table[:2]) for date, i, table in stays(clicks)]
    found = {tag: recorded(*record) for tag, record in records.items()}
    seen = {tag: when for tag, (when, _) in found.items()}
    nothing = {tag: (np.empty(0), np.empty(0)) for tag in clicks}
    scored = clicks, {}, ends, short
    filled = clicks, records, ends | seen, [(date, i, found[date + i][1] if date + i in found else table) for date, i, table in short]
    paired = [(date, i, found[date + i][1]) for date, i, _ in short if date + i in found and any(date + j in found for j in CLOCKS[date] if j != i)]
    limits(clicks, scored, records, draw)
    report("CLICK LISTS, as scored", scored, draw)
    report(f"LISTS FILLED IN with pressure on {len(records)} tags", filled, draw)
    report("PRESSURE ALONE, whales with a companion that has it too", (nothing, records, nothing | seen, paired), draw)
    long_rests(filled, draw)
    if "--stays" in sys.argv:
        print("\nStays over 15 min or more than 5 min from the whale's own middle, lists filled in: hour, minutes, against own middle, companions clicking,"
              "\nminutes to a companion's coming up and to its going down, below zero if the companion was first")
        for tag, *row in each(filled):
            if row[1] > 15 or abs(row[2]) > 5:
                print("  {}  {:6.2f} {:7.1f} {:+7.1f} {:6.2f} {:+6.1f} {:+6.1f}".format(tag, *row))
