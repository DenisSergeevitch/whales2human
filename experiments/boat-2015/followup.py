"""Post hoc checks from the #4620 review. Keep the opening search separate."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from itertools import repeat
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from check import match

MODES = ("main", "tight", "fixed")


def compare(record, groups):
    i, first, boat = record
    pooled = {key: train for group in groups.values() for key, train in group.items()}
    if len(pooled) != sum(map(len, groups.values())):
        raise ValueError("two windows share a tag and start")
    fits = check.fit_windows(boat, pooled)
    # Compete with every other window, even one from the same dive.
    panels = {**groups, "all": pooled} if len(groups) > 1 else groups
    rows = []
    for delay, panel in panels.items():
        for mode, r, fit, run in check.search(first, boat, panel, fits, MODES):
            rows.append((delay, mode, r, fit, run))
    return rows


def replay(root, year, groups):
    stamps, trains, flags = check.boats(root, year)
    records = []
    for i, boat in trains.items():
        if match.eligible(boat) and not flags[i]:
            records.append((i, stamps[i] + timedelta(seconds=boat[1][0]), boat))
        else:
            print(year, "excluded", i, len(boat[0]), sorted(flags[i]))
    print(year, "files and days", len(records), len({dt.date() for _, dt, _ in records}))
    counts, links = defaultdict(Counter), defaultdict(list)
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = pool.map(compare, records, repeat(groups), chunksize=3)
        for (i, first, boat), rows in zip(records, results):
            for delay, mode, r, fit, run in rows:
                panel = "tag days" if first.date() in check.DAY.values() else "other days"
                key = mode, panel, "later" if delay in (600, 1200, 1800, 2400) else delay
                counts[key].update(searches=1, enough=int(5 * r.hits >= 3 * len(boat[0])),
                                   timing=int(r.timing), wrong=int(r.timing and not r.same_date))
                if r.linked():
                    links[key].append(i)
                if r.timing or (year == 2015 and i == 27):
                    print(year, i, delay, mode, *r.winner, len(boat[0]), r.hits,
                          r.next_dive, r.reversed, *fit[1:], f"{r.error:+.3f}", *run, r.linked())
    for key, c in counts.items():
        print(year, *key, dict(c), "linked", links[key])
    return trains


def unrounded_fit(b, t):
    """Refit retained seconds on the same shift grid without rounding either series."""
    best = {}
    last = 600 * 200
    for k in sorted(range(-16, 17), key=lambda k: (abs(k), k)):
        diff = (t[:, None] - b * (1 + k / 4000)).ravel() * 200
        # Each pair votes for an inclusive range of integer shifts. Allow
        # 1e-8 tick at either edge for subtraction of absolute timestamps.
        for mode, radius in (("main", 6), ("tight", 3)):
            lo = np.ceil(diff - radius - 1e-8).astype(int).clip(0, last + 1)
            hi = (np.floor(diff + radius + 1e-8).astype(int) + 1).clip(0, last + 1)
            votes = np.bincount(lo, minlength=last + 2) - np.bincount(hi, minlength=last + 2)
            scores = votes[:-1].cumsum()
            shift = int(scores.argmax())
            if mode not in best or scores[shift] > best[mode][0]:
                best[mode] = int(scores[shift]), k, shift
        if k == 0:
            best["fixed"] = best["main"]
    return best


def sensitivity(boat, groups):
    key = "090c", 12980 + 1200
    target = groups[1200][key]
    b = boat[1] - boat[1][0]
    t = target[1] - key[1]
    fits = match.fit(boat[0] - boat[0][0], match.ticks(target[0] - key[1] * 1000))
    for mode, (_, k, shift) in fits.items():
        error = np.abs(t[:, None] - b * (1 + k / 4000) - shift / 200)
        print("unrounded at original fit", mode, (error <= (0.015 if mode == "tight" else 0.030)).sum())
    forward, reverse = {}, {}
    for group in groups.values():
        for window, train in group.items():
            t = train[1] - window[1]
            forward[window] = unrounded_fit(b, t)
            reverse[window] = unrounded_fit(b[-1] - b[::-1], t)
    for mode in MODES:
        winner = max(forward, key=lambda w: forward[w][mode][0])
        rival = max(v[mode][0] for w, v in forward.items() if w != winner)
        back = max(v[mode][0] for v in reverse.values())
        print("unrounded refit", mode, *winner, *forward[winner][mode], rival, back)


def main(root):
    groups, _, _ = check.windows(root, range(0, 3000, 600))
    print("windows by delay", {d: len(group) for d, group in groups.items()})
    replay(root, 2016, {0: groups[0]})
    trains = replay(root, 2015, groups)
    sensitivity(trains[27], groups)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
