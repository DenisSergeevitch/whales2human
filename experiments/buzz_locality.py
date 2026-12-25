"""T-273. Replay a new-buzz forecast from A's earlier feeding depths."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import warnings

import numpy as np
import rdata
from scipy.optimize import brentq
from scipy.special import expit

TRAIN = ("Manuscript_mtab_etab.Rd",
         "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
         ("199a 199b 199c", "182a 182b", "186a 186b"))
TEST = ("Supplementary_data.Rdata",
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
        ("241a 241b", "244a 245a", "255b 255c", "259a 259b"))
WEIGHT = np.log(2)


@dataclass
class Track:
    row: np.ndarray
    time: np.ndarray
    baseline: np.ndarray
    depth: np.ndarray
    stroke: np.ndarray
    buzz: np.ndarray

    def complete(self, start, stop):
        return (0 <= start and stop <= len(self.time)
                and self.baseline[start:stop].all()
                and np.isfinite([x[start:stop] for x in
                                 (self.depth, self.stroke, self.buzz)]).all())


def tracks(folder, archive):
    filename, digest, groups = archive
    path = folder / filename
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {filename}")
    with warnings.catch_warnings():
        # Preserve raw POSIX seconds, including fractional seconds.
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        data = rdata.read_rda(path)
    m = data["mtab"]
    if archive == TRAIN:
        tag, clock, stroke, buzz = "Tag_ID", "Start_UTC", "fl_rate", "nBUZZ"
        base = (m.Session == "Baseline").fillna(False).to_numpy(bool)
    else:
        tag, clock, stroke, buzz = "ind", "datetime", "fluken", "BUZZ_pres"
        base = data["fitBool_baseline"]
    out = {}
    for name in " ".join(groups).split():
        i = np.flatnonzero(m[tag].str.endswith(name))
        t, d, s, y = (m[k].to_numpy(float)[i] for k in (clock, "depth_first", stroke, buzz))
        assert len(i) and np.all(np.diff(t) == 60) and m[tag].iloc[i].nunique() == 1
        assert np.all(y[np.isfinite(y)] >= 0)
        assert np.all(y[np.isfinite(y)] % 1 == 0)
        out[name] = Track(i + 1, t, base[i], d, s, np.where(np.isfinite(y), y > 0, np.nan))
    return out


def history(b, i):
    """Everything except current depth comes from completed B minutes."""
    d = b.depth[i-10:i+1]
    v = np.diff(d)
    s, y = b.stroke[i-10:i], b.buzz[i-10:i]
    return [d[-1], d[-1]**2, v[-1], abs(v[-1]), v[-3:].mean(),
            abs(v[-3:]).mean(), v.mean(), s[-1], s[-5:].mean(),
            y[-5:].sum(), y[:-5].sum()]


def blocks(x):
    return x.reshape(4, 5).mean(axis=1)


def context(a, j, depth):
    """j is the exclusive stop of the 20-minute A window."""
    w = slice(j-20, j)
    x, s, y = a.depth[w], a.stroke[w], a.buzz[w]
    k = 1 / (1 + ((x - depth) / 100)**2)
    v = np.diff(x)
    return [x[-1], x.mean(), v[-1], abs(v).mean(), s[-1], s.mean(),
            y[-1], *blocks(y), *blocks(k)]


def contrast(depths, flags, depth):
    k = 1 / (1 + ((depths - depth) / 100)**2)
    # Same offset across all windows of an experiment in each control.
    index = np.arange(20)
    shifted = flags[(index - index[:, None]) % 20]
    # Preserve all the buzz predictors already in context. Rotate 5,5,5,4,1.
    local = shifted.copy()
    for start, size in [(0, 5), (5, 5), (10, 5), (15, 4), (19, 1)]:
        offsets = (np.arange(size) - index[:, None]) % size
        local[:, start:start+size] = flags[start + offsets]
    deepest = np.zeros(20)
    deepest[np.argsort(-depths, kind="stable")[:int(flags.sum())]] = 1
    marks = np.vstack([shifted, local, deepest])
    n = flags.sum()
    result = marks @ k / n - (1 - marks) @ k / (20 - n)
    # The local mean is reproducible without the within-block order.
    parts = np.split(flags, [5, 10, 15, 19])
    fraction = np.concatenate([np.full(len(x), x.mean()) for x in parts])
    pooled = fraction @ k / n - (1 - fraction) @ k / (20 - n)
    assert abs(pooled - result[20:40].mean()) < 1e-12
    return result


@dataclass
class Case:
    group: str
    b: str
    row: int
    a: str
    first: int
    last: int
    lead: float
    own: list
    both: list
    c: np.ndarray
    y: float


def select(tags, groups, gap=2, older=0, end=False):
    cases = []
    for names in groups:
        ring = names.split()
        counts = Counter()
        marked = set()
        for bn, an in zip(ring, ring[1:] + ring[:1]):
            b, a = tags[bn], tags[an]
            for i, t in enumerate(b.time):
                counts["all"] += 1
                # Last allowed A minute starts at or before t - 120 s.
                j = np.searchsorted(a.time, t - 120 - 60*older, side="right")
                if not b.baseline[i]:
                    counts["phase"] += 1
                elif not np.isfinite(b.depth[i]) or b.depth[i] < 100:
                    counts["depth"] += 1
                elif not b.complete(i-10, i):
                    counts["B_history"] += 1
                elif b.buzz[i-gap:i].any():
                    counts["recent_B"] += 1
                elif (not a.complete(j-20, j)
                      or t - a.time[j-1] >= 180 + 60*older):
                    counts["A_history"] += 1
                elif a.buzz[j-20:j].sum() in (0, 20):
                    counts["uniform_A"] += 1
                elif end and (j == len(a.time) or not np.isfinite(a.depth[j])):
                    counts["no_end"] += 1
                elif not np.isfinite(b.buzz[i]):
                    counts["no_outcome"] += 1
                else:
                    lead = t - a.time[j-1] - 60
                    assert 60 <= lead - 60*older < 120
                    own = history(b, i)
                    both = own + context(a, j, b.depth[i])
                    marked.update(a.row[j-20:j][a.buzz[j-20:j] == 1])
                    c = contrast(a.depth[j-20+end:j+end], a.buzz[j-20:j], b.depth[i])
                    cases.append(Case(ring[0][:3], bn, b.row[i], an, a.row[j-20],
                                      a.row[j-1], lead, own, both, c, b.buzz[i]))
                    counts["used"] += 1
        print(names, dict(counts), "distinct marked A minutes", len(marked))
    return cases


def predict(train, test, key):
    x = np.array([getattr(r, key) for r in train])
    y = np.array([r.y for r in train])
    mean, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    design = np.column_stack([np.ones(len(x)), (x - mean) / sd])
    beta = np.zeros(design.shape[1])
    ridge = np.diag([0] + [10] * len(mean))
    for _ in range(50):
        p = expit(design @ beta)
        gradient = design.T @ (p - y) + ridge @ beta
        if max(abs(gradient)) < 1e-8:
            break
        hessian = (design.T * (p * (1 - p))) @ design + ridge
        beta -= np.linalg.solve(hessian, gradient)
    else:
        raise ArithmeticError("Logistic fit failed to converge")
    z = np.array([getattr(r, key) for r in test])
    return beta[0] + ((z - mean) / sd) @ beta[1:]


def loss(logits, y):
    return np.logaddexp(0, (1 - 2*y) * logits)


def bound(z, c, y, weights):
    """Convex log loss. Its derivative is monotone in cue weight."""
    def slope(w):
        return weights @ ((expit(z + w*c) - y) * c)

    if not np.any((1 - 2*y) * c > 0) and np.any(c):
        return f"best_weight=infinity limiting_loss={weights @ (loss(z, y) * (c == 0)):.8f}"
    best = 0.
    if slope(0) < 0:
        hi = 1.
        while slope(hi) < 0:
            hi *= 2
        best = brentq(slope, 0, hi)
    optimum = weights @ loss(z + best*c, y)
    return f"slope={slope(0):+.8f} best_weight={best:.6f} best_loss={optimum:.8f}"


def placement(rows, own, both):
    """Post hoc: does the exact minute help beyond local counts?"""
    y = np.array([r.y for r in rows])
    c = np.array([r.c[0] for r in rows])
    coarse = np.array([r.c[20:40].mean() for r in rows])
    groups = np.array([r.group for r in rows])
    wearers = np.array([r.b for r in rows])
    disjoint = np.zeros(len(y), dtype=bool)
    last = {}
    for i, r in enumerate(rows):
        if r.first > last.get(r.b, 0):
            disjoint[i] = True
            last[r.b] = r.last
    print("placement: subset starts/n, then baseline, counts, exact, optimum on remainder")
    masks = [(g, groups == g) for g in sorted(set(groups))]
    masks += [(b, wearers == b) for b in sorted(set(wearers))]
    masks += [("all", np.ones(len(y), dtype=bool)), ("disjoint", disjoint)]
    for name, take in masks:
        ids = groups[take]
        sizes = Counter(ids)
        w = np.array([1 / (len(sizes) * sizes[g]) for g in ids])
        print(name, int(y[take].sum()), "/", len(ids))
        for label, z in [("own", own), ("context", both)]:
            avg = z + WEIGHT * coarse
            values = [w @ loss(v[take], y[take]) for v in (z, avg, z + WEIGHT*c)]
            print(" ", label, *(f"{v:.8f}" for v in values),
                  bound(avg[take], (c - coarse)[take], y[take], w))


def score(train, test, details=False, explain=False):
    """With no separate test, hold out one training experiment at a time."""
    sample = train if test is None else test
    table, shifts, all_rows, ordered = [], [], [], []
    print("group n starts C+ starts+ C- starts- own context cue deepest gain")
    for g in sorted({r.group for r in sample}):
        rows = [r for r in sample if r.group == g]
        fit = train if test is not None else [r for r in train if r.group != g]
        z0, z = (predict(fit, rows, key) for key in ("own", "both"))
        y = np.array([r.y for r in rows])
        contrasts = np.stack([r.c for r in rows], axis=1)
        c = contrasts[0]
        losses = loss(z + WEIGHT * contrasts, y)
        stats = [loss(z0, y).mean(), loss(z, y).mean(), losses[0].mean(), losses[-1].mean()]
        gain = stats[1] - stats[2]
        print(g, len(y), int(y.sum()), sum(c > 0), int(y[c > 0].sum()),
              sum(c < 0), int(y[c < 0].sum()), *(f"{v:.8f}" for v in [*stats, gain]))
        print(" ", bound(z, c, y, np.full(len(y), 1 / len(y))))
        if details:
            for r, p0, p, q in zip(rows, z0, z, c):
                print("case", r.b, r.row, r.a, r.first, r.last, f"{r.lead:.1f}",
                      int(r.y), f"{q:.12f}", f"{expit(p0):.12f}", f"{expit(p):.12f}",
                      f"{expit(p + WEIGHT*q):.12f}",
                      f"{loss(p, r.y) - loss(p + WEIGHT*q, r.y):+.12f}")
        table.append(stats)
        shifts.append(losses[:-1].mean(axis=1))
        ordered.extend(rows)
        all_rows.append(np.stack([z, c, y, np.full(len(y), 1 / len(y)), z0]))
    own, base, cue, decoy = np.mean(table, axis=0)
    print("equal groups", *(f"{v:.8f}" for v in (own, base, cue, decoy, base-cue)))
    z, c, y, weights, z0 = np.hstack(all_rows)
    print("overall", bound(z, c, y, weights / len(table)))
    errors = [(expit(v) - y)**2 for v in (z0, z, z + WEIGHT*c)]
    print("Brier own/context/cue", np.round(np.array(errors) @ weights / len(table), 8))
    print("improved/worse", sum((2*y-1)*c > 0), sum((2*y-1)*c < 0))
    print("lead s", round(min(r.lead for r in ordered), 1),
          round(max(r.lead for r in ordered), 1))
    gains = np.array(table)[:, 1] - np.array(table)[:, 2]
    print("gain dropping each", np.round((gains.sum() - gains) / (len(gains)-1), 8))
    for label, start in [("rotations", 0), ("within blocks", 20)]:
        null = np.array([0.])
        for part in shifts:
            null = np.add.outer(null, part[start:start+20]).ravel()
        null /= len(shifts)
        print(label, "<= real", sum(null <= cue + 1e-14), "/", len(null),
              "loss quantiles", np.round(np.quantile(null, [.025, .5, .975]), 8))
    if explain:
        placement(ordered, z0, z)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    train_tags = tracks(args.folder, TRAIN)
    trial = TEST if args.transfer else TRAIN
    tags = tracks(args.folder, TEST) if args.transfer else train_tags
    training = select(train_tags, TRAIN[2])
    for name, options in [("primary", {}), ("longer gap", dict(gap=5)),
                          ("end depths", dict(end=True)), ("older A", dict(older=1))]:
        print(name)
        if args.transfer:
            score(training, select(tags, trial[2], **options),
                  args.details and not options, explain=not options)
        else:
            sample = select(tags, trial[2], **options) if options else training
            score(sample, None, args.details and not options, explain=not options)
