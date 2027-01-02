"""Do six click lists of S429C from the Azores hold the buzzes that others counted there, and is a gap in them a buzz?

python3 -I azores.py CLALL AZORES [azores.csv]

CLALL is clall.txt (S429C), AZORES is the text export of Pangaea 964726 (S340A): buzzes counted by its authors, and the mean depth,
for every half minute of a dive. Both collections have a tag on the same six days. A half minute is laid over the click list by depth:
one shift for the tag, then up to 90 s for each dive, because the table gives its times to the minute. Only half minutes whose depths
agree within 15 m count. As a check of the place the table is also moved by up to two minutes. A rapid run is five or more gaps in a row
under 0.2 s, as in holds.py. Needs NumPy and pandas, takes ten seconds.
"""
import csv
import hashlib
import io
import sys

import numpy as np
import pandas as pd

TABLE = "48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54"
PAIRS = {"2018_11": "sw18_292a", "2019_12": "sw19_088a", "2019_5": "sw19_137a", "2019_6": "sw19_158a", "2019_7": "sw19_160a", "2019_8": "sw19_163a"}
LONG, FAST = 5, .2                       # as in holds.py
COLUMNS = ("recording", "buzzes_counted", "rapid_runs", "halves_with_buzz", "placed", "touch_run", "touch_run_10s_margin", "other_halves", "other_touch_run",
           "gap_5s_with_buzz", "gap_5s_other", "gaps_5_to_20s", "gaps_in_halves_with_buzz")
SHIFTS = (-120, -60, -30, -20, -10, 0, 10, 20, 30, 60, 120)


def runs(t):
    edges = np.flatnonzero(np.diff(np.r_[0, np.diff(t) < FAST, 0].astype(int)))
    return np.array([(t[a], t[b]) for a, b in zip(edges[::2], edges[1::2]) if b - a >= LONG]).reshape(-1, 2)


def place(g, t, z):
    """When does each half minute of the table begin on the clock of the list, and how far apart are the two depths there?"""
    sec = np.arange(int(t[-1]) + 60.)
    depth = np.interp(sec, t, z)                                       # straight lines between clicks, none across a minute without one
    k = np.clip(np.searchsorted(t, sec), 1, len(t) - 1)
    depth[(t[k] - t[k - 1] > 60) | (sec < t[0]) | (sec > t[-1])] = np.nan
    total, lost = np.r_[0, np.cumsum(np.nan_to_num(depth))], np.r_[0, np.cumsum(np.isnan(depth))]

    def off(at, want):
        i = np.round(at).astype(int)
        fine = (i >= 0) & (i + 30 < len(sec))
        i = np.where(fine, i, 0)
        return np.where(fine & (lost[i + 30] == lost[i]), np.abs((total[i + 30] - total[i]) / 30 - want), np.nan)

    clock, want = (g.when - g.when.iloc[0]).dt.total_seconds().to_numpy(float), g.z.to_numpy(float)
    start, dives = np.empty(len(g)), [q.index.to_numpy() for _, q in g.groupby("dive")]
    for q in dives:                                                    # the rows of a dive follow each other every 30 s
        start[q] = 30. * np.arange(len(q)) + np.median(clock[q] - 30 * np.arange(len(q)))
    deep = want > 100

    def score(shift):
        d = off(start[deep] + shift, want[deep])
        return np.nanmedian(d) if np.isfinite(d).sum() > deep.sum() / 2 else np.inf

    at = start + min(np.arange(-14400, 21600, 5.), key=score)
    for q in dives:
        def miss(shift):
            d = off(at[q] + shift, want[q])
            return np.nanmean(d) if np.isfinite(d).sum() >= 5 else np.inf
        best = min(range(-90, 91), key=lambda s: (miss(s), abs(s)))
        at[q] += best if np.isfinite(miss(best)) else 0
    return at, off(at, want)


def main(clicks, table, write=None):
    data = open(table, "rb").read()
    assert hashlib.sha256(data).hexdigest() == TABLE, "another version of the table"
    a = pd.read_csv(io.StringIO(data.decode().split("*/\n", 1)[1]), sep="\t")
    a = a.iloc[:, [0, 1, 4, 9, 10, 11, 12, 13]].set_axis(["event", "when", "index", "dive", "phase", "seconds", "buzzes", "z"], axis=1)
    a["when"] = pd.to_datetime(a.when)
    d = pd.read_csv(clicks, sep=" ", header=0, names=["row", "sss", "tag", "z"], usecols=["sss", "tag", "z"], dtype={"tag": "category"})
    out, moved = [], {s: np.zeros(2, int) for s in SHIFTS}
    for whale, tag in PAIRS.items():
        g = a[(a.event == "Pmacrocephalus_" + whale) & (a.seconds == 30)].sort_values("index").reset_index(drop=True)
        c = d[d.tag == tag].sort_values("sss", kind="stable")
        t, z = c.sss.to_numpy(float), c.z.to_numpy(float)
        at, off = place(g, t, z)
        r, near, buzz = runs(t), off < 15, g.buzzes.to_numpy() > 0
        hunt = near & ((g.phase == "Bottom").to_numpy() | buzz)
        hit = {m: np.array([((r[:, 0] < x + 30 + m) & (r[:, 1] > x - m)).any() for x in at]) for m in (0, 10)}
        i, k = np.clip(np.searchsorted(t, at) - 1, 0, None), np.clip(np.searchsorted(t, at + 30), None, len(t) - 1)
        quiet = np.array([np.diff(t[p:q + 1]).max(initial=0) for p, q in zip(i, k)])           # the longest gap that touches the half minute
        gap = np.flatnonzero((np.diff(t) >= 5) & (np.diff(t) <= 20))                           # gaps of 5 to 20 s, by their middle
        mid = (t[gap] + t[gap + 1]) / 2
        for shift in SHIFTS:
            inside = [w[0] for w in (np.flatnonzero(hunt & (at + shift <= m) & (m < at + shift + 30)) for m in mid) if len(w)]
            moved[shift] += len(inside), sum(buzz[w] for w in inside)
            if not shift:
                gaps = len(inside), int(sum(buzz[w] for w in inside))
        out.append((int(g.buzzes.sum()), len(r), int(buzz.sum()), int((buzz & near).sum()), *(int((buzz & near & hit[m]).sum()) for m in (0, 10)), int((hunt & ~buzz).sum()), int((hunt & ~buzz & hit[0]).sum()),
                    int((buzz & near & (quiet >= 5)).sum()), int((hunt & ~buzz & (quiet >= 5)).sum()), *gaps))
        x = out[-1]
        print(f"{tag}: {x[0]} buzzes counted, {x[1]} rapid runs on the list. {x[3]} of {x[2]} half minutes with a buzz placed, {x[4]} of them touch a rapid run ({x[5]} with 10 s more on both sides), {x[8]} a gap of 5 s or more. "
              f"{x[6]} others of the hunt: {x[7]} and {x[9]}. Gaps of 5 to 20 s: {x[10]}, {x[11]} of them in a half minute with a buzz. Depths differ by {np.nanmedian(off):.0f} m in the middle")
    s = np.sum(out, axis=0)
    print(f"all six: {s[0]} buzzes counted, {s[1]} rapid runs. With a buzz {s[4]} of {s[3]} half minutes touch a rapid run ({s[5]} with the margin), without one {s[7]} of {s[6]}. Gap of 5 s or more: {s[8]} of {s[3]} and {s[9]} of {s[6]}")
    print(f"gaps of 5 to 20 s in the hunt: {s[10]}, {s[11]} of them ({s[11] / s[10]:.0%}) in a half minute with a buzz, which are {s[3] / (s[3] + s[6]):.0%} of the half minutes")
    print("the same share with the table moved by some seconds:", ", ".join(f"{k:+d} s {b / n:.0%}" for k, (n, b) in moved.items()))
    if write:
        with open(write, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([COLUMNS, *((tag, *x) for tag, x in zip(PAIRS.values(), out))])


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or "--help" in sys.argv:
        sys.exit(__doc__)
    main(*sys.argv[1:])
