"""T-391. Recount #286's timing profile, then forecast on separate dates.

No downloaded code or model. See delayed-motion-plan.md and README.md.
"""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
TRAIN = ("106a", "119b", "078a", "090b")
TEST = ("114b", "061b", "085a", "103a")
VIEWS = ("106a", "106b", "119a", "119b", "078a", "078b", "078c", "090a", "090b")
# Unique day-of-year prefixes on these dates. Drop the six spent S01 days.
YEAR = {"106": 14, "119": 14, "114": 14, "078": 15, "090": 15,
        "061": 15, "085": 15, "103": 16}
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
EPS = D(".002")
LAGS = (2, 4, 6)


def sample(t):
    return int(10 * t)  # all usable tag times are positive


def verified(root, key):
    hashes = {p: h for file in ("inputs.sha256", "recipient/inputs.sha256")
              for h, p in (line.split() for line in (HERE / file).read_text().splitlines())}
    hashes["S19A/sw103a.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    with (root / key).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[key]:
            raise ValueError(f"Wrong release for {key}")
    return root / key


@dataclass(frozen=True)
class Call:
    tag: str
    rec: str
    row: int
    wearer: bool
    gaps: tuple
    times: tuple

    @property
    def start(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]

    def similar(self, other):
        return len(self.gaps) == len(other.gaps) and all(
            abs(a-b) <= EPS for a, b in zip(self.gaps, other.gaps))


def annotations(root, tags):
    calls, check = defaultdict(list), defaultdict(list)
    prefixes = {t[:3] for t in tags}
    for name in ("S01/sperm-whale-dialogues.csv", "S19A/sw103a.csv"):
        secondary = name.startswith("S19A")
        with verified(root, name).open(encoding="utf-8-sig", newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                tag = r["REC"][2:6]
                if tag[:3] not in prefixes:
                    continue
                n = int(float(r["nClicks"]))
                if secondary and tag != "103a" and (n > 40 or any(
                        D(r[f"ICI{k}"]) <= 0 for k in range(1, n))):
                    print("unusable S19A cross-check", tag, i)
                    continue
                gaps = tuple(D(r[f"ICI{k}"]) for k in range(1, n))
                times = tuple(accumulate(gaps, initial=D(r["TsTo"])))
                focal = float(r["Focal"]) if secondary else int(r["Whale"]) == 1
                if focal not in (0, 1) or any(t <= 0 for t in gaps):
                    raise ValueError((name, i))
                c = Call(tag, r["REC"], i, bool(focal), gaps, times)
                if secondary:
                    ipi = [float(r[f"IPI{k}"] or 0) for k in range(1, n+1)]
                    good = [x for x in ipi if 1 <= x <= 7]
                    check[c.rec].append((c, median(good) if len(good) >= 2 else None))
                if secondary == (tag == "103a"):
                    calls[tag].append(c)
    # Published assignment metadata only. The same-day clock offset is unknown.
    disputed = set()
    for prefix in prefixes:
        own = [c for t in calls if t.startswith(prefix) for c in calls[t] if c.wearer]
        for a, b in combinations(own, 2):
            if a.tag != b.tag and a.similar(b):
                disputed.update((a, b))
    return calls, check, disputed


def corroboration(calls, check, disputed):
    """Retrospective checks only. The two tables can reuse the same evidence."""
    matched, separated, own = set(), set(), []
    for c in sorted(calls, key=lambda a: a.end):
        hits = [(a, v) for a, v in check[c.rec]
                if abs(a.start - c.start) <= D(".001") and a.similar(c)]
        if len(hits) != 1 or hits[0][0].wearer != c.wearer:
            continue
        if c.tag != "103a":
            matched.add(c)
        v = hits[0][1]
        if v is not None and c not in disputed:
            if c.wearer:
                own.append((c.end, v))
            else:
                previous = [u for end, u in own if end < c.start]
                if len(previous) >= 3 and abs(v - median(previous)) > .10:
                    separated.add(c)
    return matched, separated


class Sensor:
    def __init__(self, root, tag):
        key = f"S06/sw{YEAR[tag[:3]]}_{tag}prh10.mat"
        data = loadmat(verified(root, key), squeeze_me=True, variable_names=["fs", "A", "p", "pitch"])
        a, self.depth, self.pitch = (np.asarray(data[k], float) for k in ("A", "p", "pitch"))
        if data["fs"] != 10 or a.shape != (len(self.depth), 3) or self.depth.shape != self.pitch.shape:
            raise ValueError(key)
        self.last = len(a) - 1
        if tag in RELEASE:
            self.last = min(self.last, 10 * (RELEASE[tag] - 30))
        self.j = np.r_[np.nan, 10 * np.linalg.norm(np.diff(a, axis=0), axis=1)]

    def covered(self, lo, hi):
        return (1 <= lo <= hi <= self.last and all(
            np.isfinite(x[lo:hi+1]).all() for x in (self.j, self.depth, self.pitch)))

    def spike(self, i, threshold):
        return int(self.j[i+1:i+21].max() > threshold)


def retrospective(s, calls, disputed, details):
    """#286 descriptive profile, including its whole-span (future-aware) threshold."""
    lo = max(0, sample(min(c.start for c in calls) - 600))
    hi = min(s.last, sample(max(c.end for c in calls) + 600))
    q = np.nanpercentile(s.j[max(lo, 1):hi+1], 95)
    flags = [t for c in calls if c in disputed for t in c.times]
    kept, cut = [], Counter()
    for c in sorted(calls, key=lambda a: (a.start, a.row)):
        if c.wearer:
            continue
        pre = c.start - D("2.1")
        k, i = sample(pre), sample(c.end)
        if any(pre-30 <= t <= c.end+2 for t in flags):
            cut["disputed"] += 1
        elif k-119 < lo or i+60 > hi or not s.covered(k-119, i+60):
            cut["coverage"] += 1
        elif kept and pre < kept[-1][0].end + 2:
            cut["spacing"] += 1
        else:
            y = [s.spike(j, q) for j in (k-20, k, i, i+40)]
            kept.append((c, k, i, y))
            if details:
                print("profile-row", c.tag, c.row, *y)
    overlap = sum(any(max(i+40, b) < min(i+60, b+20)
                      for _, b, _, _ in kept) for _, _, i, _ in kept)
    y = np.array([v for _, _, _, v in kept], int).reshape(-1, 4)
    print("profile", calls[0].tag, "n", len(y), "early/pre/immediate/late", *y.sum(0),
          "late meets pre", overlap, "excluded", dict(cut))
    return y


def conflict(c, marks, by_start):
    """Only already observed clicks can veto a call at the first checkpoint."""
    for x in c.times:
        i = bisect_right(marks, (x-EPS, -1))
        while i < len(marks) and marks[i][0] <= x+EPS:
            if marks[i][1] != c.row:
                return "near-mark"
            i += 1
    for other in by_start:
        if other.start > c.start+1:
            break
        if (other != c and other.start >= c.start-1 and other.end <= c.end+2
                and c.similar(other)):
            return "copy"
    return None


def history(s, i, q, counts):
    v = []
    for n in (5, 20, 100):
        j = s.j[i-n+1:i+1]
        v.extend(np.log(np.maximum([j.mean()/q, j.max()/q], 1e-8)))
    for field in (s.depth, s.pitch):
        v.extend((field[i], field[i] - field[i-20]))
    return v + counts


@dataclass
class Trial:
    call: Call
    x: list
    y: list
    quiet: list
    matched: bool
    distinct: bool


def select(s, calls, checks, disputed, own=False, offset=0):
    matched, separated = checks
    marks = sorted((t, c.row) for c in calls for t in c.times)
    starts = sorted(calls, key=lambda a: a.start)
    ends = [sorted(c.end for c in calls if c.wearer == role and c not in disputed)
            for role in (False, True)]
    trials, cut, next_end = [], Counter(), 0
    for c in sorted(calls, key=lambda a: (a.end, a.row)):
        if c.wearer != own:
            continue
        if c in disputed:
            cut["disputed"] += 1
            continue
        if len(c.times) < 3 or min(c.gaps) < D(".015"):
            cut["gaps"] += 1
            continue
        reason = conflict(c, marks, starts)
        if reason:
            cut[reason] += 1
            continue
        k, i = sample(c.start)+offset, sample(c.end)+offset
        if not s.covered(k-1199, i+20):
            cut["history"] += 1
            continue
        q = np.percentile(s.j[k-1199:k+1], 95)
        if q <= 0:
            cut["flat"] += 1
            continue
        if c.end < next_end:
            cut["spacing"] += 1
            continue
        next_end = c.end + 6  # follow-up cannot change the spacing decision
        if not s.covered(i+21, i+80):
            cut["followup"] += 1
            continue
        x, y, quiet = [], [], []
        for lag in LAGS:
            t, j = c.end+lag, i+10*lag
            counts = [bisect_right(es, t) - bisect_right(es, t-w)
                      - int(role == own and lag < w)
                      for role, es in enumerate(ends) for w in (2, 10)]
            x.append(history(s, j, q, counts))
            y.append(s.spike(j, q))
            quiet.append(s.j[j-19:j+1].max() <= q)
        trials.append(Trial(c, x, y, quiet, c in matched, c in separated))
    assert len(trials)+sum(cut.values()) == sum(c.wearer == own for c in calls)
    if not offset:
        print("selection", calls[0].tag, "own" if own else "other", len(trials), dict(cut))
    return trials


def collect(root, tags, details):
    calls, check, disputed = annotations(root, tags)
    profiles, trials = {}, defaultdict(list)
    for tag in tags:
        series = calls[tag]
        print("input", tag, "REC / calls / clicks / wearer / disputed",
              len({c.rec for c in series}), len(series), sum(len(c.times) for c in series),
              sum(c.wearer for c in series), len(disputed.intersection(series)))
        s = Sensor(root, tag)
        profiles[tag] = retrospective(s, series, disputed, details)
        if tag in TRAIN + TEST:
            checks = corroboration(series, check, disputed)
            for name, own, shift in [("main", False, 0), ("own", True, 0),
                                     ("-0.5s", False, -5), ("+0.5s", False, 5)]:
                trials[name].extend(select(s, series, checks, disputed, own, shift))
    for group in (VIEWS, TEST[:3], TEST):
        if set(group) <= profiles.keys():
            y = np.vstack([profiles[t] for t in group])
            print("recount", group, len(y), *y.sum(0), "late only / pre only",
                  sum(y[:, 3] > y[:, 1]), sum(y[:, 3] < y[:, 1]))
    return trials


def fit(rows, width=14):
    """One history model, no checkpoint indicator or withheld dates in the fit."""
    a = np.vstack([r.x for r in rows])[:, :width]
    y = np.concatenate([r.y for r in rows])
    mu, sd = a.mean(0), a.std(0)
    sd[sd == 0] = 1
    x = np.column_stack((np.ones(len(y)), (a-mu)/sd))

    def objective(b):
        z = x @ b
        loss = np.sum(np.logaddexp(0, z) - y*z) + 5 * (b[1:] @ b[1:])
        return loss, x.T @ (expit(z)-y) + np.r_[0, 10*b[1:]]

    result = minimize(objective, np.zeros(width+1), jac=True, method="BFGS")
    if np.max(np.abs(result.jac)) > 1e-4:
        raise RuntimeError(result.message)
    b = result.x

    def predict(test):
        v = np.asarray([r.x for r in test])[:, :, :width]
        return expit(b[0] + ((v-mu)/sd) @ b[1:])
    return predict


def fmt(values):
    return " ".join(f"{z:.6f}" for z in np.atleast_1d(values))


def scores(rows, p, title, mask=None, details=False):
    """Report each of three possible warning placements, averaged within date first."""
    y = np.array([r.y for r in rows])
    raised = np.minimum(p+.05, 1)
    old, new = (p-y)**2, (raised-y)**2
    gain = old-new
    if mask is None:
        mask = np.ones_like(y, bool)
    tags = np.array([r.call.tag for r in rows])
    means = []
    for tag in dict.fromkeys(tags):
        ok = (tags[:, None] == tag) & mask
        n = ok.sum(0)
        if not n.all():
            print(title, tag, "insufficient", *n)
            continue
        means.append((gain*ok).sum(0)/n)
        mid = ok[:, 1]
        print(title, tag, "n", *n, "spikes", *(y*ok).sum(0), "center Brier",
              fmt([old[mid, 1].mean(), new[mid, 1].mean()]), "gains", fmt(means[-1]))
        if title == "test":
            for label, prob in (("base", p), ("raised", raised)):
                err = prob[mid, 1] >= .5
                print(label, "false alarms / misses", sum(err & (y[mid, 1] == 0)),
                      sum(~err & (y[mid, 1] == 1)))
            print("recordings", len({r.call.rec for r in rows if r.call.tag == tag}),
                  "mixed", sum(np.ptp(y[mid], axis=1) > 0),
                  "mean p", fmt(p[mid].mean(0)), "before spike-free", *np.array(
                      [r.quiet for r in rows if r.call.tag == tag]).sum(0))
            print("after spike-free / isolated middle",
                  sum((y[mid, 0] == 0) & (y[mid, 1] == 1)),
                  sum((y[mid] == [0, 1, 0]).all(axis=1)))
    if means:
        print(title, "date gains", fmt(np.mean(means, axis=0)))
    if details:
        print("trial columns: tag REC row matched distinct quiet[3] spikes[3] baseline[3] gain[3]")
        for r, prob, g in zip(rows, p, gain):
            c = r.call
            print("trial", c.tag, c.rec, c.row, int(r.matched), int(r.distinct),
                  *map(int, r.quiet), *r.y, fmt(prob), fmt(g))
    return gain


def margin(m):
    return m[1] - max(0, m[0], m[2])


def ceiling(y, p, groups):
    """Best possible in-sample gain at any common raise in [0, .05]."""
    weight = np.mean([m / m.sum() for m in groups], axis=0)
    room, residual = 1-p, y-p
    knots = sorted({0., .05, *(v for v in room if 0 < v < .05)})
    best = 0.
    for lo, hi in zip(knots, knots[1:]):
        adjustable = room > lo
        if not adjustable.any():
            break
        mean = np.average(residual[adjustable], weights=weight[adjustable])
        step = np.minimum(room, np.clip(mean, lo, hi))
        best = max(best, weight @ (step*(2*residual-step)))
    return best


def uncertainty(rows, p, gains):
    """Whole dates for uncertainty. Rotate placements together for every call of a REC."""
    tags = np.array([r.call.tag for r in rows])
    recs = np.array([r.call.rec for r in rows])
    groups = [tags == t for t in TEST if np.any(tags == t)]
    n = np.array([sum(m) for m in groups])
    y = np.array([r.y for r in rows])
    means = np.array([gains[m].mean(0) for m in groups])
    avg = means.mean(0)
    print("Brier by placement, base", fmt(np.mean([((p[m]-y[m])**2).mean(0) for m in groups], 0)),
          "margin", fmt(margin(avg)))
    samples = np.array(list(product(range(len(groups)), repeat=len(groups))))
    bootstrap = means[samples].mean(1)
    print("date bootstrap 95% gain", fmt(np.percentile(bootstrap[:, 1], [2.5, 97.5])),
          "margin", fmt(np.percentile([margin(m) for m in bootstrap], [2.5, 97.5])))
    for t in dict.fromkeys(tags):
        keep = [gains[m].mean(0) for m in groups if not (tags[m] == t).any()]
        if keep:
            m = np.mean(keep, 0)
            print("omit date", t, fmt(m), "margin", fmt(margin(m)))
    big = min(set(recs), key=lambda k: (-sum(recs == k), k))
    kept = [m & (recs != big) for m in groups if (m & (recs != big)).any()]
    print("omit REC", big, sum(recs == big), fmt(np.mean([gains[m].mean(0) for m in kept], 0)))
    # Where uncapped, gain(d) = 2*d*mean(y-p) - d*d. Bound clipping separately.
    residual = np.mean([(y[m]-p[m]).mean(0) for m in groups], 0)
    print("mean residual", fmt(residual), "capped at .05", *(p > .95).sum(0))
    print("best possible gain [0,.05] at center", f"{ceiling(y[:, 1], p[:, 1], groups):.10f}")
    rng = np.random.default_rng(286)
    null = np.zeros(9999)
    for rec in sorted(set(recs)):
        loc = recs == rec
        total = gains[loc].sum(0) / sum(tags == tags[loc][0]) / len(groups)
        contrasts = 1.5 * (total-total.mean())
        null += contrasts[rng.integers(3, size=len(null))]
    actual = avg[1] - (avg[0]+avg[2])/2
    print("rotation", fmt(actual), "at least observed / 9999", sum(null >= actual-1e-12),
          "add-one tail", (1+sum(null >= actual-1e-12))/10000,
          "supported dates", sum(n >= 10), "mixed", sum(np.ptp(y, axis=1) > 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    phase = parser.add_mutually_exclusive_group(required=True)
    phase.add_argument("--development", action="store_true")
    phase.add_argument("--all", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    train = collect(args.root, VIEWS, args.details)["main"]
    # Leave dates out here only as a development diagnostic.
    for t in TRAIN:
        group = [r for r in train if r.call.tag == t]
        predict = fit([r for r in train if r.call.tag != t])
        scores(group, predict(group), "dev", details=args.details)
    if args.development:
        return
    predict = fit(train)
    test = collect(args.root, TEST, args.details)
    rows = test["main"]
    p = predict(rows)
    gains = scores(rows, p, "test", details=args.details)
    uncertainty(rows, p, gains)
    scores(rows, fit(train, 10)(rows), "movement")
    biggest = Counter(r.call.tag for r in train).most_common(1)[0][0]
    scores(rows, fit([r for r in train if r.call.tag != biggest])(rows), "refit-without-"+biggest)
    for key in ("own", "-0.5s", "+0.5s"):
        scores(test[key], predict(test[key]), key)
    scores(rows, p, "no-prior-spike", np.array([r.quiet for r in rows]))
    for key in ("matched", "distinct"):
        scores(rows, p, key, np.array([[getattr(r, key)]*3 for r in rows]))


if __name__ == "__main__":
    main()
