"""Are the silences in the click lists real, and do click times and depths give the time at the surface? Compared with pressure records.

surface_time.py clall.txt S06          silences, the estimate, and what a clicking or silent companion is doing. No stay is split by companion
surface_time.py clall.txt S06 --score  the score with stays read from pressure, on the tags that have a record

S06 is the folder with the files sw*prh*.mat. Needs scipy.
"""
import sys
from pathlib import Path

import numpy as np
from companion_wait import CLOCKS, SPEED, both, hunts, minutes, read, state, stays, true_clock, verdict
from scipy.io import loadmat


def pressure(folder):
    """Depth record and samples per second of every tag."""
    for file in sorted(Path(folder).glob("sw*prh*.mat")):
        m = loadmat(file, squeeze_me=True, variable_names=["p", "fs"])
        # The click table calls this Dominica tag sw16_134ad. Its own sw16_134a is a whale off Norway.
        yield file.name[:9].replace("sw16_134a", "sw16_134ad"), (np.asarray(m["p"], float), float(m["fs"]))


def at_surface(p, fs, a, b):
    """First and last second above 5 m between two moments, or None."""
    a = max(a, 0)
    top = np.flatnonzero(p[int(a * fs):int(b * fs)] < 5)
    return (a + top[0] / fs, a + top[-1] / fs) if len(top) else None


def percentiles(name, v):
    print(f"  {name:42s}", np.percentile(v, [5, 25, 50, 75, 95]).round(2))


def compare(lists, records):
    rows, count, holes = [], {True: [0, 0], False: [0, 0]}, {True: [], False: []}
    for tag in sorted(records.keys() & lists.keys()):
        (t, z), (p, fs), scored = lists[tag], records[tag], tag[:8] in CLOCKS
        for k in np.flatnonzero(np.diff(t) >= 3600):
            holes[scored].append((p[int((t[k] + 600) * fs):int((t[k + 1] - 600) * fs)] > 200).sum() / fs >= 600)
        first, last = hunts(t, z)
        for a, b in zip(last[:-1], first[1:]):
            if b - a < 3600 and b * fs < len(p):
                found = at_surface(p, fs, a, b)
                count[scored][0] += 1
                count[scored][1] += found is not None
                if found and not scored:
                    za, zb = z[np.searchsorted(t, [a, b])]
                    rows.append((za / (found[0] - a), zb / (b - found[1]), (found[1] - found[0]) / 60, (b - a - (za + zb) / SPEED) / 60))
    for scored, name in ((False, "other dates"), (True, "dates of the score")):
        print(f"{name}: the whale came up in {count[scored][1]} of {count[scored][0]} silences of 5 to 60 min between hunts, "
              f"and dived for 10 min below 200 m in {sum(holes[scored])} of {len(holes[scored])} gaps of an hour or more")
    up, down, real, guess = np.array(rows).T
    print(f"{len(rows)} stays on other dates, percentiles 5/25/50/75/95")
    percentiles("climb after the last click, m/s", up)
    percentiles("descent to the first click, m/s", down)
    percentiles("minutes at the surface, from pressure", real)
    percentiles(f"estimate at {SPEED} m/s minus pressure, min", guess - real)
    print(f"  estimate within one minute: {(np.abs(guess - real) < 1).mean():.0%}")
    depth = {1: [], 0: []}
    for date, i, table in stays(lists):
        for j in CLOCKS[date].keys() - {i}:
            if date + j in records:
                p, fs = records[date + j]
                when = table[0] + CLOCKS[date][i] - CLOCKS[date][j]
                for w, s in zip(when, state(lists[date + j][0], when)):
                    if s in depth and w * fs < len(p):
                        depth[s].append(p[int(w * fs)])
    print("depth of a companion when the listener comes up, m, percentiles 5/25/50/75/95")
    for s, name in ((1, "clicking"), (0, "silent")):
        percentiles(f"{name}, {len(depth[s])} moments, {(np.array(depth[s]) < 10).sum()} above 10 m", depth[s])


def score(lists, records):
    whales = []
    for date, i, table in stays(lists):
        if date + i in records:
            p, fs = records[date + i]
            found = [at_surface(p, fs, up - 300, up + 60 * stay + 300) if (up + 60 * stay) * fs < len(p) else None for up, stay in table[:2].T]
            whales.append((date, i, np.array([(a, (b - a) / 60) for a, b in filter(None, found)]).reshape(-1, 2).T))
    found = both(lists, whales, true_clock, np.random.default_rng(3))
    print(len(whales), "tags,", sum(t.shape[1] for *_, t in whales), "stays from pressure: share {:.2f}, chance {:.2f}, p {:.3f} / {:.3f}".format(*verdict(found)))
    print("clicking companions add {:+.1f} min, 95% interval {:+.1f} to {:+.1f}".format(*minutes(lists, whales, true_clock, found)))


if __name__ == "__main__":
    known = dict(pressure(sys.argv[2]))
    clicks = read(sys.argv[1], known.keys() | {date + i for date, own in CLOCKS.items() for i in own})
    (score if "--score" in sys.argv else compare)(clicks, known)
