"""T-4933. Conditional upper tails for whole-date assignments."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from statistics import mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import panel

UNIT = 10**6


@lru_cache(None)
def numerator(radius):
    """Outward odds, rounded outward again as assignment probabilities."""
    assert 0 <= radius <= F(202, 100)
    value = term = F(1)
    for j in range(1, 13):
        term *= radius/j
        value += term
    odds = value + term*radius/13/(1-radius/14)
    return -((-UNIT*odds/(1+odds))//1)


def distribution(weights, probs):
    values = [1]
    denom = 1
    for d, p in zip(weights, probs, strict=True):
        if d:
            nxt = [0]*(len(values)+d)
            for j, w in enumerate(values):
                nxt[j] += w*(UNIT-p)
                nxt[j+d] += w*p
            values = nxt
            denom *= UNIT
    assert sum(values) == denom
    return values, denom


def upper(delta, probs):
    values, denom = distribution([abs(x) for x in delta], probs)
    threshold = sum(-v for v in delta if v < 0)
    return F(sum(values[threshold:]), denom)


def difference(d):
    obs, alt = d.ordered()
    return sum(obs.late)-sum(alt.late)


def lead(d):
    obs, alt = d.ordered()
    return obs.trend-alt.trend


def describe(label, pairs, prefix=False):
    n = x = y = days = 0
    weeks = set()
    for d in pairs:
        obs, alt = d.ordered()
        mask = d.prefix if prefix else [True]*d.n
        if not any(mask):
            continue
        days += 1
        weeks.add(d.week)
        n += sum(mask)
        x += sum(v for v, ok in zip(obs.late, mask) if ok)
        y += sum(v for v, ok in zip(alt.late, mask) if ok)
    out = f"{(x-y)/(6*n):+.9f}" if n else "NA"
    print(label, days, len(weeks), n, x, y, 6*n, out)


def intervals(pairs):
    by_week = defaultdict(lambda: [0, 0])
    for d in pairs:
        by_week[d.week][0] += difference(d)
        by_week[d.week][1] += 6*d.n
    weeks = np.array([by_week[k] for k in sorted(by_week)])
    minus = weeks.sum(axis=0)-weeks
    rng = np.random.default_rng(4910)
    ix = rng.integers(0, len(weeks), size=(9999, len(weeks)))
    draws = weeks[ix].sum(axis=1)
    return np.percentile(draws[:, 0]/draws[:, 1], [2.5, 97.5]), minus[:, 0]/minus[:, 1]


def report(pairs, dates=False):
    print("group dates weeks directions actual paired possible difference")
    describe("all", pairs)
    seasons = sorted({d.year for d in pairs})
    for year in seasons:
        describe(str(year), [d for d in pairs if d.year == year])
    describe("earlier-control", [d for d in pairs if d.shift < 0])
    describe("later-control", [d for d in pairs if d.shift > 0])
    describe("up-to-60s", [d for d in pairs if d.duration <= 6000])
    describe("over-60s", [d for d in pairs if d.duration > 6000])
    describe("no-nearby-mark", [d for d in pairs if not d.neighbour])
    describe("early-count-thresholds", pairs, prefix=True)
    changes = list(map(difference, pairs))
    print("dates with lower, equal, higher count", sum(v < 0 for v in changes),
          changes.count(0), sum(v > 0 for v in changes))
    print("equal-date mean", f"{float(mean(F(difference(d), 6*d.n) for d in pairs)):+.9f}")
    interval, minus = intervals(pairs)
    print("week resampling 95% range", *(f"{z:+.9f}" for z in interval))
    print("omitting one week", f"{min(minus):+.9f}", f"{max(minus):+.9f}")
    for scale in (0, 1, 2):
        probs = [numerator(scale*d.radius()) for d in pairs]
        result = upper(changes, probs)
        print("R multiplier, p upper bound", scale, f"{float(result):.12f}")
        if scale == 1:
            primary = result
            prior = upper(list(map(lead, pairs)), probs)
    directions = sum(d.n for d in pairs)
    print("lead net change, possible, p upper bound", sum(map(lead, pairs)), 3*directions,
          f"{float(prior):.12f}")
    obs, alt = zip(*(d.ordered() for d in pairs))
    early = sum(s.prompt for s in obs)
    control = sum(s.prompt for s in alt)
    n = 3*directions
    print("prompt actual, paired, possible", early, control, n)
    print("prompt observed, erased, filled", *(f"{(x-control)/n:+.9f}" for x in (early, 0, n)))
    print("both extreme edits leave histories and late outcomes unchanged")
    if len(seasons) == 2:
        checks = {
            "support": directions >= 300 and len(minus) >= 12,
            "tail": primary <= F(1, 40),
            "seasons": all(sum(difference(d) for d in pairs if d.year == y) < 0 for y in seasons),
            "omit": bool(max(minus) < 0),
            "earlier": sum(difference(d) for d in pairs if d.shift < 0) < 0,
            "lead": prior > F(1, 40),
        }
        print("primary gates", checks, "all", all(checks.values()))
    else:
        print("diagnostic only")
    if dates:
        print("UTC_date week directions earlier_control actual paired lead_net R_num R_den")
        for d in pairs:
            x, y = d.ordered()
            r = d.radius()
            date = str(np.datetime64("1970-01-01")+np.timedelta64(d.day, "D"))
            print(date, d.week, d.n, int(d.shift < 0), sum(x.late), sum(y.late), lead(d),
                  r.numerator, r.denominator)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    repo = sys.argv[1] if len(sys.argv) > 1 else None
    for label, seasons in [("main", [2022, 2024]), ("diagnostic", [2023])]:
        print(label)
        report(panel(seasons, repo, verbose=True), dates=True)
