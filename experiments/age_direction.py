"""T-324. Forecast split fives in both directions on the same pair calendar."""
import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from itertools import product
from pathlib import Path
from statistics import fmean, median

# Reuse T-82's version checks, historical join and cross-ID copy screen.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from later_repertoire import clean, load

# Younger first. Gero (2012), pp. 24–27, 79–84. Konrad (2017), pp. 58, 70.
ROSTER = {
    "F": (("5703", "5727"), ("5130", "5560", "5561", "5563", "5722")),
    "J": (("5978",), ("5979", "5981", "5987")),
    "U": (("6035", "6058"), ("5151", "5562")),
}


def split(gaps):
    return (len(gaps) == 4
            and all(200000 <= x <= 320000 for x in gaps[:2])
            and all(100000 <= x <= 200000 for x in gaps[2:])
            and 5 * sum(gaps[:2]) >= 7 * sum(gaps[2:]))


def counts(calls):
    return sum(split(c.gaps) for c in calls), len(calls)


def update(rate, weight, data):
    hits, n = data
    return (weight * rate + hits) / (weight + n)


@dataclass(frozen=True)
class Forecast:
    unit: str
    young: str
    adult: str
    issue: date
    recipient: str
    shared: tuple
    source: tuple
    prior: float
    own: float
    context: float
    has_history: bool

    def predictions(self, source=None, weight=1):
        local = .8 * self.own + .2 * self.context
        h = .75 * local + .25 * self.prior
        current = update(self.prior, 5, self.source if source is None else source)
        q = h + .25 * weight * (current - self.prior)
        return self.shared[0] / self.shared[1], self.own, local, h, q


def issue(unit, young, adult, day, past, today, common):
    shared = [c for c in today if c.rec in common]
    u = update(.5, 2, counts(past))
    others = [c for c in shared if c.whale not in (young, adult)]
    context = update(u, 4, counts(others))
    prior, own, pairs = {}, {}, {}
    for i in (young, adult):
        prior[i] = update(u, 4, counts([c for c in past if c.whale == i]))
        own[i] = update(prior[i], 4, counts([c for c in today if c.whale == i]))
        pairs[i] = counts([c for c in shared if c.whale == i])
    return tuple(Forecast(unit, young, adult, day, b, pairs[b], pairs[a],
                          prior[a], own[b], context, bool(past))
                 for b, a in ((young, adult), (adult, young)))


@dataclass(frozen=True)
class Trial:
    f: Forecast
    target: date
    observed: tuple
    next_for_both: bool

    def errors(self, **kwargs):
        y = self.observed[0] / self.observed[1]
        return tuple((p - y)**2 for p in self.f.predictions(**kwargs))

    def gain(self, **kwargs):
        h, q = self.errors(**kwargs)[-2:]
        return h - q


def trials(calls, sample):
    groups = [[], []]
    for unit in sample:
        young, adults = ROSTER[unit]
        calendar = defaultdict(list)
        for c in calls:
            if c.unit == unit and c.whale in young + adults:
                calendar[c.day].append(c)
        pending, past, used, files = {}, [], set(), set()
        targets = Counter()
        n = 0
        for day, today in sorted(calendar.items()):
            rec = defaultdict(set)
            for c in today:
                rec[c.whale].add(c.rec)
            for y, a in product(young, adults):
                common = rec[y] & rec[a]
                if not common:
                    continue
                files.update((day, name) for name in common)
                used.update(c for c in today if c.whale in (y, a) and c.rec in common)
                new = issue(unit, y, a, day, past, today, common)
                if (y, a) in pending:
                    previous = pending[y, a][0].issue
                    both = not any(c.day > previous and c.whale in (y, a) for c in past)
                    targets.update(c for c in today if c.whale in (y, a) and c.rec in common)
                    for side, old in enumerate(pending[y, a]):
                        groups[side].append(Trial(old, day, new[side].shared, both))
                pending[y, a] = new
                n += 1
            past.extend(today)
        print(unit, "roster calls/dates/files", len(past), len(calendar),
              len({(c.day, c.rec) for c in past}), "shared calls/clicks/dates/files",
              len(used), sum(1 + len(c.gaps) for c in used), len({c.day for c in used}),
              len(files), "issued/unresolved", n, len(pending))
        print(unit, "target calls distinct/with reuse", len(targets), targets.total())
        for (y, a), pair in pending.items():
            print("no later shared date", unit, y, a, pair[0].issue)
    return groups


def mean_by_date(ts, measure):
    days = defaultdict(list)
    for t in ts:
        days[t.target].append(measure(t))
    return fmean(map(fmean, days.values()))


def rotation(ts):
    # Shift today's source counts only. Do not rotate priors or observations.
    pairs = defaultdict(list)
    for t in ts:
        pairs[t.f.young, t.f.adult].append(t)
    sizes = Counter(t.target for t in ts)
    contributions = []
    for seq in pairs.values():
        contributions.append([
            sum(t.gain(source=s.f.source) / sizes[t.target]
                for t, s in zip(seq, seq[k:] + seq[:k])) / len(sizes)
            for k in range(len(seq))])
    gains = [sum(x) for x in product(*contributions)]
    return sum(g >= gains[0] - 1e-12 for g in gains), len(gains), fmean(gains)


def optimum(ts):
    # Gain(w) = linear*w - quadratic*w**2. A descriptive upper bound only.
    g = mean_by_date(ts, Trial.gain)
    quad = mean_by_date(ts, lambda t: (t.f.predictions()[-1] - t.f.predictions()[-2])**2)
    w = min(1, max(0, (g + quad) / (2 * quad))) if quad else 0
    return w, mean_by_date(ts, lambda t: t.gain(weight=w))


def compare(label, groups, keep=lambda t: True):
    sub = [[t for t in ts if keep(t)] for ts in groups]
    ts = sub[0]
    if not ts:
        print(label, "no cases")
        return
    y, a = [mean_by_date(part, Trial.gain) for part in sub]
    print(label, len(ts), len({t.target for t in ts}), len({t.f.young for t in ts}),
          f"{y:+.8f} {a:+.8f} {y-a:+.8f}")


def checks(groups):
    for side, ts in zip(("young", "adult"), groups):
        def decoy(t, rate):
            n = t.f.source[1]
            return t.errors(source=(n * rate, n))[-1]
        print(side, "MSE zero / context",
              f"{mean_by_date(ts, lambda t: decoy(t, 0)):.8f}",
              f"{mean_by_date(ts, lambda t: decoy(t, t.f.context)):.8f}")
    compare("past available", groups, lambda t: t.f.has_history)
    compare("next for both", groups, lambda t: t.next_for_both)
    compare("strict stage", groups,
            lambda t: t.target.year <= {"5727": 2005, "5978": 2008}.get(t.f.young, 2012))
    days = defaultdict(list)
    for y, a in zip(*groups, strict=True):
        days[y.target].append((y.gain(), y.gain() - a.gain()))
    configs = list(product(*days.values()))
    for i, field in enumerate(("young", "contrast")):
        values = [fmean(pair[i] for pair in choice) for choice in configs]
        print("one pair per target date", field, "positive / total / min / max",
              sum(x > 0 for x in values), len(values), min(values), max(values))


def report(groups):
    for side, ts in zip(("young", "adult"), groups):
        print(side, "unit young adult issue target B today A_today observed repeat own local H Q gain")
        for t in ts:
            f = t.f
            print("case", f.unit, f.young, f.adult, f.issue, t.target, f.recipient,
                  *("%d/%d" % x for x in (f.shared, f.source, t.observed)),
                  *(f"{x:.10f}" for x in (*f.predictions(), t.gain())))
        print("MSE repeat own local H Q",
              *(f"{mean_by_date(ts, lambda t: t.errors()[i]):.8f}" for i in range(5)))
        print("wins/ties/losses", sum(t.gain() > 0 for t in ts),
              sum(t.gain() == 0 for t in ts), sum(t.gain() < 0 for t in ts))
        print("rotation >= / total / mean", *rotation(ts))
        print("hindsight weight / gain", *optimum(ts))
    lags = [(t.target - t.f.issue).days for t in groups[0]]
    print("lag days min median max", min(lags), median(lags), max(lags))
    print("subset: pairs dates young gain_young gain_adult contrast")
    compare("all", groups)
    compare("short", groups, lambda t: (t.target - t.f.issue).days <= 30)
    for field, key in [("unit", lambda t: t.f.unit), ("target", lambda t: t.target),
                       ("issue", lambda t: t.f.issue), ("young", lambda t: t.f.young)]:
        for value in sorted({key(t) for t in groups[0]}):
            if field in ("unit", "target"):
                compare(f"{field} {value}", groups, lambda t: key(t) == value)
            compare(f"omit {field} {value}", groups, lambda t: key(t) != value)
    checks(groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--sample", choices=("F", "JU"), required=True)
    args = parser.parse_args()
    known, _ = load(args.folder)
    for tolerance in (0, 2000):
        calls = clean(known, tolerance)
        print("copy tolerance (us), removed", tolerance, len(known) - len(calls))
        groups = trials(calls, args.sample)
        if not tolerance:
            report(groups)
        else:
            compare("near-copy exclusion", groups)
