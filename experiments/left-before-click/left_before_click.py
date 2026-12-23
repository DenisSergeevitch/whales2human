"""When two companions resume hunting together, had the second whale left the surface before the first click? Read from pressure.

left_before_click.py clall.txt S06 --plan   counts of cases only, no departure is compared with a click
left_before_click.py clall.txt S06          the score

Joint starts follow the rule of #1362, written anew. Prints no click times, depths or single delays. Rules: plan.md. Needs numpy and scipy.
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

DATES = ("sw14_119", "sw15_061", "sw15_078", "sw15_090", "sw15_091")
SILENT, WITHIN, TRAIN, FAST = 300, 600, 10, 2.0     # as in #1362
SURFACE, DEEP, WINDOW = 10.0, 200.0, 120            # m, m, s
SEED = 20261222


def pressure(folder):
    out = {}
    for d in DATES:
        for t in {t for g in cs.SHARED_CLICKS[d] for t in g}:
            files = list(folder.glob(t + "prh*.mat"))
            if files:
                m = loadmat(files[0], variable_names=["p", "fs"])
                out[t] = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
    return out


def left(p, fs, own, surface=SURFACE):
    """Seconds on the tag's own clock when the whale was last above `surface` before the time `own`."""
    up = np.flatnonzero(p[:int(own * fs) + 1] < surface)
    return (up[-1] + 1) / fs if len(up) else np.nan


def joint(clicks, moves=None):
    """Joint starts: date, pair, first click (common clock), second tag, its offset, its first click, its depth there, beside shared clicks."""
    out = []
    for d in DATES:
        for number, g in enumerate(cs.SHARED_CLICKS[d]):
            g = {t: o + (moves(k) if moves else 0) for k, (t, o) in enumerate(g.items())}
            for a, b in combinations(g, 2):
                w = {}
                for t in (a, b):
                    own, z = clicks[t]
                    lo, hi = cs.SPAN.get((d, number, t), (0, np.inf))
                    k = (own >= lo) & (own <= hi)
                    w[t] = own[k] + g[t], z[k]
                begin = max(v[0][0] for v in w.values())
                starts = []
                for t, (when, z) in w.items():
                    many = np.searchsorted(when, when + 60) - np.arange(len(when)) >= TRAIN
                    fresh = np.diff(when, prepend=-np.inf) > SILENT
                    starts += [(when[i], t, z[i]) for i in np.flatnonzero(many & fresh)]
                starts.sort()
                used = set()
                for one, two in zip(starts, starts[1:]):
                    (t0, x, _), (t1, y, depth) = one, two
                    other = w[y][0]
                    if x == y or t1 - t0 > WITHIN or one[:2] in used or t0 - SILENT < begin or ((other >= t0 - SILENT) & (other < t0 - 3)).any():
                        continue
                    used |= {one[:2], two[:2]}
                    both = moves is None and np.abs(cs.shared(w[y][0], w[x][0]) - t1).min(initial=np.inf) < 60
                    out.append((d, (a, b), t0, y, g[y], t1, depth, bool(both)))
    return out


def gone(rows, tags, surface=SURFACE):
    """True where the second whale was last at the surface before the first click."""
    return np.array([left(*tags[y], t1 - o, surface) + o < t0 for _, _, t0, y, o, t1, _, _ in rows])


def verdict(share, low):
    return "the first click is not the cue" if share >= .8 and low >= .5 else "it may be" if share < .5 else "mixed"


def low(v, dates, rng, n=4999):
    by = [v[dates == d] for d in np.unique(dates)]
    return np.quantile([np.mean(np.concatenate([by[k] for k in rng.integers(len(by), size=len(by))])) for _ in range(n)], .05)


def departures(p, fs):
    """Last moments above SURFACE before each passage below DEEP."""
    up, down = np.flatnonzero(p < SURFACE), np.flatnonzero(np.diff((p >= DEEP).astype(int)) == 1) + 1
    k = np.searchsorted(up, down) - 1
    return np.unique(up[k[k >= 0]] + 1) / fs


def followers(clicks, tags):
    """For each dive of one whale whose companion is still up at its first click or left since: when the companion left, from that click."""
    out = []
    for d in DATES:
        for number, g in enumerate(cs.SHARED_CLICKS[d]):
            for x in g:
                for y in g:
                    if x == y or x not in tags or y not in tags:
                        continue
                    lo, hi = cs.SPAN.get((d, number, x), (0, np.inf))
                    own = clicks[x][0]
                    dx, dy = departures(*tags[x]), departures(*tags[y]) + g[y]
                    py, fy = tags[y]
                    for i, leave in enumerate(dx):
                        nxt = dx[i + 1] if i + 1 < len(dx) else np.inf
                        k = np.searchsorted(own, leave)
                        if k == len(own) or own[k] >= nxt or not lo <= leave <= own[k] <= hi:
                            continue
                        at, click = leave + g[x], own[k] + g[x]
                        j = int((at - g[y]) * fy)
                        if not 0 <= j < len(py) - WINDOW * fy or py[j] >= 50:
                            continue                                # companion not recorded, or already diving, when the first whale left
                        later = dy[dy >= at]
                        out.append((d, click - at, (later[0] - click) if len(later) else np.inf))
    return out


def main():
    clicks, tags = cs.read(sys.argv[1]), pressure(Path(sys.argv[2]))
    rows = joint(clicks)
    have = [r for r in rows if r[3] in tags]
    dates = np.array([r[0] for r in have])
    f = followers(clicks, tags)
    if sys.argv[3:] == ["--plan"]:
        print(f"joint starts on the five dates: {len(rows)}, second whale with pressure: {len(have)}, {sum(r[7] for r in have)} of them beside clicks on both lists")
        print("  " + ", ".join(f"{d} {(dates == d).sum()}" for d in DATES))
        print(f"first whale leaves while its companion is up: {len(f)} dives; from leaving to its first click: median {np.median([r[1] for r in f]):.0f} s")
        return
    rng = np.random.default_rng(SEED)
    both = np.array([r[7] for r in have])
    guess = np.array([r[6] / FAST > r[5] - r[2] for r in have])
    v = gone(have, tags)
    share, lower = v.mean(), low(v, dates, rng)
    print(f"left before the first click, by pressure: {v.sum()} of {len(v)} ({share:.0%}, dates resampled at least {lower:.0%})  -> {verdict(share, lower)}")
    print(f"  the same starts by the 2 m/s estimate of #1362: {guess.sum()} of {len(v)}; estimate says gone but pressure does not: {(guess & ~v).sum()}")
    print(f"  beside clicks on both lists {v[both].sum()} of {both.sum()}, others {v[~both].sum()} of {(~both).sum()}")
    print("  by date: " + ", ".join(f"{d} {v[dates == d].sum()} of {(dates == d).sum()}" for d in DATES))
    for s in (5, 25, 50):
        print(f"  surface taken as above {s} m: {gone(have, tags, s).sum()} of {len(v)}")
    luck = []
    for _ in range(999):
        r = [q for q in joint(clicks, lambda k: rng.choice([-1, 1]) * rng.uniform(1200, 5400) if k else 0) if q[3] in tags]
        q = gone(r, tags)
        luck.append((len(q), q.sum(), len(q) - q.sum()))
    luck = np.array(luck)
    for name, got, n in zip(("joint starts", "left before the first click", "left after it"), (len(v), v.sum(), (~v).sum()), luck.T):
        print(f"  {name:28s} {got:3d}, by luck {n.mean():4.1f}, as many in {(1 + (n >= got).sum()) / 1000:.3f}")
    print(f"second reading: {len(f)} dives of one whale while its companion was still up")
    wait, lag = np.array([r[1] for r in f]), np.array([r[2] for r in f])
    print(f"  companion left before the first click {(lag < 0).sum()}, in the {WINDOW} s before it {((lag < 0) & (lag >= -np.minimum(WINDOW, wait))).sum()}, in the {WINDOW} s after it {((lag >= 0) & (lag < WINDOW)).sum()}, later or never {(lag >= WINDOW).sum()}")


if __name__ == "__main__":
    main()
