"""A whale comes up after a hunt. Does it stay at the surface longer while its tagged companions still click below?

companion_wait.py clall.txt --plan      counts, and what the test finds in days without a link and with planted waits
companion_wait.py clall.txt --rehearse  every table of the score on one wrong clock, to test the code
companion_wait.py clall.txt             the score and its checks

Dates, rules and thresholds: plan.md
"""
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SPEED, WINDOW, DRAWS = 1.4, 120, 20000


def clock(hours, minutes, seconds=0):
    return hours * 3600 + minutes * 60 + seconds


# Seconds to add to each tag's own time to put the tags of one date on one clock.
CLOCKS = {
    "sw02_254": {"a": clock(11, 9, 24), "b": clock(10, 28, 51), "c": clock(10, 34, 15)},
    "pm10_222": {"a": clock(12, 20), "b": clock(12, 36)},
    "pm10_228": {"a": clock(10, 16), "b": clock(12, 6)},
    "sw14_119": {"a": 0, "b": 1870.17},
    "sw15_061": {"b": 0, "c": 3833.84},
    "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84, "d": 3053.39},
    "sw15_090": {"a": 0, "b": 1449.72},
    "sw15_091": {"a": 0, "b": 2011.47},
    "sw18_140": {"a": 0, "b": 2093.46},
    "sw21_215": {"a": 0, "b": 13570.05},
    "sw03_253": {"a": 0, "b": 582.55, "c": 2363.91},
}
NOMINAL = ("pm10_222", "pm10_228")
# Sonar was tried on tagged whales that week, at hours nobody printed. A check only.
SONAR = "sw03_253"
DATES = [date for date in CLOCKS if date != SONAR]
# Air guns until 14:20 local time. Use hunts that end at least an hour later.
QUIET = {"sw02_254": clock(15, 20)}


def read(path, wanted=None):
    """Click times and tag depths. Clicks listed above 20 m are left out: a whale at the surface is not hunting."""
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "a different clall.txt"
    wanted = wanted or {date + letter for date, tags in CLOCKS.items() for letter in tags}
    rows = defaultdict(dict)
    with open(path) as f:
        next(f)
        for line in f:
            _, second, tag, depth = line.split()
            tag = tag.strip('"')
            if tag in wanted and float(depth) >= 20:
                rows[tag][float(second)] = float(depth)
    return {tag: np.array(sorted(r.items())).T for tag, r in rows.items()}


def hunts(t, z, silence=300):
    """First and last click of each hunt: trains of ten or more usual clicks with no silence of 5 min between them,
    10 min or longer in all, at a median depth of 200 m or more."""
    gap = np.r_[9, np.diff(t), 9]
    usual = (gap[:-1] > .2) & (gap[1:] > .2)
    t, z = t[usual], z[usual]
    cut = np.flatnonzero(np.diff(t) > 5)
    first, last = np.r_[0, cut + 1], np.r_[cut, len(t) - 1]
    train = last - first >= 9
    first, last = first[train], last[train]
    head = np.flatnonzero(np.r_[True, t[first[1:]] - t[last[:-1]] >= silence])
    first, last = first[head], last[np.r_[head[1:] - 1, len(first) - 1]]
    hunt = [t[b] - t[a] >= 600 and np.median(z[a:b + 1]) >= 200 for a, b in zip(first, last)]
    return t[first[hunt]], t[last[hunt]]


def shared(t, other, k, shift, reach):
    """Do eight gaps in a row among the 31 clicks from number k on stand in the companion's list at that moment, within 2 ms each?"""
    mine = t[max(k, 0):k + 31]
    low, high = np.searchsorted(other, [mine[0] + shift - reach, mine[-1] + shift + reach])
    g, h = np.diff(mine), np.diff(other[low:high])
    if min(len(g), len(h)) < 8:
        return False
    view = np.lib.stride_tricks.sliding_window_view
    return bool((np.abs(view(g, 8)[:, None] - view(h, 8)) < .002).all(-1).any())


def stays(lists, dates=DATES, limit=60, silence=300, speed=SPEED):
    """For every tag, one column per stay at the surface between two hunts. Rows: second it surfaced, minutes it stayed,
    minutes of the stay before, minutes above the middle of its earlier stays, minutes of silence, minutes of the hunt before,
    and 1 if the lists of two tags hold the same clicks where the stay begins or ends.
    A silence of `limit` minutes or more may hide a hunt nobody listed, so it is no stay."""
    for date in dates:
        own = CLOCKS[date]
        for i in own:
            t, z = lists[date + i]
            first, last = hunts(t, z, silence)
            a, b = np.searchsorted(t, first[1:]), np.searchsorted(t, last[:-1])
            up = t[b] + z[b] / speed
            stay, quiet = (t[a] - z[a] / speed - up) / 60, (t[a] - t[b]) / 60
            sure = np.where(quiet < limit, stay, np.nan)
            before = np.r_[np.nan, sure][:len(sure)]
            middle = np.array([np.nanmedian(sure[:k]) if np.isfinite(sure[:k]).any() else np.nan for k in range(len(sure))])
            same = [any(shared(t, lists[date + j][0], k, own[i] - own[j], 300 if date in NOMINAL else 20)
                        for j in own if j != i for k in (e - 30, s)) for s, e in zip(a, b)]
            keep = (quiet < limit) & (t[b] + own[i] >= QUIET.get(date, -np.inf))
            yield date, i, np.array([up, stay, before, stay - middle, quiet, (last - first)[:-1] / 60, same])[:, keep]


def state(t, when, window=WINDOW, past=False, versus=None):
    """Companion just before each moment: 1 clicking, 0 silent, NaN if neither is clear. It is silent only between two clicks less than an hour
    apart, because a longer gap may be a hole in the list. past: do not look at the next click, an hour since the last one is the limit.
    A companion silent for under 7 min is still climbing. versus "climbing": 1 clicking, 0 climbing. versus "up": 1 climbing, 0 silent for longer."""
    edge = when[..., None] - window + np.arange(0, window + 1, 10)
    busy = (np.diff(np.searchsorted(t, edge)) > 0).mean(-1)
    after = np.searchsorted(t, when)
    last = np.r_[-np.inf, t][after]
    clicking, silent, climbing = busy >= .7, (busy == 0) & ((when if past else np.r_[t, np.inf][after]) - last < 3600), when - last < 420
    if versus == "climbing":
        silent = silent & climbing
    if versus == "up":
        clicking, silent = silent & climbing, silent & ~climbing
    return np.where(clicking, 1., np.where(silent, 0., np.nan))


def cue(lists, date, i, when, shift, **how):
    """Share of tag i's companions that click just before each moment, one column per draw. Companions in no clear state do not count."""
    own = CLOCKS[date]
    s = np.stack([state(lists[date + j][0], when + own[i] - own[j] + shift, **how) for j in own if j != i])
    clear = np.isfinite(s).sum(0)
    return np.nansum(s, 0) / np.where(clear, clear, np.nan)


def share(y, on, hunt=None, *, same_side=False):
    """All pairs of stays by one whale, the first begun with more of its companions clicking than the second: the number in which the first
    is the longer (a tie is half), and the number of pairs, both divided by the whale's stays with a cue. One column per draw.
    hunt: use only pairs in which the hunts before the two stays differ by less than 5 min.
    same_side: hunt holds signed surfacing gaps instead. A companion that surfaced earlier cannot match one that did not."""
    on = np.where(np.isnan(y), np.nan, on)
    longer = (y[:, None] > y) + .5 * (y[:, None] == y)
    more = on[:, None] > on
    if hunt is not None:
        more = more & (np.abs(hunt[:, None] - hunt) < 5)
        if same_side:
            earlier = hunt < 0
            more &= earlier[:, None] == earlier
    return np.array([(longer * more).sum((0, 1)), more.sum((0, 1))]) / np.maximum(np.isfinite(on).sum(0), 1)


def moved(up, stay, new):
    """When the whale comes up if it stays `new` minutes instead of `stay` and all it does later moves along."""
    more = new - stay
    return up + 60 * (np.cumsum(more, 0) - more)


def cases(lists, whales, shift, turn=None, row=1, after=0, some=False, alike=False, **how):
    """Date, outcome (a row of the table in stays), cue, and with `alike` the hunt before. One column per draw. `shift(date, i)` moves the
    listener's clock. turn: the whale takes its own stays from another place on, turn(n) says which, and its day moves along. The day moves by
    the stays alone: any other row turns with them as a label.
    after: read the companions that many minutes after surfacing, for stays that last longer. some: any companion clicking against none."""
    for date, i, table in whales:
        table = table[:, table[1] > after, None]
        up, y = table[0], table[row]
        if turn and len(y):
            k = (np.arange(len(y))[:, None] + turn(len(y))) % len(y)
            up, y = moved(up, table[1], table[1][k, 0]), y[k, 0]
        on = cue(lists, date, i, up + 60 * after, shift(date, i), **how)
        yield date, y, np.where(on > 0, 1, on) if some else on, table[5] if alike else None


def sums(rows, *, same_side=False):
    out = {date: np.zeros((2, 1)) for date in CLOCKS}
    for date, *case in rows:
        out[date] = out[date] + share(*case, same_side=same_side)
    return out


def pool(parts, dates=CLOCKS):
    """The share over some dates, and its distance from one half in units of its spread by chance."""
    top, pairs = sum(parts[d] for d in dates)
    pairs = np.where(pairs, pairs, np.nan)
    return top / pairs, (top - pairs / 2) * np.sqrt(12 / pairs)


def moves(rng, draws):
    """Clock shifts of 10 min to 2 h either way."""
    return rng.choice([-1, 1], draws) * rng.uniform(600, 7200, draws)


def wrong_clock(rng):
    """One wrong clock for every listener."""
    chosen = {(date, i): moves(rng, 1) for date, own in CLOCKS.items() for i in own}
    return lambda date, i: chosen[date, i]


def true_clock(date, i):
    return np.zeros(1)


def tail(value, null):
    """Two-sided share of random draws at least as far from their own middle."""
    null = null[np.isfinite(null)]
    return (1 + (np.abs(null - np.median(null)) >= abs(value - np.median(null)) - 1e-9).sum()) / (1 + len(null))


def both(lists, whales, here, rng, draws=DRAWS, **how):
    """The score, and its two comparisons with chance: own stays turned round, and the listener's clock moved."""
    return (sums(cases(lists, whales, here, **how)), sums(cases(lists, whales, here, lambda n: rng.integers(0, n, draws), **how)),
            sums(cases(lists, whales, lambda date, i: here(date, i) + moves(rng, draws), **how)))


def verdict(found, dates=CLOCKS):
    """Share, its middle by chance (own stays turned round), and p in both comparisons."""
    (value, z), (chance, own), (_, clocks) = (pool(x, dates) for x in found)
    return value[0], np.nanmedian(chance), tail(z[0], own), tail(z[0], clocks)


def minutes(lists, whales, here, found):
    """Minutes added by clicking companions: the number that, taken away again, leaves the score in the middle of chance (own stays turned
    round), and the range that leaves it inside the middle 95% (the wider of the two comparisons)."""
    grid = np.arange(-15, 15.01, .1)
    rows = list(cases(lists, whales, here))
    z = np.array([pool(sums((date, y - k * on, on) for date, y, on, _ in rows))[1][0] for k in grid])
    low, middle, high = np.array([np.nanpercentile(pool(x)[1], [2.5, 50, 97.5]) for x in found[1:]]).T
    inside = grid[(z >= low.min()) & (z <= high.max())]
    off = np.abs(z - middle[0])
    return grid[off <= off.min() + 1e-9].mean(), inside.min(), inside.max()


def planted(lists, whales, rng, wait, who):
    """A real day without a link: each whale's own stays in a random order, all it does later moved along. Then a share `who` of the stays
    begun with companions clicking last longer by `wait` minutes."""
    changed = []
    for date, i, (up, stay, *_) in whales:
        new = rng.permutation(stay)
        for k in range(len(up)):
            now = moved(up, stay, new)[k:k + 1, None]
            new[k] += wait * np.nan_to_num(cue(lists, date, i, now, 0)[0, 0]) * (rng.random() < who)
        changed.append((date, i, np.array([moved(up, stay, new), new])))
    return verdict(both(lists, changed, true_clock, rng, 400))


def invented(rng, wait):
    """Click lists of whales that keep their own time, but the first of each date stays up `wait` minutes longer while the others click."""
    lists, dive = {}, 500 / SPEED
    for date in DATES:
        waiter, *others = CLOCKS[date]
        for j in others:
            begin = 900 + np.cumsum(rng.uniform(2700, 3900, 14))
            t = np.concatenate([np.arange(s, s + d, .8) for s, d in zip(begin, rng.uniform(1500, 2400, 14))])
            lists[date + j] = t, np.full(len(t), 500.)
        s, t = 900., np.empty(0)
        for _ in range(12):
            t = np.r_[t, np.arange(s, s + rng.uniform(1500, 2400), .7)]
            up = t[-1] + dive
            s = up + 60 * (rng.normal(9, 1.5) + wait * np.nan_to_num(cue(lists, date, waiter, np.array([[up]]), 0)[0, 0])) + dive
        lists[date + waiter] = t, np.full(len(t), 500.)
    return lists


def check_itself():
    t = np.r_[np.arange(1000, 2000, .8), np.arange(3000, 4000, .8), np.arange(8000, 9000, .8)]
    when, no = np.array([1900., 2500, 2070, 900, 6000, 9500]), np.nan
    for how, expected in (({}, [1, 0, no, no, no, no]), ({"past": True}, [1, 0, no, no, 0, 0]),
                          ({"versus": "climbing"}, [1, no, no, no, no, no]), ({"versus": "up"}, [no, 0, no, no, no, no])):
        assert np.array_equal(state(t, when, **how), expected, equal_nan=True), how
    assert np.array_equal([state(t, np.array([2300.]), versus=v)[0] for v in ("climbing", "up")], [0, 1])
    first, last = hunts(np.r_[t[0] - 100, t], np.r_[25, np.full(len(t), 500.)])
    assert np.allclose(first, [1000, 3000, 8000]) and np.allclose(last, [1999.2, 3999.2, 8999.2]), "a stray click moved a hunt"
    y, on = np.array([[30.], [10], [20], [no]]), np.array([[.5], [0], [1], [0]])
    assert np.allclose(share(y, on), [[2 / 3], [1]]) and np.allclose(share(y, on, np.array([[40.], [30], [36], [30]])), [[0], [1 / 3]])
    assert np.array_equal(moved(np.array([0, 1000, 2000]), np.array([5, 6, 7]), np.array([6, 7, 5])), [0, 1060, 2120])
    rng = np.random.default_rng(0)
    mine, alien = (np.cumsum(rng.uniform(.5, 1, 200)) for _ in range(2))
    assert shared(mine, mine + 50.3, 120, 50, 20) and not shared(mine, alien + 50, 120, 50, 20)
    for wait in (0, 2):
        found = []
        for _ in range(20):
            lists = invented(rng, wait)
            waiters = [w for w in stays(lists) if w[1] == next(iter(CLOCKS[w[0]]))]
            found.append(minutes(lists, waiters, true_clock, both(lists, waiters, true_clock, rng, 200))[0])
        print(f"self-check: invented whales that wait {wait} min, found {np.mean(found):+.2f} min")
        assert abs(np.mean(found) - wait) < .3


def plan(lists):
    whales = list(stays(lists, CLOCKS))
    every = list(stays(lists, CLOCKS, limit=np.inf))
    print("\ndate      stays  used   companions: all click / some / all silent / unclear   weight")
    total = np.zeros(7)
    for date in CLOCKS:
        on = np.concatenate([on[:, 0] for d, _, on, _ in cases(lists, whales, true_clock) if d == date])
        row = np.array([sum(t.shape[1] for d, _, t in every if d == date), len(on), (on == 1).sum(), ((on > 0) & (on < 1)).sum(), (on == 0).sum(),
                        np.isnan(on).sum(), sums(cases(lists, whales, true_clock))[date][1, 0]])
        total += row * (date != SONAR)
        print("{}  {:5.0f} {:5.0f}   {:21.0f} / {:4.0f} / {:10.0f} / {:7.0f}   {:6.1f}{}".format(date, *row, "   not in the score" if date == SONAR else ""))
    print("score     {:5.0f} {:5.0f}   {:21.0f} / {:4.0f} / {:10.0f} / {:7.0f}   {:6.1f}".format(*total))
    whales = list(stays(lists))
    same, on = (np.concatenate(x) for x in zip(*[(y[:, 0], on[:, 0]) for _, y, on, _ in cases(lists, whales, true_clock, row=6)]))
    print(f"stays that begin or end on clicks two lists share: {same[on == 1].sum():.0f} with companions clicking, {same[on == 0].sum():.0f} with companions silent")
    y = np.concatenate([t[1] for *_, t in whales])
    away = np.concatenate([t[1] - np.median(t[1]) for *_, t in whales if t.shape[1]])
    print("minutes at the surface, 5/25/50/75/95%:", np.percentile(y, [5, 25, 50, 75, 95]).round(1),
          f"\nhalf of a whale's stays lie within {np.median(np.abs(away)):.1f} min of its own middle, {(np.abs(away) > 5).mean():.0%} more than 5 min away")
    for row, name in ((2, "the stay before"), (5, "the hunt before")):
        value, pairs = sum(share(t[1, :, None], t[row, :, None]) for *_, t in whales)[:, 0]
        print(f"own history: the longer {name}, the longer the stay in {value / pairs:.2f} of pairs (chance: 0.50)")
    rng = np.random.default_rng(1)
    print(f"\n{'own stays in a random order, 300 trials each':46s} share  chance   p <= .05: own stays turned / clock moved / both, longer / both, shorter")
    for wait, who in ((0, 1), (.5, 1), (1, 1), (1.5, 1), (2, 1), (3, 1), (-1, 1), (-2, 1), (10, .25), (10, .5)):
        value, chance, own, clocks = np.array([planted(lists, whales, rng, wait, who) for _ in range(300)]).T
        print(f"{f'{wait:+.1f} min in {who:.0%} of the stays with clicks below':46s} {value.mean():.2f}   {chance.mean():.2f} {(own <= .05).mean():25.0%} / {(clocks <= .05).mean():11.0%} / "
              + " / ".join(f"{((np.maximum(own, clocks) <= .05) & side).mean():12.0%}" for side in (value > chance, value < chance)))


def report(lists, here):
    """All tables. `here` gives the clock that is treated as the right one."""
    rng = np.random.default_rng(2)
    whales = list(stays(lists))

    def line(name, found, dates=CLOCKS):
        print("{:58s} {:.2f}   {:.2f}   {:.3f}   {:.3f}".format(name, *verdict(found, dates)))

    def check(name, chosen=whales, clock=here, **how):
        line(name, both(lists, chosen, clock, rng, **how))

    main = both(lists, whales, here, rng)
    print("\nshare: of two stays by one whale, how often is the one begun with more companions clicking the longer")
    print(f"{'':58s} share  chance p, own stays turned / clock moved")
    line("SCORE", main)
    print("clicking companions add {:+.1f} min, 95% interval {:+.1f} to {:+.1f}".format(*minutes(lists, whales, here, main)))
    rows = [(y[:, 0], on[:, 0]) for _, y, on, _ in cases(lists, whales, here)]
    y, on, own = (np.concatenate(x) for x in zip(*[(y, on, y - np.median(y)) for y, on in rows if len(y)]))
    for name, k in (("all companions click", on == 1), ("all are silent", on == 0)):
        print(f"  {name:22s} {k.sum():3d} stays, middle {np.median(y[k]):.1f} min, against the whale's own middle {np.median(own[k]):+.1f}, over 15 min {(y[k] > 15).sum()}")
    every = list(stays(lists, limit=np.inf))
    long = np.concatenate([on[quiet >= 60] for _, quiet, on, _ in cases(lists, every, here, row=4)])
    print(f"  silences of an hour or more: {(long == 1).sum()} with companions clicking, {(long == 0).sum()} with companions silent")

    print("\nOne date, and the score without it")
    for date in CLOCKS:
        if main[0][date][1, 0]:
            line(date, main, [date])
            line("  without it", main, [d for d in CLOCKS if d != date])
    for name, dates in (("Dominica", [d for d in CLOCKS if d[:4] in ("sw14", "sw15", "sw18")]), ("Azores", ["pm10_222", "pm10_228", "sw21_215"]),
                        ("clocks measured from shared sounds", [d for d in CLOCKS if d not in NOMINAL and d != "sw02_254"])):
        line(name, main, dates)

    print("\nWhat else could make it")
    check("the hunt before the stay", row=5)
    check("only stays after hunts of like length, within 5 min", alike=True)
    check("the stay before, which no later click can change", row=2)
    check("minutes above the middle of its earlier stays", row=3)
    check("without stays that begin or end on clicks two lists share", [(d, i, t[:, t[6] == 0]) for d, i, t in whales])
    check("only stays up to 18.2 min", [(d, i, t[:, t[1] <= 18.2]) for d, i, t in whales])
    check("with silences of an hour or more as the longest stays", every)
    check("with 2003-09-10, a week of sonar trials", list(stays(lists, CLOCKS)))
    print("\nWaiting for a clicking companion, or leaving together")
    check("companion clicking against climbing", versus="climbing")
    check("companion climbing against up for longer", versus="up")
    print("\nOther ways to measure")
    check("any companion clicking against none", some=True)
    check("silence judged without the companion's next click", past=True)
    check("companions read 4 min after surfacing", after=4)
    check("companions read 7 min after surfacing", after=7)
    check("companions read over 1 min", window=60)
    check("companions read over 3 min", window=180)
    check("minutes of silence instead of minutes at the surface", row=4)
    check("hunts split by 7 min of silence", list(stays(lists, silence=420)))
    check("climb and descent at 1.2 m/s", list(stays(lists, speed=1.2)))
    check("climb and descent at 1.6 m/s", list(stays(lists, speed=1.6)))
    for late in (-300, 300):
        check(f"2010 clocks off by {late // 60:+d} min", clock=lambda date, i, late=late: here(date, i) + late * (date in NOMINAL) * (1 if i == "a" else -1))

    print("\nEach whale: stays with companions clicking / silent, share")
    for date, i, table in whales:
        on = cue(lists, date, i, table[0, :, None], here(date, i))
        top, pairs = share(table[1, :, None], on)[:, 0]
        if pairs:
            print(f"  {date}{i}  {(on > .5).sum():2d} / {(on < .5).sum():2d}   {top / pairs:.2f}")


if __name__ == "__main__":
    check_itself()
    data = read(sys.argv[1])
    if "--plan" in sys.argv:
        plan(data)
    else:
        report(data, wrong_clock(np.random.default_rng(7)) if "--rehearse" in sys.argv else true_clock)
