"""Independent recount of experiments/companion-wait/plan.md, written from the plan alone, without sight of companion_wait.py.

recount.py clall.txt               counts and weights only, the answer stays hidden
recount.py clall.txt --shift 6000  everything, with every listener's clock 6,000 s wrong
recount.py clall.txt --score       the answer on the true clock
"""
import argparse
from bisect import bisect_left
from itertools import accumulate, combinations, pairwise
from math import inf
from statistics import median

import numpy as np

DRAWS = 20_000
SPEED = 1.4  # m/s, up and down

# Seconds to add to each tag's own time. The tags of one date then share a clock.
CLOCKS = {
    "2002-09-11": {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055},
    "2010-08-10": {"pm10_222a": 44400, "pm10_222b": 45360},
    "2010-08-16": {"pm10_228a": 36960, "pm10_228b": 43560},
    "2014-04-29": {"sw14_119a": 0, "sw14_119b": 1870.17},
    "2015-03-02": {"sw15_061b": 0, "sw15_061c": 3833.84},
    "2015-03-19": {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39},
    "2015-03-31": {"sw15_090a": 0, "sw15_090b": 1449.72},
    "2015-04-01": {"sw15_091a": 0, "sw15_091b": 2011.47},
    "2018-05-20": {"sw18_140a": 0, "sw18_140b": 2093.46},
    "2021-08-03": {"sw21_215a": 0, "sw21_215b": 13570.05},
}
DATE = {tag: date for date, clocks in CLOCKS.items() for tag in clocks}


def read_clicks(path):
    """Each tag's clicks as (second, depth): unique times in order, none shallower than 20 m."""
    depths = {tag: {} for tag in DATE}
    with open(path) as lines:
        next(lines)
        for line in lines:
            _, second, tag, depth = line.split()
            tag = tag.strip('"')
            if tag in depths and float(depth) >= 20:
                depths[tag][float(second)] = float(depth)
    return {tag: sorted(found.items()) for tag, found in depths.items()}


def find_hunts(clicks):
    """Each hunt as the list of the usual clicks in its trains."""
    padded = [(-inf, 0), *clicks, (inf, 0)]
    trains, hunts = [], []
    for before, click, after in zip(padded, padded[1:], padded[2:]):
        if click[0] - before[0] > 0.2 and after[0] - click[0] > 0.2:
            if not trains or click[0] - trains[-1][-1][0] > 5:
                trains.append([])
            trains[-1].append(click)
    for train in trains:
        if len(train) >= 10:
            if not hunts or train[0][0] - hunts[-1][-1][0] >= 300:
                hunts.append([])
            hunts[-1] += train
    return [hunt for hunt in hunts if hunt[-1][0] - hunt[0][0] >= 600 and median(z for _, z in hunt) >= 200]


def find_stays(tag, hunts):
    """Each stay as (second the whale comes up, minutes until it leaves)."""
    opens = 55200 - CLOCKS[DATE[tag]][tag] if DATE[tag] == "2002-09-11" else 0  # 15:20, after the air guns
    stays = []
    for hunt, following in pairwise(hunts):
        (last, last_depth), (first, first_depth) = hunt[-1], following[0]
        if first - last < 3600 and last >= opens:
            up, down = last + last_depth / SPEED, first - first_depth / SPEED
            stays.append((up, (down - up) / 60))
    return stays


def state(times, w):
    """1 clicking, 0 silent, None unclear: a companion at second w of its own clock."""
    marks = [bisect_left(times, w - 120 + 10 * i) for i in range(13)]
    filled = sum(end > begin for begin, end in pairwise(marks))
    if filled >= 9:
        return 1
    clicks_around = 0 < marks[-1] < len(times)
    return 0 if filled == 0 and clicks_around and times[marks[-1]] - times[marks[-1] - 1] < 3600 else None


def read_cues(times, tag, ups):
    """The cue at each second in ups of the listener's clock, None where no companion is in a clear state."""
    clocks, cues = CLOCKS[DATE[tag]], []
    for up in ups:
        states = [state(times[other], up + clocks[tag] - clocks[other]) for other in clocks if other != tag]
        clear = [s for s in states if s is not None]
        cues.append(sum(clear) / len(clear) if clear else None)
    return cues


def weight(cues):
    """A whale's part of N: pairs of stays with different cues / its stays with a cue."""
    known = [cue for cue in cues if cue is not None]
    return sum(a != b for a, b in combinations(known, 2)) / max(1, len(known))


def wins(cues, lengths, k=0.0):
    """A whale's part of T, after k minutes times the cue are taken away from every stay."""
    known = [(cue, length - k * cue) for cue, length in zip(cues, lengths) if cue is not None]
    count = 0
    for (cue_a, a), (cue_b, b) in combinations(known, 2):
        if cue_a != cue_b:
            count += 0.5 if a == b else (a > b) == (cue_a > cue_b)
    return count / max(1, len(known))


def z_score(t, n):
    return (t - n / 2) * np.sqrt(12 / n)


def turn_round(times, tag, ups, lengths):
    """A whale's part of T and N for each r: stay k lasts as long as stay k + r did, and its later day moves along."""
    parts = []
    for r in range(len(ups)):
        turned = lengths[r:] + lengths[:r]
        moves = accumulate((60 * (after - before) for after, before in zip(turned, lengths)), initial=0)
        cues = read_cues(times, tag, [up + move for up, move in zip(ups, moves)])
        parts.append((wins(cues, turned), weight(cues)))
    return np.array(parts)


def move_clock(times, tag, ups, lengths, shift, rng):
    """A whale's part of T and N for each draw of a random clock."""
    parts = []
    while len(parts) < DRAWS:
        extra = rng.choice([-1, 1]) * rng.uniform(600, 7200)
        if abs(shift + extra) >= 600:  # a rehearsal must not land on the true clock
            cues = read_cues(times, tag, [up + extra for up in ups])
            parts.append((wins(cues, lengths), weight(cues)))
    return np.array(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("clall")
    parser.add_argument("--shift", type=float, default=0, help="seconds added to every listener's coming-up times")
    parser.add_argument("--score", action="store_true", help="show the answer on the true clock")
    args = parser.parse_args()
    show = args.score or abs(args.shift) >= 600

    times, ups, lengths = {}, {}, {}
    for tag, clicks in read_clicks(args.clall).items():
        times[tag] = [second for second, _ in clicks]
        stays = find_stays(tag, find_hunts(clicks))
        ups[tag] = [up + args.shift for up, _ in stays]
        lengths[tag] = [length for _, length in stays]
    cues = {tag: read_cues(times, tag, ups[tag]) for tag in DATE}
    print(f"shift {args.shift:g} s\ndate        stays   click / some / silent / unclear    weight" + "    share" * show)
    for date in [*CLOCKS, "all"]:
        tags = [tag for tag in DATE if date in (DATE[tag], "all")]
        seen = [cue for tag in tags for cue in cues[tag]]
        some = sum(cue not in (None, 0, 1) for cue in seen)
        n = sum(weight(cues[tag]) for tag in tags)
        t = sum(wins(cues[tag], lengths[tag]) for tag in tags) if show else 0
        print(f"{date:10}  {len(seen):5}   {seen.count(1):5} / {some:4} / {seen.count(0):6} / {seen.count(None):7}"
              f"   {n:7.4f}" + f"   {t / n if n else np.nan:.4f}" * show)
    if not show:
        return

    z = z_score(t, n)
    print(f"T {t:.4f}   N {n:.4f}   share {t / n:.4f}   z {z:.4f}")
    rng = np.random.default_rng(1996)
    turned = sum(turn_round(times, tag, ups[tag], lengths[tag])[rng.integers(len(ups[tag]), size=DRAWS)] for tag in DATE)
    moved = sum(move_clock(times, tag, ups[tag], lengths[tag], args.shift, rng) for tag in DATE)
    middles, ends = [], []
    for name, (ts, ns) in (("own stays turned round", turned.T), ("clock moved", moved.T)):
        zs = z_score(ts, ns)
        middles.append(np.median(zs))
        ends.append(np.percentile(zs, [2.5, 97.5]))
        p = (1 + np.sum(abs(zs - middles[-1]) >= abs(z - middles[-1]) - 1e-9)) / (DRAWS + 1)
        print(f"{name:22}   p {p:.4f}   median z {middles[-1]:.4f}   95% of z {ends[-1][0]:.4f} to {ends[-1][1]:.4f}   median share {np.median(ts / ns):.4f}")

    grid = np.arange(-150, 151) / 10
    z_at = np.array([z_score(sum(wins(cues[tag], lengths[tag], k) for tag in DATE), n) for k in grid])
    off = abs(z_at - middles[0])
    best = grid[off <= off.min() + 1e-9]
    inside = grid[(z_at >= np.min(ends) - 1e-9) & (z_at <= np.max(ends) + 1e-9)]
    print(f"minutes {best.mean():.2f} (equally near from {best[0]:.1f} to {best[-1]:.1f})   95% interval {inside[0]:.1f} to {inside[-1]:.1f}")


if __name__ == "__main__":
    main()
