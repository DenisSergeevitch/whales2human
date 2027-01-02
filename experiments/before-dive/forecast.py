"""Cross-fit one offset for coda onsets. See forecast-plan.md.

The matched control mean always excludes the target day. Each training
residual also excludes the outer test day. The omission loop removes
a further whole day from both sides before repeating every fit.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference as base
from reference import average

FUTURE, PAST = (6, 18), (-18, -6)


@dataclass(frozen=True)
class Moment:
    tag: int
    a: int


def roster(tracks):
    events, controls = [], []
    for j, r in enumerate(tracks):
        idx = np.arange(30, len(r.p)-20)
        bad = np.r_[0, np.cumsum(~np.isfinite(r.p))]
        ok = (bad[idx+21] == bad[idx-30]) & (r.feature.phase[idx] != 0)
        heard = np.zeros(len(idx), bool)
        for start, end in r.events:
            ok &= (start >= idx+1) | (end < idx-30)
            heard |= (start >= idx+1) & (start < idx+2)
        events.extend(Moment(j, int(a)) for a in idx[ok & heard])
        controls.append(idx[ok & ~heard])
    return events, controls


def cycles(tracks, controls, source, rule, same=False):
    """One cycle per match, retaining eligible long-rest minutes together."""
    a = source.a
    x = tracks[source.tag]
    lag = 2 if rule == "late" else 0
    if not x.feature.phase[a+lag]:
        return
    for j, y in enumerate(tracks):
        if same:
            if j != source.tag:
                continue
        elif y.day == x.day:
            continue
        idx = controls[j]
        ok, old = base.match(x, a+lag, y, idx+lag, rule == "trend")
        if same:
            ok &= (abs(idx-a) >= 54) & (x.feature.cycle[a] != y.feature.cycle[idx])
        age = x.feature.age[a+lag]
        for group in base.choose(y, idx[ok]+lag, age, old, lag):
            yield y.day, [Moment(j, i-lag) for i in group]


@dataclass
class Profile:
    date: int
    obs: F
    days: dict
    count: int
    total: F

    def residual(self, excluded=()):
        """Unweighted control days. Each within-day mean has equal cycle weights."""
        assert len(set(excluded)) == len(excluded) and self.date not in excluded
        count, total, n = self.count, self.total, len(self.days)
        for day in excluded:
            if day in self.days:
                n -= 1
                k, y = self.days[day]
                total -= y
                count -= k
        if n >= 3 and count >= 10:
            return self.obs-total/n


def profile(tracks, controls, event, rule, outcome):
    source = tracks[event.tag]
    days = defaultdict(list)
    for day, group in cycles(tracks, controls, event, rule):
        assert day != source.day
        days[day].append(average(tracks[g.tag].net(g.a+2, *outcome) for g in group))
    by_day = {d: (len(y), average(y)) for d, y in days.items()}
    return Profile(source.day, source.net(event.a+2, *outcome), by_day,
                   sum(map(len, days.values())), sum(v for _, v in by_day.values()))


def fit(profiles, hold, omit):
    """Learn a coda offset without using the held-out or omitted day's data."""
    train = defaultdict(list)
    excluded = (hold,)+omit
    for r in profiles.values():
        if r.date not in excluded:
            gap = r.residual(excluded)
            if gap is not None:
                train[r.date].append(gap)
    if len(train) >= 8:
        return average(average(x) for x in train.values()), len(train)


def daily(profiles, drop=None):
    """One prediction per target with support in the new fold."""
    omit = () if drop is None else (drop,)
    folds = []
    for hold in sorted({p.date for p in profiles.values()} - set(omit)):
        trained = fit(profiles, hold, omit)
        if trained is None:
            continue
        offset, ntrain = trained
        targets = []
        for e, p in profiles.items():
            if p.date == hold:
                gap = p.residual(omit)
                if gap is not None:
                    targets.append((e, gap, p.obs))
        if targets:
            folds.append((targets, offset, ntrain))
    return folds


def score(folds):
    if not folds:
        return None
    raw, adjusted, gains, clipped = [], [], [], []
    outside = 0
    for tests, offset, _ in folds:
        gaps = [r for _, r, _ in tests]
        raw.append(average(r*r for r in gaps))
        adjusted.append(average((r-offset)**2 for r in gaps))
        gains.append(2*offset*average(gaps)-offset**2)
        assert gains[-1] == raw[-1]-adjusted[-1]
        errors = []
        for _, r, actual in tests:
            forecast = actual-r+offset
            outside += abs(forecast) > 1
            errors.append((actual-max(-1, min(1, forecast)))**2)
        clipped.append(average(errors))
    return (sum(len(t) for t, _, _ in folds), len(folds),
            sum(x > 0 for x in gains), min(n for _, _, n in folds),
            average(raw), average(adjusted), average(gains),
            average(raw)-average(clipped), outside)


def specificity(tracks, controls, folds):
    # Quiet moments use the offset of their own held-out day.
    results, n = [], 0
    for tests, shift, _ in folds:
        target, quiet = [], []
        for event, r, _ in tests:
            comparisons = []
            for _, group in cycles(tracks, controls, event, "trend", same=True):
                gains = []
                for item in group:
                    alt = profile(tracks, controls, item, "trend", FUTURE)
                    gap = alt.residual()
                    if gap is not None:
                        gains.append(gap**2-(gap-shift)**2)
                if gains:
                    comparisons.append(average(gains))
            if comparisons:
                target.append(r**2-(r-shift)**2)
                quiet.append(average(comparisons))
        if target:
            n += len(target)
            results.append((average(target), average(quiet)))
    print("specificity paired codas days", n, len(results))
    if results:
        print("paired gains at onsets / matched control moments",
              *(fmt(average(col)) for col in zip(*results)))


def fmt(x):
    return f"{float(x):+.7f}"


def main(tracks):
    events, controls = roster(tracks)
    print("new codas tags days", len(events), len({e.tag for e in events}),
          len({tracks[e.tag].day for e in events}))
    print("codas days wins min_training_days baseline adjusted gain clipped_gain outside")
    scores = []
    for name, rule, outcome in [("primary", "trend", FUTURE), ("mirror", "trend", PAST),
                                ("no trend", "plain", FUTURE), ("later", "late", FUTURE)]:
        models = {e: profile(tracks, controls, e, rule, outcome) for e in events}
        folds = daily(models)
        summary = score(folds)
        scores.append(summary)
        if summary is None:
            print(name, "unavailable")
            continue
        print(name, *summary[:4], *map(fmt, summary[4:8]), summary[-1])
        if name == "primary":
            primary = models, folds
    if scores[0] is None:
        print("prediction failed: no support")
        return
    models, folds = primary
    days = sorted({t.day for t in tracks})
    drops = [score(daily(models, d)) for d in days]
    ok = [r for r in drops if r is not None]
    print("day omissions and scored", len(drops), len(ok))
    if ok:
        print("omission range codas days", *(f"{min(v)}-{max(v)}" for v in list(zip(*ok))[:2]))
        print("gain range", fmt(min(x[6] for x in ok)), fmt(max(x[6] for x in ok)))
    passed = (scores[0][1] >= 8 and scores[0][6] > 0 and scores[1] is not None and
              scores[0][6] > scores[1][6] and len(ok) == len(drops) and
              all(row[6] > 0 for row in ok))
    print("prediction", "passed" if passed else "failed")
    specificity(tracks, controls, folds)


if __name__ == "__main__":
    main(list(base.load(sys.argv[1])))
