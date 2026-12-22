"""T-243. Per-click adjustments across tags. See quieter-plan.md."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HASH = {
    "buzz.zip": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "clicks-2.zip": "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "clicks-3.zip": "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
}
# UTC from recording origins (S148M, T-119). Hours continue after midnight.
TRAIN = "199"
CLOCKS = {
    TRAIN: ("sw05_199", ["11:05:47", "12:43:15", "14:57:12"], None),
    "182": ("sw17_182", ["16:55:53", "17:17:16"], "30:00:52"),
    "186": ("sw17_186", ["17:03:51", "23:08:58"], "35:46:32"),
}


def archive(folder, name):
    data = (folder / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH[name]:
        raise ValueError(f"Unexpected release for {name}")
    return zipfile.ZipFile(io.BytesIO(data))


def seconds(clock):
    h, m, s = map(int, clock.split(":"))
    return h*3600 + m*60 + s


@dataclass(frozen=True)
class Prefix:
    n: int
    triples: int
    q: float
    gap_sd: float
    level_sd: float


def measure(t, level, clipped, order):
    # Adjacent differences only. Never close gaps by removing a detection.
    gap = np.rint(np.diff(t)*10000)
    ok = np.isfinite(level) & (clipped == 0)
    valid = ok[:-1] & ok[1:] & (gap >= 120) & (gap <= 2000)
    use = valid[:-1] & valid[1:]
    change = np.diff(gap)
    delta = np.diff(level)[1:]
    last = gap[1:]
    peaks = level[2:]
    if order == "1ms":
        use &= np.abs(change) >= 10
    elif order in ("before", "after"):
        # a,b,c,d: compare level(c)-level(b) against bc-ab or cd-bc.
        use = use[:-1] & use[1:]
        change = change[:-1] if order == "before" else change[1:]
        delta, last, peaks = delta[:-1], last[:-1], peaks[:-1]
    n = int(use.sum())
    if n < 20:
        return None
    votes = np.sign(change[use]) * np.sign(delta[use])
    return Prefix(len(t), n, (1 + votes.mean())/2, np.log(last[use]).std(),
                  peaks[use].std())


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: float
    end: float
    fine: bool
    depth: float
    speed: float
    effort: float
    alone: bool
    prefix: Prefix | None = None

    def past(self, age):
        p = self.prefix
        return [self.depth, self.speed, math.log1p(self.effort), math.log(self.end-self.start),
                math.log1p(age), p.n, p.gap_sd, p.level_sd, float(self.fine)]


def check_bins(bins, tag, t, levels):
    """Compare the released binned maxima at three relative row offsets."""
    totals = Counter()
    for r in bins[tag]:
        if round(float(r["duration"]), 6) != .5 or r["ppeak.max"] == "NA":
            continue
        start = float(r["sfromtot"])
        i, j = np.searchsorted(t, [start, start+.5])
        if not 0 < i < j < len(t):
            continue
        peaks = np.array([levels[i+k:j+k].max() for k in (-1, 0, 1)])
        hits = np.abs(peaks-float(r["ppeak.max"])) < 1e-5
        totals["bins"] += 1
        totals["as_is"] += int(hits[1])
        if np.all(np.diff(np.sort(peaks)) > 2e-5):
            totals["distinct"] += 1
            for label, hit in zip(["prev", "stored", "next"], hits):
                totals[label] += int(hit)
    return totals


def recordings(folder, days):
    rows = defaultdict(list)
    bins = defaultdict(list)
    tags = {CLOCKS[d][0] for d in days}
    with archive(folder, "buzz.zip") as z:
        for name, table in [("btab", rows), ("ltab", bins)]:
            with z.open(f"IsojunnoMiller_2018_{name}.csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f, newline="")):
                    if r["ind"][:-1] in tags:
                        table[r["ind"]].append(r)
    for day in days:
        stem, clocks, _ = CLOCKS[day]
        items, windows, matches, alignment = [], [], Counter(), Counter()
        for suffix, clock in zip("abc", clocks):
            for r in rows[stem + suffix]:
                start = round(seconds(clock) + float(r["sfromtot"]), 6)
                windows.append((r, start, round(start + float(r["duration"]), 6)))
        with archive(folder, "clicks-2.zip" if day == TRAIN else "clicks-3.zip") as z:
            for suffix in "abc"[:len(clocks)]:
                tag = stem + suffix
                m = loadmat(io.BytesIO(z.read(f"C_table_{tag}.mat")), squeeze_me=True,
                            variable_names=["sfromtot", "ppeak", "clipped"])
                t = m["sfromtot"]
                if not np.all(np.diff(t) > 0):
                    raise ValueError(f"Check click order on {tag}")
                alignment.update(check_bins(bins, tag, t, m["ppeak"]))
                for r, start, end in windows:
                    if r["ind"] != tag:
                        continue
                    local = float(r["sfromtot"])
                    i, j, stop = np.searchsorted(t, [local, local+4, round(local+end-start, 6)])
                    peak = m["ppeak"][i:stop]
                    if (not len(peak) or r["ppeak_max"] == "NA"
                            or not math.isfinite(float(r["ppeak_max"]))):
                        matches["unavailable"] += 1
                    elif abs(peak.max()-float(r["ppeak_max"])) < 1e-5:
                        matches["same"] += 1
                    elif np.any(abs(peak-float(r["ppeak_max"])) < 1e-5):
                        matches["present_below_max"] += 1
                    else:
                        matches["different"] += 1
                    alone = not any(o["ind"] != tag and a <= start+9 and b >= start-5
                                    for o, a, b in windows)
                    values = [float(r[k]) if r[k] != "NA" else math.nan
                              for k in ("depth_mean", "vspeed_mean", "odba_rms")]
                    buzz = Buzz(r[""], tag, start, end, r["filtBool1"] == "TRUE", *values, alone)
                    items.append((buzz, t[i:j], m["ppeak"][i:j], m["clipped"][i:j]))
        print("whole-buzz peak check", day, dict(matches))
        print("half-second peak check", day, dict(alignment))
        yield day, sorted(items, key=lambda x: (x[0].start, x[0].key))


@dataclass(frozen=True)
class Case:
    b: Buzz
    p: Buzz
    a: Buzz
    age: float

    def features(self):
        return [self.p.prefix.q, *self.p.past(self.b.start-self.p.end),
                *self.a.past(self.age), abs(self.a.depth-self.p.depth)]


def select(day, items, order="primary", shift=0, details=False):
    cutoff = CLOCKS[day][2]
    events = [replace(b, prefix=measure(t, level, clip, order))
              if round(b.end-b.start, 6) >= 4 else b for b, t, level, clip in items]
    previous, cases, counts = {}, [], Counter()
    for b in events:
        p = previous.get(b.tag)
        previous[b.tag] = b
        t = b.start
        eligible = [(age, a.key, a) for a in events
                    if a.tag != b.tag and 30 <= (age := round(t-a.end-shift, 6)) <= 600]
        if cutoff and t+4 > seconds(cutoff):
            reason = "cutoff"
        elif not p or not 0 < round(t-p.end, 6) <= 600:
            reason = "no_P"
        elif not eligible:
            reason = "no_A"
        else:
            age, _, a = min(eligible)
            if not p.prefix or not a.prefix:
                reason = "past_prefix"
            elif not np.isfinite(p.past(t-p.end) + a.past(age)).all():
                reason = "past_motion"
            elif round(b.end-t, 6) < 4:
                reason = "short_B"
            elif not b.prefix:
                reason = "few_B"
            else:
                cases.append(Case(b, p, a, age))
                reason = "scored"
        counts[reason] += 1
        if details and reason != "scored":
            print("skip", b.key, reason)
    print("inventory", day, order, shift, len(events), dict(counts))
    return cases


def fit(train, test):
    x = np.array([c.features() for c in train])
    v = np.array([c.features() for c in test])
    y = np.array([[c.b.prefix.q, c.a.prefix.q] for c in train])

    def ridge(n):
        m, s = x[:, :n].mean(0), x[:, :n].std(0)
        scale = np.where(s > 0, s, np.inf)
        z = (x[:, :n]-m)/scale
        beta = np.linalg.solve(z.T @ z + 10*np.eye(n), z.T @ (y-y.mean(0)))
        return y.mean(0) + ((v[:, :n]-m)/scale) @ beta

    history = ridge(10)[:, 0]
    context, expected = ridge(20).T
    actual = np.array([c.b.prefix.q for c in test])
    donor = np.array([c.a.prefix.q for c in test])
    forecasts = np.column_stack([np.full(len(test), y[:, 0].mean()), v[:, 0],
                                 history, context, context + .1*(donor-expected)])
    return actual, forecasts, donor-expected


def weights(cases):
    tags = Counter(c.b.tag for c in cases)
    groups = Counter(tag[:-1] for tag in tags)
    return np.array([1 / (len(groups)*groups[c.b.tag[:-1]]*tags[c.b.tag]) for c in cases])


def scores(name, cases, y, f, residual, indices):
    if not len(indices):
        print(name, "empty")
        return
    subset = [cases[i] for i in indices]
    w = weights(subset)
    err = y[indices, None]-f[indices]
    loss = w @ (err**2)
    r = residual[indices]
    cross = (w*r) @ err[:, 3]
    norm = w @ (r**2)
    best = max(0., cross/norm) if norm else 0.
    delta = err[:, 3]**2 - err[:, 4]**2
    print(name, "B/A", len(indices), len({c.a.key for c in subset}),
          "Q", f"{w @ y[indices]:.6f}",
          "mean repeat history context update", *(f"{v:.9f}" for v in loss),
          "gain", f"{loss[3]-loss[4]:+.9f}", "best_weight", f"{best:.5f}",
          "max_save%", f"{100*best**2*norm/loss[3]:.4f}",
          "closer/worse", sum(delta > 0), sum(delta < 0))


def controls(cases, y, f, residual):
    w = weights(cases)
    base = (f[:, 3]-y)**2
    gain = w @ (base-(f[:, 4]-y)**2)
    for label, keys in [("recipient", [c.b.tag for c in cases]),
                        ("donor", [c.a.key for c in cases]),
                        ("hour", [(c.b.tag[:-1], int(c.b.start//3600)) for c in cases])]:
        groups = Counter(keys)
        drops = {}
        for key in groups:
            idx = [i for i, k in enumerate(keys) if k != key]
            if idx:
                drops[key] = weights([cases[i] for i in idx]) @ (
                    base[idx] - (f[idx, 4]-y[idx])**2)
        if drops:
            print("omit", label, "largest", groups.most_common(1),
                  "gain range", min(drops.values()), max(drops.values()))

    # Nonzero circular shifts on each tag. All uses of A move together.
    rng = np.random.default_rng(243)
    decoy = np.tile(residual, (999, 1))
    for tag in sorted({c.a.tag for c in cases}):
        donors = sorted({c.a for c in cases if c.a.tag == tag}, key=lambda a: a.start)
        if len(donors) < 2:
            continue
        q = np.array([a.prefix.q for a in donors])
        idx = [i for i, c in enumerate(cases) if c.a.tag == tag]
        orig = np.array([donors.index(cases[i].a) for i in idx])
        offsets = rng.integers(1, len(q), size=(999, 1))
        decoy[:, idx] += q[(orig+offsets) % len(q)]-q[orig]
    null = (base - (f[:, 3] + .1*decoy-y)**2) @ w
    print("rotations", np.quantile(null, [.025, .5, .975]), ">= observed",
          np.sum(null >= gain-1e-15), "tail", (1+np.sum(null >= gain-1e-15))/1000)


def report(label, train, cases, detailed=False, primary=False):
    y, f, r = fit(train, cases)
    idx = list(range(len(cases)))
    groups = sorted({c.b.tag[:-1] for c in cases})
    for stem in groups:
        scores(label+" "+stem, cases, y, f, r,
               [i for i, c in enumerate(cases) if c.b.tag.startswith(stem)])
    if primary:
        for tag in sorted({c.b.tag for c in cases}):
            scores(label+" "+tag, cases, y, f, r,
                   [i for i, c in enumerate(cases) if c.b.tag == tag])
    if len(groups) > 1:
        scores(label+" combined", cases, y, f, r, idx)
    if not primary:
        return
    print("range", f.min(), f.max(), "B detections/triples",
          sum(c.b.prefix.n for c in cases), sum(c.b.prefix.triples for c in cases))
    first = {}
    for i, c in enumerate(cases):
        first.setdefault(c.a.key, i)
    for name, sub in [
        ("first", list(first.values())),
        ("fine", [i for i, c in enumerate(cases) if c.b.fine and c.p.fine and c.a.fine]),
        ("intervening", [i for i, c in enumerate(cases) if c.p.end < c.a.end]),
        ("buffer", [i for i, c in enumerate(cases) if c.b.start-c.p.end >= 30]),
        ("alone", [i for i, c in enumerate(cases) if c.b.alone and c.p.alone and c.a.alone]),
    ]:
        scores(name, cases, y, f, r, sub)
        if len(groups) == 1:
            continue
        for day in groups:
            scores(name+" "+day, cases, y, f, r,
                   [i for i in sub if cases[i].b.tag.startswith(day)])
    controls(cases, y, f, r)
    if detailed:
        print("case B P A age nB nP nA Qb Qp Qa mean repeat history context update SE0 SE1")
        for c, actual, pred in zip(cases, y, f):
            seq = [x.prefix for x in (c.b, c.p, c.a)]
            print("case", c.b.key, c.p.key, c.a.key, c.age, *(x.triples for x in seq),
                  *(f"{v:.12f}" for v in [*(x.q for x in seq), *pred, *(pred[3:]-actual)**2]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--train", action="store_true", help="2005 only, in sample")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = dict(recordings(args.folder, [TRAIN] if args.train else CLOCKS))
    test = [TRAIN] if args.train else ["182", "186"]
    for order in ("primary", "before", "after", "1ms"):
        train = select(TRAIN, data[TRAIN], order, details=args.details and order == "primary")
        for shift in ([0, -15, 15] if order == "primary" else [0]):
            main_run = order == "primary" and shift == 0
            if args.train and shift == 0:
                cases = train
            else:
                cases = [c for d in test for c in select(d, data[d], order, shift,
                                                          args.details and main_run)]
            report(f"{order}/{shift}", train, cases, args.details, main_run)


if __name__ == "__main__":
    main()
