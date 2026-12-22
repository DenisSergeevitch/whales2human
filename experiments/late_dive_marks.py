"""T-577. One first-passage forecast per pair of shallow returns."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import islice, permutations, product
from math import comb, exp, prod
from pathlib import Path
import runpy

import numpy as np

MINUTE = 600  # tenths of a second
K = np.arange(1, 16)
NAMES = ("flat", "own", "both", "late", "reverse", "rotate", "fixed_last")
PIN = "ae185c0db20cdcd50f64b8f256432f0f54bb9828b752a8b13ca04b9e3c4ca694"


def position(mask):
    idx = np.flatnonzero(mask)
    if not len(idx) or len(idx) == len(mask):
        return 0.0
    return float(sum(2*idx+1-len(mask))) / (len(idx)*(len(mask)-1))


@dataclass
class Return:
    name: str
    track: object
    j: int
    start: int
    previous: int | None

    @property
    def row(self):
        return int(self.track.rows[self.j])

    @property
    def time(self):
        return int(self.track.ticks[self.j])

    @property
    def window(self):
        return slice(max(self.start, self.j-16), self.j-1)

    @property
    def marks(self):
        x = self.track.x[self.window]
        assert len(x) and np.isfinite(x).all()
        return x.astype(bool)

    def features(self):
        x = self.marks
        elapsed = len(x)+1-np.flatnonzero(x)[-1] if x.any() else 20
        previous = 15 if self.previous is None else min(15, self.previous)
        return (self.track.z[self.j]/10, self.track.z[self.j-1]/100,
                (self.j-self.start)/40, len(x)/15, x.sum()/5, elapsed/15,
                previous/15, int(self.previous is None), position(x))

    def outcomes(self):
        for k in range(1, 16):
            i = self.j+k
            if i >= len(self.track.z) or not np.isfinite(self.track.z[i]):
                return tuple(range(k, 17))
            if self.track.z[i] >= 30:
                return (k,)
        return (16,)


def returns(ref, name, s):
    last = None
    for j, start in ref["ascents"](s, 10):
        previous = None
        if last is not None:
            for k in range(last+1, j):
                if not np.isfinite(s.z[k]):
                    break
                if s.z[k] >= 30:
                    previous = k-last
                    break
        last = j
        r = Return(name, s, j, start, previous)
        window = s.x[r.window]
        if len(window) and np.isfinite(window).all():
            yield r


@dataclass
class Spell:
    group: str
    a: Return
    b: Return
    latest: int

    @property
    def age(self):
        return int(self.b.time-self.a.track.ticks[self.latest])

    def features(self):
        a, b = self.a, self.b
        depth = a.track.z
        return b.features() + a.features()[:-1] + (
            (b.time-a.time)/(5*MINUTE), depth[self.latest]/10, self.age/MINUTE,
            position(depth[a.window] >= 100))


def select(ref, root):
    single, paired, test, individual = [], [], [], {}
    for g, tracks in islice(ref["load"](root), 7):
        train = g in ref["TRAIN"]
        lookup = {(n, r.row): r for n, s in tracks.items() for r in returns(ref, n, s)}
        if not train:
            individual[g] = list(lookup.values())
        excluded = Counter()
        if train:
            for r in lookup.values():
                y = r.outcomes()
                if len(y) == 1:
                    single.append((r.features(), y[0]))
                else:
                    excluded["single censored"] += 1
        signs = Counter()
        n = 0
        for row in ref["freeze"](tracks, 10, excluded):
            x, y = (lookup[row[k], row[k+"row"]] for k in ("a", "b"))
            if x.time == y.time:
                excluded["simultaneous"] += 1
                continue
            a, b = sorted((x, y), key=lambda r: r.time)
            i = int(a.track.ticks.searchsorted(b.time, side="right"))-1
            trial = Spell(g, a, b, i)
            assert b.time == row["t"] and 0 <= trial.age < MINUTE
            n += 1
            if train:
                signs[int(np.sign(position(a.marks)))] += 1
                label = b.outcomes()
                if len(label) == 1:
                    paired.append((trial.features(), label[0]))
                else:
                    excluded["pair censored"] += 1
            else:
                test.append(trial)
        print(g, "eligible individuals", len(lookup), "spells", n, dict(excluded))
        if train:
            print("training signs", g, dict(signs))
    print("training individual", len(single), "paired", len(paired), "transfer", len(test))
    return single, paired, test, individual


def estimate(pool, target=None):
    weights = np.array([1.0 if target is None else
                        exp(-2*np.mean(np.abs(np.subtract(x, target)))) for x, _ in pool])
    by_k = np.array([y <= K for _, y in pool])
    return (.5 + weights @ by_k)/(1+weights.sum())


def shift(p, q):
    odds = p/(1-p) * 2**(-q)
    return odds/(1+odds)


def rotations(x, fixed):
    end = int(np.flatnonzero(x)[-1]) if fixed and x.any() else len(x)
    if end < 2:
        return [position(x)]
    return [position(np.r_[np.roll(x[:end], i), x[end:]]) for i in range(1, end)]


def forecasts(trial, single, paired):
    x = trial.a.marks
    q = position(x)
    base = estimate(paired, trial.features())
    fixed = rotations(x, True)
    forecasts = [[estimate(single)], [estimate(single, trial.b.features())],
                 [base], [shift(base, q)], [shift(base, -q)],
                 [shift(base, v) for v in rotations(x, False)],
                 [shift(base, v) for v in fixed]]
    assert all(np.all(np.diff(p) >= -1e-12) for group in forecasts for p in group)
    return forecasts, any(v != q for v in fixed)


@dataclass
class Score:
    trial: Spell
    losses: np.ndarray   # possible first hit x forecast
    movable: bool

    @property
    def group(self):
        return self.trial.group

    @property
    def gain(self):
        return self.losses - self.losses[:, 3:4]


def evaluate(trial, single, paired, details):
    models, movable = forecasts(trial, single, paired)
    # Read the test outcome only after all forecasts have been issued.
    labels = trial.b.outcomes()
    truth = np.array([k <= K for k in labels])
    losses = np.stack([np.mean((np.array(ps)[:, None, :]-truth)**2, axis=(0, 2))
                       for ps in models], axis=1)
    s = Score(trial, losses, movable)
    a, b = trial.a, trial.b
    print("case", trial.group, a.name, a.row, b.name, b.row,
          "lead/age s", (b.time-a.time)/10, trial.age/10, "last change m",
          round(float(b.track.z[b.j]-b.track.z[b.j-1]), 4),
          "n,m,q", len(a.marks), a.marks.sum(), round(position(a.marks), 6),
          "movable", movable, "outcomes", labels[0], labels[-1],
          "gain", f"{s.gain[:, 2].min():+.9f}", f"{s.gain[:, 2].max():+.9f}")
    if details:
        for name, ps in zip(NAMES[:5], models[:5]):
            print(name, *[f"{v:.8f}" for v in ps[0]])
        for k, row in zip(labels, losses):
            print("loss", k, *[f"{v:.9f}" for v in row])
    return s


def summary(label, scores):
    groups = sorted({s.group for s in scores})
    print("summary", label, len(scores), groups,
          "nonzero", sum(position(s.trial.a.marks) != 0 for s in scores),
          "movable", sum(s.movable for s in scores))
    if not scores:
        return
    for attr in ("losses", "gain"):
        for op in (np.min, np.max):
            rows = [np.mean([op(getattr(s, attr), axis=0) for s in scores if s.group == g],
                            axis=0) for g in groups]
            print(label, attr, op.__name__, *[f"{v:.9f}" for v in np.mean(rows, axis=0)])


def latest_possible(x, strata):
    last = np.flatnonzero(x)[-1]
    moved = np.zeros_like(x)
    moved[last] = True
    for level in np.unique(strata[:last]):
        idx = np.flatnonzero(strata[:last] == level)
        n = int(x[idx].sum())
        if n:
            moved[idx[-n:]] = True
    return position(moved)


def check(test, paired):
    """After scoring, test the opposite sign against simple odds shifts."""
    base, truth, q = [], [], []
    marked = []
    for i, t in enumerate(test):
        a, b = t.a, t.b
        x = a.marks
        q.append(position(x))
        base.append(estimate(paired, t.features()))
        hit, = b.outcomes()  # all nine labels known
        truth.append((hit <= K).astype(float))
        if x.any():
            marked.append(i)
            deep = a.track.z[a.window] >= 100
            last = a.window.start + np.flatnonzero(x)[-1]
            lag = (b.time-a.track.ticks[last]-MINUTE)/10
            print("last", b.row, lag, "s", "max, depth-fixed max",
                  latest_possible(x, np.ones_like(x)), latest_possible(x, deep))
    base, truth, q = map(np.array, (base, truth, q))
    active = np.zeros(len(q))
    active[marked] = .5
    forecasts = np.array([truth, base, shift(base, -q[:, None]),
                          shift(base, active[:, None]), shift(base, .5)])
    loss = ((forecasts-truth)**2).mean(axis=2)
    day = np.array([r.group for r in test])
    def weights(mask):
        w = np.array([1/sum(day[mask] == g) if use else 0 for g, use in zip(day, mask)])
        return w/w.sum()
    all_rows = np.ones(len(q), dtype=bool)
    w = weights(all_rows)
    masks = [("overall", all_rows)] + [(g, day == g) for g in sorted(set(day))]
    masks += [("omit-"+str(t.b.row), np.arange(len(test)) != i) for i, t in enumerate(test)]
    print("comparison observed both reverse marked constant")
    for name, mask in masks:
        for field, values in (("mean", forecasts.mean(axis=2)), ("loss", loss)):
            print(name, field, *[f"{v:.9f}" for v in values @ weights(mask)])
    for by_tag in (True, False):
        strata = {}
        for i in marked:
            key = test[i].b.name if by_tag else day[i]
            strata.setdefault(key, []).append(i)
        results = []
        for assignment in product(*(permutations(ids) for ids in strata.values())):
            source = np.arange(len(q))
            for ids, perm in zip(strata.values(), assignment):
                source[ids] = perm
            pred = shift(base, -q[source, None])
            results.append(((pred-truth)**2).mean(axis=1) @ w)
        print("assignments", "tag" if by_tag else "day", len(results),
              "no worse", sum(v <= loss[2] @ w + 1e-12 for v in results),
              "min median max", *np.quantile(results, (0, .5, 1)))


def coverage(test, individual):
    """Compare the missing sign with same-tag returns outside either role."""
    for g, returns_ in individual.items():
        spells = [t for t in test if t.group == g]
        used = {r.row for t in spells for r in (t.a, t.b)}
        assert len(used) == 2*len(spells)
        outside = [r for r in returns_ if r.row not in used]
        for tag in sorted({r.name for r in returns_}):
            subset = [r for r in outside if r.name == tag]
            signs = Counter(int(np.sign(position(r.marks))) if r.marks.any() else "empty"
                            for r in subset)
            first = next((r.row for r in subset if position(r.marks) > 0), None)
            print("outside", g, tag, len(subset), dict(signs), "first positive", first)

    def key(r):
        x = r.marks
        return r.name, len(x), int(x.sum()), np.flatnonzero(x)[-1]

    for t in test:
        if not t.a.marks.any():
            continue
        used = {r.row for u in test if u.group == t.group for r in (u.a, u.b)}
        matches = [r for r in individual[t.group] if r.row not in used and r.marks.any()
                   and key(r)[:3] == key(t.a)[:3]]
        strict = [r for r in matches if key(r) == key(t.a)]
        for label, pool in (("count", matches), ("last", strict)):
            print("same", label, t.a.row, len(pool), "positive",
                  [r.row for r in pool if position(r.marks) > 0])

    for length in (1, 3):
        totals = []
        for g in sorted({t.group for t in test}):
            selected = [t.a for t in test if t.group == g and t.a.marks.any()]
            b_rows = {t.b.row for t in test if t.group == g}
            pool = [r for r in individual[g] if r.row not in b_rows and r.marks.any()]
            ways, all_ways = 1, 1
            for group, n in Counter(key(r)[:length] for r in selected).items():
                rows = [r for r in pool if key(r)[:length] == group]
                ways *= comb(sum(position(r.marks) <= 0 for r in rows), n)
                all_ways *= comb(len(rows), n)
            print("choices", length, g, ways, all_ways, ways/all_ways)
            totals.append((ways, all_ways))
        a, b = map(prod, zip(*totals))
        print("choices", length, "overall", a, b, a/b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("reference", type=Path, help="reviewed first_down.py at 3d73b971")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if sha256(args.reference.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected selector")
    single, paired, test, individual = select(runpy.run_path(str(args.reference)), args.data)
    print("columns", *NAMES)
    scores = [evaluate(t, single, paired, args.details) for t in test]
    summary("transfer", scores)
    for g in sorted({s.group for s in scores}):
        summary(g, [s for s in scores if s.group == g])
        summary("omit-"+g, [s for s in scores if s.group != g])
    for row in scores:
        summary("drop-"+str(row.trial.b.row), [s for s in scores if s is not row])
    summary("complete", [s for s in scores if len(s.losses) == 1])
    summary("fresh", [s for s in scores if s.trial.age <= MINUTE/2])
    kept, ends = [], {}
    for s in sorted(scores, key=lambda s: s.trial.b.time):
        t = s.trial.b.time
        if t >= ends.get(s.group, -1):
            kept.append(s)
            ends[s.group] = t+15*MINUTE
    summary("disjoint", kept)
    check(test, paired)
    coverage(test, individual)


if __name__ == "__main__":
    main()
