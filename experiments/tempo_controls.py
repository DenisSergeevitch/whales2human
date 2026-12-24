"""Reproduce the development score in #269 and limit where a tempo can move."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
SEED = 20261220
RUNS = 1000


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: str
    start: float
    end: float
    size: int
    tempo: float | None


@dataclass(frozen=True)
class Pair:
    cue: Call
    reply: Call
    history: Call
    baseline: tuple
    tied: bool


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S01 dialogue file against SOURCES.md")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[:6] not in TAGS:
                continue
            start, n = float(row["TsTo"]), int(row["nClicks"])
            gaps = [float(row[f"ICI{k}"]) for k in range(1, n)]
            total = sum(gaps)
            valid = n >= 3 and all(0 < x <= 1 for x in gaps)
            tempo = math.log(total / (n - 1)) if valid else None
            recordings[rec].append(Call(line, rec, row["Whale"], start, start + total, n, tempo))
    for rec in sorted(recordings):
        yield sorted(recordings[rec], key=lambda c: (c.start, c.line))


def select(calls, cue):
    if cue.tempo is None:
        return "invalid"
    others = [o for o in calls if o.role != cue.role]
    if any(cue.start <= o.start <= cue.end or o.start < cue.end < o.end for o in others):
        return "busy"
    following = [o for o in others if cue.end < o.start <= cue.end + 10]
    if not following:
        return "missing"
    reply = following[0]
    history = next((o for o in reversed(others) if o.role == reply.role
                    and cue.start - 60 <= o.start < cue.start), None)
    if not history or history.tempo is None or reply.tempo is None:
        return "invalid_history_or_reply"
    age = cue.start - max(o.start for o in others if o.start < cue.start)
    recent = Counter(o.role == cue.role for o in calls if cue.start - 30 <= o.start < cue.start)
    base = (history.tempo, math.log1p(min(age, 60)), recent[False], recent[True],
            math.log(reply.start - cue.end))
    return Pair(cue, reply, history, base, len(following) > 1 and following[1].start == reply.start)


def ridge(x, y, train):
    """Unscaled units: a unit ridge penalty on standardized slopes is Var(x) here."""
    fit = x[train]
    center, offset = fit.mean(axis=0), y[train].mean()
    u = fit - center
    penalty = np.diag((u * u).mean(axis=0))
    if not penalty.diagonal().all():
        raise ValueError("Unexpected constant training feature")
    slopes = np.linalg.solve(u.T @ u + penalty, u.T @ (y[train] - offset))
    return slopes, offset - center @ slopes


def predict(x, y, folds):
    pred = np.empty_like(y)
    for test in folds:
        slopes, intercept = ridge(x, y, ~test)
        pred[test] = x[test] @ slopes + intercept
    return pred


def means(values, folds):
    return np.array([values[test].mean() for test in folds])


def show(*items):
    print(*(f"{v:.10f}" if isinstance(v, (float, np.floating)) else v for v in items))


def batch_scores(base, y, folds, cues):
    """Solve the last (cue) coefficient after eliminating the baseline slopes."""
    gains = []
    for test in folds:
        x = base[~test]
        center = x.mean(axis=0)
        x = x - center
        h = base[test] - center
        gram = x.T @ x + np.diag((x*x).mean(axis=0))
        target = y[~test]
        w = np.linalg.solve(gram, x.T @ (target - target.mean()))
        err = y[test] - target.mean() - h @ w
        f = cues[:, ~test]
        mu = f.mean(axis=1, keepdims=True)
        f = f - mu
        cross = f @ x
        adjustment = np.linalg.solve(gram, cross.T).T
        denominator = ((1 + 1/len(x)) * (f*f).sum(axis=1)
                       - (cross * adjustment).sum(axis=1))
        slope = (f @ (target - target.mean()) - cross @ w) / denominator
        change = (cues[:, test] - mu - adjustment @ h.T) * slope[:, None]
        gains.append((change * (2*err - change)).mean(axis=1))
    return np.column_stack(gains)


def precision(groups, feature, base, y, folds, loss, actual, scheme, details):
    """Fresh, fixed-size simulation. Preserve the first run separately."""
    rng = np.random.default_rng(20261221)
    n, size = 50000, 250
    tails = 0
    for start in range(0, n, size):
        batch = np.empty((size, len(feature)))
        for ids in groups.values():
            values = feature[ids]
            if scheme == "rotate":
                shift = rng.integers(len(ids), size=(size, 1))
                batch[:, ids] = values[(np.arange(len(ids)) - shift) % len(ids)]
            else:
                batch[:, ids] = rng.permuted(np.broadcast_to(values, (size, len(ids))), axis=1)
        scores = batch_scores(base, y, folds, batch)
        for k in (0, -1):
            pred = predict(np.column_stack((base, batch[k])), y, folds)
            np.testing.assert_allclose(scores[k], means(loss - (pred-y)**2, folds),
                                       rtol=0, atol=1e-12)
        diff = scores.mean(axis=1) - actual.mean()
        if not np.isfinite(diff).all() or np.min(np.abs(diff)) <= 1e-12:
            raise ValueError("Check numerical precision at the tail boundary")
        count = int((diff >= 0).sum())
        tails += count
        if details:
            show("batch", scheme, start, count, diff.min(), diff.mean(), diff.max())
    z = 1.959963984540054
    p = tails / n
    center = (tails + z*z/2) / (n + z*z)
    half = z * math.sqrt(n*p*(1-p) + z*z/4) / (n + z*z)
    show("precision", scheme, n, tails, (1+tails)/(1+n), center-half, center+half)


def controls(pairs, folds, base, y, loss, actual, scheme, options):
    groups = defaultdict(list)
    for i, p in enumerate(pairs):
        c = p.cue
        key = (c.rec[:6] if scheme == "date" else c.rec,
               c.role if scheme in ("role", "rotate") else "*",
               sum(c.size > t for t in (3, 4, 5, 9)))
        groups[key].append(i)
    feature = np.array([p.cue.tempo for p in pairs])
    movable = np.zeros(len(pairs), dtype=bool)
    for ids in groups.values():
        movable[ids] = np.ptp(feature[ids]) > 0
    rng = np.random.default_rng(SEED)
    ref = np.empty((RUNS, len(folds)))
    x = np.column_stack((base, feature))
    for run in range(RUNS):
        for ids in groups.values():
            if scheme == "rotate":
                shift = int(rng.integers(len(ids)))
                source = ids[-shift:] + ids[:-shift]
            else:
                source = rng.permutation(ids)
            x[ids, -1] = feature[source]
        ref[run] = means(loss - (predict(x, y, folds) - y)**2, folds)
        if options.details:
            show("draw", scheme, run + 1, *ref[run])
    gains = ref.mean(axis=1)
    exceed = int((gains >= actual.mean()).sum())
    omitted = (ref.sum(axis=1, keepdims=True) - ref) / (len(folds) - 1)
    excess = (actual.sum() - actual) / (len(folds) - 1) - np.median(omitted, axis=0)
    show("control", scheme, "groups/movable/median/p95/p997619/tail/fraction/min/max",
         len(groups), movable.sum(), *np.quantile(gains, [.5, .95, 1 - .05 / 21]),
         exceed, (1 + exceed) / (1 + RUNS), min(excess), max(excess))
    for j, mask in enumerate(folds):
        show("stratum", scheme, TAGS[j], movable[mask].sum(), np.median(ref[:, j]), excess[j])
    if scheme == "date" and not options.closed:
        check = [f"{v:.5f}" for v in np.quantile(gains, [.5, .95, 1 - .05 / 21])]
        if check != ["0.00102", "0.00323", "0.00613"] or exceed:
            raise ValueError(f"Check #269 date shuffles: {check}, {exceed}")
    if options.precision:
        precision(groups, feature, base, y, folds, loss, actual, scheme, options.details)


def bounds(pairs, folds, saved):
    """The loss contrast is additive across targets with fits fixed."""
    rows = []
    spreads = []
    for tag, mask in zip(TAGS, folds):
        by_reply = defaultdict(list)
        for i in np.flatnonzero(mask):
            by_reply[pairs[i].reply.line].append(i)
        contributions = []
        for reply, ids in by_reply.items():
            # Rows of a recording are already in (start, line) order.
            v = saved[ids]
            contributions.append([v.min(), v.mean(), v[-1], v.max()])
            spreads.append((np.ptp(v), reply, pairs[ids[v.argmin()]].cue.line,
                            pairs[ids[v.argmax()]].cue.line, v.min(), v.max()))
        counts = list(map(len, by_reply.values()))
        rows.append(np.mean(contributions, axis=0))
        show("reply", tag, len(counts), sum(n > 1 for n in counts), max(counts), *rows[-1])
    show("bounds", "min/mean/latest/max", *np.mean(rows, axis=0))
    show("positive", *np.sum(np.array(rows) > 0, axis=0))
    show("spread", *max(spreads))
    for i in (saved.argmin(), saved.argmax()):
        p = pairs[i]
        show("example", p.cue.line, p.reply.line, saved[i])
    files = Counter(p.cue.rec for p in pairs)
    largest = min(files, key=lambda k: (-files[k], k))
    keep = np.array([p.cue.rec != largest for p in pairs])
    smaller = [m & keep for m in folds if (m & keep).any()]
    show("omit_rec", largest, files[largest], len(smaller), means(saved, smaller).mean())


def design(pairs):
    folds = [np.array([p.cue.rec.startswith(tag) for p in pairs]) for tag in TAGS]
    if not all(mask.any() for mask in folds):
        raise ValueError("Inconclusive: empty development date")
    y = np.array([p.reply.tempo for p in pairs])
    base = np.array([p.baseline for p in pairs])
    full = np.column_stack((base, [p.cue.tempo for p in pairs]))
    return folds, y, base, full


def compare_overlap(pairs, overlaps, details):
    folds, y, base, full = design(pairs)
    gain = (predict(base, y, folds) - y)**2 - (predict(full, y, folds) - y)**2
    kept = np.array([p.cue.line not in overlaps for p in pairs])
    durations = []
    same_history = 0
    for i in np.flatnonzero(~kept):
        p = pairs[i]
        # If several other roles intersect, show the earliest by onset.
        other = overlaps[p.cue.line]
        durations.append(1000 * (min(other.end, p.cue.end) - max(other.start, p.cue.start)))
        same_history += p.history.end >= p.cue.start
        if details:
            show("removed", p.cue.line, p.reply.line, other.line, gain[i])
    if durations:
        show("overlap", "pairs/history_intersects/min_ms/median_ms/max_ms/at_least_100ms",
             len(durations), same_history, *np.quantile(durations, [0, .5, 1]),
             sum(value >= 100 for value in durations))
    for tag, mask in zip(TAGS, folds):
        show("retained", tag, (mask & ~kept).sum(), (mask & kept).sum(),
             gain[mask & kept].mean() if (mask & kept).any() else "empty")
    if all((mask & kept).any() for mask in folds):
        show("fixed", means(gain, [mask & kept for mask in folds]).mean())
    return [p for p, ok in zip(pairs, kept) if ok]


def main(options):
    pairs, skipped, overlaps = [], Counter(), {}
    for calls in read(options.s01):
        for cue in calls:
            result = select(calls, cue)
            if isinstance(result, Pair):
                pairs.append(result)
            if options.closed and result not in ("busy", "invalid"):
                hit = next((o for o in calls if o.role != cue.role
                            and o.start <= cue.end and o.end >= cue.start), None)
                if hit:
                    overlaps[cue.line] = hit
                    result = "busy"
            if isinstance(result, str):
                skipped[result] += 1
                if options.details:
                    show("skip", cue.line, result)
    if options.closed:
        pairs = compare_overlap(pairs, overlaps, options.details)
    print("exclusions", sorted(skipped.items()))
    show("pairs/REC/replies/roles_in_REC/ties/unfinished", len(pairs),
         len({p.cue.rec for p in pairs}), len({p.reply.line for p in pairs}),
         len({(p.reply.rec, p.reply.role) for p in pairs}), sum(p.tied for p in pairs),
         sum(p.history.end > p.reply.start for p in pairs))
    folds, y, base, full = design(pairs)
    before, after = predict(base, y, folds), predict(full, y, folds)
    loss, updated = (before - y)**2, (after - y)**2
    saved = loss - updated
    actual = means(saved, folds)
    slope = ridge(full, y, np.ones(len(y), dtype=bool))[0][-1]
    original = [(38, .37715, .36485), (18, .01193, .00714), (11, .21540, .18879),
                (581, .11432, .11157), (78, .04973, .04853), (190, .12044, .12004),
                (102, .05420, .04983)]
    for tag, mask, expected in zip(TAGS, folds, original):
        b, a = loss[mask].mean(), updated[mask].mean()
        show("date", tag, mask.sum(), b, a, b - a)
        if not options.closed and (mask.sum(), round(b, 5), round(a, 5)) != expected:
            raise ValueError(f"Check #269 selection and errors: {tag}")
    show("equal", means(loss, folds).mean(), means(updated, folds).mean(), actual.mean(), slope)
    if not options.closed and (round(slope, 4) != .1171 or round(actual.mean(), 5) != .00749):
        raise ValueError("Check #269 pooled slope or gain")
    if options.details:
        for i, p in enumerate(pairs):
            show("case", p.cue.line, p.reply.line, p.history.line, int(p.tied),
                 int(p.history.end > p.reply.start), *full[i], y[i], before[i], after[i], saved[i])
    for scheme in ("date", "recording", "role", "rotate"):
        controls(pairs, folds, base, y, loss, actual, scheme, options)
    bounds(pairs, folds, saved)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--precision", action="store_true", help="Add the separate 50,000-draw checks")
    parser.add_argument("--closed", action="store_true", help="Exclude all other-role overlap, including endpoints")
    main(parser.parse_args())
