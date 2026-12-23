"""Usage: python3 -I experiments/in_step_posthoc.py DATA_DIR [--procs N]

Checks for T-1099 added after its scored run; none enters a reading. Imports in_step.py, which stays unchanged.
1. Joint starts by finer lags: observed, expected from the last rounds alone, hazard ratio.
2. Could both whales have reacted to a third one? The same ratios with and without a third start in the 2 s before.
3. The fastest starts by listening direction, by cohort and without the date with the most starts.
4. Other descriptions of the past: also the time since the end of the others' last coda and which whale led the last
   round by how much; also how much both sides called in the 30 s before; only silences of the same bout.
5. The pull if silences are followed beyond the others' first start of the current round, where joining can fake one.
"""

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import in_step as m

FINE = (0, 0.05, 0.1, 0.15, 0.3, 0.5, 0.75, 1, 2, 3, np.inf)
BEFORE = 2.0  # s in which a third whale's start could have set off both
BOUT = 30.0  # s; recent calling, and the pause that ends a bout


def past(s, r, use=None):
    f = m.Clock(s, np.ones(len(s.date), bool) if use is None else use, s.offsets).forecast
    return np.column_stack([m.own_clock(s, r, f), m.others_clock(s, r, f)])


def expected(r, X, beta):
    """Expected starts in each column of X if its coefficients were 0, from the other terms alone."""
    eta, first = X @ beta, np.flatnonzero(np.diff(r["start"], prepend=-1))
    size = np.diff(np.append(first, len(X)))
    w = np.exp(eta - np.repeat(np.maximum.reduceat(eta, first), size))
    return w / np.repeat(np.add.reduceat(w, first), size)


def by_lag(ce, s, r, now, P):
    """(observed, expected, log hazard ratio) of every column of now."""
    beta = m.fit(ce, np.column_stack([now, P]), r)[0]
    k = now.shape[1]
    w = expected(r, P, beta[k:])
    return now[r["is_start"]].sum(0), w @ now, beta[:k]


def third(s, r):
    """Did a third whale start in the BEFORE seconds up to now, other than the latest start of the current round?"""
    out = np.zeros(len(r["t"]), bool)
    for v in np.unique(s.d.view):
        for who in np.unique(s.d.listener[s.d.view == v]):
            k = np.flatnonzero((s.d.view[r["silence"]] == v) & (s.d.listener[r["silence"]] == who))
            t, one = r["t"][k], s.d.views[v]
            if one["family"] == m.FAMILIES[0]:  # every other whale is a possible cue: count all but the latest
                x = s.d.start[one["slice"]]
                n = np.searchsorted(x, t, "right") - np.searchsorted(x, t - BEFORE, "right") - 1
            else:
                x = one["third"][who]
                n = np.searchsorted(x, t, "right") - np.searchsorted(x, t - BEFORE, "right")
            out[k] = n > 0
    return out


def richer(s, r):
    """Time since the end of the others' last coda of the last round, and the listener's offset to it by time."""
    i, ends = r["silence"], np.full(len(s.begin), np.nan)
    for j, t in enumerate(s.last):
        if np.isfinite(t):
            cut = s.d.of(j, "slice")
            ends[j] = t + s.d.dur[cut][np.searchsorted(s.d.start[cut], t)]
    since, offset = r["t"] - ends[i], np.nan_to_num(s.offset[i])
    late = r["t"] - s.begin[i]
    lead = [offset * ((late > a) & (late <= b)) for a, b in ((0, 3), (3, 4), (4, 5), (5, 6), (6, 9))]
    return np.column_stack([m.bins(since, m.SINCE), *lead, *(np.abs(x) for x in lead)]).astype(float)


def left_out(ce, s, r, columns, P, numbers):
    """Values of numbers(log hazard ratios) without one date at a time."""
    date, out = s.date[r["silence"][r["is_start"]]], []
    for x in np.unique(date):
        k = (date != x)[r["start"]]
        out.append(numbers(m.fit(ce, np.column_stack([columns, P])[k], m.pick(r, date != x))[0]))
    return np.array(out)


def recent(s):
    """Per silence: logarithms of the listener's and of the others' starts in the BOUT seconds before its last round."""
    out = np.empty((len(s.begin), 2))
    for i, t in enumerate(s.begin):
        for k, x in enumerate((s.own[s.who[i]], s.d.start[s.d.of(i, "slice")])):
            out[i, k] = np.log1p(np.searchsorted(x, t - m.ROUND) - np.searchsorted(x, t - BOUT))
    return out


def bouts(s):
    """A number per silence, the same for silences of one listener without a pause of BOUT seconds between them."""
    pauses = {w: np.append(0, np.cumsum(np.diff(x) >= BOUT)) for w, x in s.own.items()}
    names = [(w, pauses[w][k]) for w, k in zip(s.who, s.at, strict=True)]
    number = {x: i for i, x in enumerate(sorted(set(names)))}
    return np.array([number[x] for x in names])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    ce = m.parent(args.data)
    views, parents, clear, _ = ce.load(args.data)
    s = m.Rounds(ce.Data(m.screened(ce, views, parents, clear)))

    for name, strict in (("only pairs told apart by pulse interval", True), ("all pairs", False)):
        r = m.risk_rows(s, strict=strict)
        P, now = past(s, r), m.current(r, FINE)
        O, E, b = by_lag(ce, s, r, now, P)
        se = m.spread(left_out(ce, s, r, now, P, lambda beta: beta[: len(FINE) - 1]))
        print(f"== 1. Joint starts by lag, {name}, given everything about the last rounds")
        for k, (lo, hi) in enumerate(itertools.pairwise(FINE)):
            print(f"  {lo}-{hi} s: {O[k]:.0f} starts, {E[k]:.1f} expected, HR {m.ratio(b[k], se[k])}")
        k = FINE.index(1)
        print(f"  within 1 s: {O[:k].sum():.0f} starts, {E[:k].sum():.1f} expected")

        near, other = third(s, r), m.current(r, m.FAST)
        split = np.column_stack([other[:, :2] * ~near[:, None], other[:, :2] * near[:, None], other[:, 2:], near])
        O, E, b = by_lag(ce, s, r, split, P)
        se = m.spread(left_out(ce, s, r, split, P, lambda beta: beta[:4]))
        print(f"== 2. A third whale in the {BEFORE:.0f} s before? {name}")
        for k, what in enumerate(("no third start, 0-0.15 s", "no third start, 0.15-1 s", "third start, 0-0.15 s",
                                  "third start, 0.15-1 s")):  # fmt: skip
            print(f"  {what}: {O[k]:.0f} starts, {E[k]:.1f} expected, HR {m.ratio(b[k], se[k])}")

    print("== 3. The fastest starts, only pairs told apart by pulse interval")
    r = m.risk_rows(s, strict=True)
    family = np.array([s.d.of(i, "family") for i in range(len(s.date))])
    dates, sizes = np.unique(s.date[r["silence"][r["is_start"]]], return_counts=True)
    parts = {f: family == f for f in m.FAMILIES} | {c: s.cohort == c for c in ce.ANCHORS}
    parts[f"without {dates[sizes.argmax()]}"] = s.date != dates[sizes.argmax()]
    for name, keep in parts.items():
        b, left = m.jackknife("fast", args.procs, ce, s, r, keep)
        se = m.spread(left)
        q = m.pick(r, keep[r["silence"][r["is_start"]]])
        O, E, _ = by_lag(ce, s, q, m.current(q, m.FAST), past(s, q, keep))
        print(f"  {name}: HR 0-0.15 s {m.ratio(b[0], se[0])}, {O[0]:.0f} starts against {E[0]:.1f}; 0.15-1 s "
              f"{m.ratio(b[1], se[1])}, {O[1]:.0f} against {E[1]:.1f}")  # fmt: skip

    print("== 4. Other descriptions of the past, all pairs, HR 0-1 s")
    r = m.risk_rows(s)
    whole, P, bout = np.ones(len(r["t"]), bool), past(s, r), bouts(s)
    same = bout[r["silence"]] == bout[r["silence"][r["is_start"]]][r["start"]]
    ended, called = np.column_stack([P, richer(s, r)]), np.column_stack([P, recent(s)[r["silence"]]])
    for name, X, keep in (
        ("step 4", P, whole),
        ("also the end of the others' last coda, and who led by how much", ended, whole),
        ("also how often both sides called in the 30 s before", called, whole),
        ("only silences of the same bout, step 1", P[:, :0], same),
        ("only silences of the same bout, step 4", P, same),
    ):
        q = {k: x[keep] for k, x in r.items()}
        now, X = m.current(q), X[keep]
        b = m.fit(ce, np.column_stack([now, X]), q)[0][0]
        print(f"  {name}: {m.ratio(b, m.spread(left_out(ce, s, q, now, X, lambda beta: beta[:1]))[0])}")

    s.first = np.full(len(s.first), np.inf)
    pulls = [m.Clock(s, s.date != x, s.offsets).pull for x in ("", *np.unique(s.date))]
    half = 1.96 * m.spread(np.array(pulls[1:]))
    print(
        f"== 5. Pull without stopping at the others' start: {pulls[0]:+.3f} ({pulls[0] - half:+.3f} to {pulls[0] + half:+.3f})"
    )
    rhythm = s.whole[s.d.event & (s.whole < m.FAR)]
    print(f"Median time between two starts of a listener (below {m.FAR:.0f} s): {np.median(rhythm):.2f} s")


if __name__ == "__main__":
    main()
