"""Reviewer's program for the fin whale duet study, written from the text of plan.md, not from duet.py.

usage: python3 -I check2.py NOTES_CSV [WORLDS]
Counts, pull, chance level (tracks moved in time), day range, and the count of different intervals behind the rows.
"""
import csv, sys
from datetime import datetime, timezone
import numpy as np

SPEED = 1.5


def read(path):
    whales, now = [], []
    for r in csv.DictReader(open(path)):
        t = datetime.fromisoformat(r["time_utc"]).replace(tzinfo=timezone.utc).timestamp()
        p = [t, (float(r["lon"]) + 159.95) * 102.75, (float(r["lat"]) - 22.55) * 110.75]
        if now and (t < now[-1][0] or t - now[-1][0] > 2400 or np.hypot(p[1] - now[-1][1], p[2] - now[-1][2]) > 3):
            whales.append(np.array(now))
            now = []
        now.append(p)
    return whales + [np.array(now)]


def rhythm(t):
    """Usual length of every interval (step 3); 0 where there is none."""
    gap = np.diff(t)
    song = (gap >= 8) & (gap <= 40)
    out = np.zeros(len(gap))
    edge = np.flatnonzero(np.diff(np.r_[0, song.astype(int), 0]))
    for a, b in zip(edge[::2], edge[1::2]):          # each unbroken run of song intervals
        for k in range(a, b):
            near = [gap[k + s] for s in (-8, -6, -4, -2, 2, 4, 6, 8) if a <= k + s < b]
            if len(near) >= 4:
                out[k] = np.median(near)
    return out


def rows(whales, base, move, near=3, far=40):
    """Steps 2 to 5. One row: listener, interval, singer, place, shift. Tracks moved by `move` seconds."""
    got = []
    a = np.array([w[0, 0] for w in whales]) + move
    z = np.array([w[-1, 0] for w in whales]) + move
    for i, me in enumerate(whales):
        if not base[i].any():
            continue
        t = me[:, 0] + move[i]
        shift = np.diff(me[:, 0]) - base[i]
        use = np.flatnonzero((base[i] > 0) & (abs(shift) <= 5))
        for j in np.flatnonzero((a < z[i] + 60) & (z > a[i] - 60)):
            if j == i:
                continue
            s = whales[j][:, 0] + move[j]
            d = np.hypot(np.interp(s, t, me[:, 1]) - whales[j][:, 1], np.interp(s, t, me[:, 2]) - whales[j][:, 2])
            ok = (d >= near) & (d < far) & (s >= t[0] - 60) & (s <= t[-1] + 60)
            if not ok.any() or not len(use):
                continue
            arrive = np.sort(s[ok] + d[ok] / SPEED)
            wait = np.r_[arrive, np.inf][np.searchsorted(arrive, t[use])] - t[use]
            h = wait < base[i][use]
            k = use[h]
            if len(k):
                got.append(np.column_stack([np.full(len(k), i), k, np.full(len(k), j), wait[h] / base[i][k], shift[k],
                                            np.floor(t[k] / 86400)]))
    return np.concatenate(got)


def pull(r):
    A = np.column_stack([np.ones(len(r)), np.cos(2 * np.pi * r[:, 3]), np.sin(2 * np.pi * r[:, 3])])
    return np.linalg.lstsq(A, r[:, 4], rcond=None)[0][1:]


if __name__ == "__main__":
    whales = read(sys.argv[1])
    worlds = int(sys.argv[2]) if len(sys.argv) > 2 else 999
    base = [rhythm(w[:, 0]) for w in whales]
    usable = sum(((b > 0) & (abs(np.diff(w[:, 0]) - b) <= 5)).sum() for w, b in zip(whales, base))
    r = rows(whales, base, np.zeros(len(whales)))
    v = pull(r)
    R = np.hypot(*v)
    one = len(np.unique(r[:, :2], axis=0))
    print(f"tracks {len(whales)}, notes {sum(map(len, whales))}, intervals with a usual length {sum((b > 0).sum() for b in base)}, within 5 s {usable}")
    print(f"rows {len(r)}, different intervals {one} ({one / usable:.3f} of the usable ones), listeners {len(np.unique(r[:, 0]))}, "
          f"pairs {len(np.unique(np.sort(r[:, [0, 2]], axis=1), axis=0))}, days {len(np.unique(r[:, 5]))}")
    print(f"pull {R:.3f} s (cos {v[0]:+.3f}, sin {v[1]:+.3f})")
    rng = np.random.default_rng(777)
    days = np.unique(r[:, 5])
    part = [r[r[:, 5] == d] for d in days]
    less = [np.hypot(*pull(np.concatenate(part[:k] + part[k + 1:]))) for k in range(len(days))]
    q = int(np.argmin(less))
    boot = [np.hypot(*pull(np.concatenate([part[k] for k in rng.integers(0, len(days), len(days))]))) for _ in range(2000)]
    print(f"days drawn again: 95% point {np.quantile(boot, .95):.3f}")
    c, cd = [], []
    for _ in range(worlds):
        w = rows(whales, base, rng.integers(-600, 601, len(whales)).astype(float))
        c.append(np.hypot(*pull(w)))
        cd.append(np.hypot(*pull(w[w[:, 5] != days[q]])))
    c, cd = np.array(c), np.array(cd)
    print(f"link cut, {worlds} worlds: median {np.median(c):.3f}, 95% {np.quantile(c, .95):.3f}, 99% {np.quantile(c, .99):.3f}, "
          f"p {(1 + (c >= R).sum()) / (worlds + 1):.3f}")
    print(f"without {datetime.fromtimestamp(days[q] * 86400, timezone.utc).date()}: {less[q]:.3f}, p {(1 + (cd >= less[q]).sum()) / (worlds + 1):.3f}")
