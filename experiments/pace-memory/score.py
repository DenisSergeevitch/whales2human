"""One T-1171 forecast per target and cutoff. Run with --cases for all issues."""
import argparse
import hashlib
import io
import runpy
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def checked(path, expected):
    file = ROOT / path
    if hashlib.sha256(file.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    return file


parent = runpy.run_path(str(checked(
    "pace-cutoff/score.py", "926318d7e86e7d85e6bc8aad0f787399d26e4ca21129925de05d7b3f0c20786c")))
manifest = checked("coda-loudness/tables.sha256",
                   "007e1834203a1e757379951c0d1dbb109ef3b6fbec874c55c49bf4a657ebca01")


def stricter(day, records):
    parts = sorted((manifest.parent / "clicks").glob(day + "-*.txt"))
    data = np.array([s.split("/") for f in parts for s in f.read_text().split()], dtype=np.int64)
    ticks = data[:, 0]
    ticks[:] = ticks.cumsum()
    buf = io.BytesIO()
    np.save(buf, data / [1, 1, 100])
    if [hashlib.sha256(buf.getvalue()).hexdigest(), day + ".npy"] not in [
            line.split() for line in manifest.read_text().splitlines()]:
        raise ValueError(day)
    result = {}
    counts = Counter()
    for k, (times, delay) in records.items():
        marks = np.rint(times * 1e5).astype(int)
        idx = ticks.searchsorted(marks)
        n = ticks.searchsorted(marks, "right") - idx
        keep = (n == 1) & (data[idx.clip(max=len(ticks)-1), 2] >= 1000)
        counts.update(total=len(times), strong=int(keep.sum()), missing=int(sum(n == 0)),
                      ambiguous=int(sum(n > 1)))
        result[k] = times[keep], delay
    print(day, len(records), "tracks", dict(counts))
    return result


class State(NamedTuple):
    pace: float
    change: float
    delay: float
    gaps: np.ndarray


def prefixes(records):
    history = defaultdict(dict)
    for k, (times, delay) in records.items():
        for j in sorted(delay):
            t = (j + 1) * 10
            prefix = times[times < t]
            if j - 1 not in delay or len(prefix) < 18:
                continue
            p = parent["paces"](times, j, "prefix")
            assert p == parent["paces"](np.append(prefix, t), j, "prefix")
            if j in p and j - 1 in p and abs(p[j] - p[j-1]) <= .3:
                history[t][k] = State(p[j], p[j] - p[j-1],
                                      (delay[j] + delay[j-1])/2, np.diff(prefix))
    return history


def peers(group, b):
    target = group[b]
    order = sorted(group, key=lambda a: (abs(group[a].delay - target.delay), a))
    return [a for a in order if abs(group[a].delay - target.delay) >= .5
            and not parent["copy"](group[a].gaps, target.gaps)]


def outcome(records, t, b, state):
    j = t // 10
    p = parent["paces"](records[b][0], j, "prefix")
    return p[j] - state.pace if j in p else None


def status(y):
    return "missing" if y is None else "jump" if abs(y) > .3 else "score"


def earlier(history, t, exclude, delay):
    recent, old = [], []
    control = None
    for u in range(t - 120, max(0, t - 5410), -10):
        group = history.get(u, {})
        ids = group.keys() - exclude
        if t - u < 720:
            recent.extend(group[k].pace for k in ids)
            continue
        old.extend(group[k].pace for k in ids)
        if control is None and len(ids) >= 2:
            o = min(ids, key=lambda k: (abs(group[k].delay - delay), k))
            residual = group[o].change - fmean(group[k].change for k in ids)
            control = (u, o, residual)
    if not recent:
        return "no recent"
    if not old:
        return "no old"
    if control is None:
        return "no old pair"
    return fmean(recent), fmean(old), control


def predict(group, b, ids, past):
    recent, old, (_, _, residual) = past
    h = fmean([recent, old, fmean(group[k].pace for k in ids)])
    m = fmean(group[k].change for k in ids)
    own = -group[b].change / 2
    scene = own + .05 * (h - group[b].pace) + .05 * m
    near = scene + .05 * (group[ids[0]].change - m)
    far = scene + .05 * (group[ids[-1]].change - m)
    return np.array([own, scene, near, far, scene + .05 * residual])


def gain(y, pred):
    return (y - pred[1])**2 - (y - pred[2])**2


def bounds(y, pred):
    if y is None:
        return sorted([gain(-.3, pred), gain(.3, pred)])
    return [gain(np.clip(y, -.3, .3), pred)] * 2


def analyze(day, full, expected, cases):
    strong = stricter(day, full)
    history, strict = prefixes(full), prefixes(strong)
    pairs, flow = Counter(), Counter()
    coverage = defaultdict(Counter)
    samples = defaultdict(list)
    limits, leverage = [], {}
    for t, group in sorted(history.items()):
        other = strict.get(t, {})
        for b in sorted(group):
            ids = peers(group, b)
            if not ids:
                continue
            kept = set(peers(other, b)) if b in other else set()
            past = earlier(history, t, {b, *ids}, group[b].delay) if len(ids) >= 2 else "single"
            flow[past if isinstance(past, str) else "issued"] += 1
            if not isinstance(past, str):
                pred = predict(group, b, ids, past)
            y = outcome(full, t, b, group[b])
            z = outcome(strong, t, b, other[b]) if b in other else None
            pairs[status(y)] += len(ids)
            if status(y) == "score" and status(z) == "score":
                pairs["common"] += len(kept.intersection(ids))
            if isinstance(past, str):
                continue
            arm = "faster" if group[ids[0]].change < 0 else "other"
            selected = status(y) == "score"
            common = selected and kept.issuperset(ids) and status(z) == "score"
            if not selected:
                reason = status(y)
            elif common:
                reason = "common"
            elif not kept.issuperset(ids):
                reason = "lost history"
            else:
                reason = "lost " + status(z)
            coverage[arm][reason] += 1
            limits.append(bounds(y, pred) + bounds(y if common else None, pred))
            u, o, _ = past[2]
            key = t, b, ids[0], ids[-1], u, o
            if selected:
                samples["all"].append((key, y, pred))
                samples["common" if common else "lost"].append((key, y, pred))
            if common:
                strict_pred = predict(other, b, ids, past)
                samples["strong"].append((key, z, strict_pred))
            if cases:
                print("case", day, *key, arm, reason.replace(" ", "_"), y, *pred,
                      *([z, *strict_pred] if common else []))
    print("pairs", dict(pairs), "B times", dict(flow))
    if (pairs["score"], pairs["common"]) != expected:
        raise ValueError("parent coverage mismatch")
    for arm, counts in sorted(coverage.items()):
        print(arm, counts.total(), dict(counts))
    means = {}
    for label in ("all", "common", "strong", "lost"):
        rows = samples[label]
        if not rows:
            print(label, "unsupported")
            continue
        errors = np.array([(y - p)**2 for _, y, p in rows])
        means[label] = errors.mean(axis=0)
        delta = errors[:, 1] - errors[:, 2]
        if len(rows) > 1:
            # Descriptive, after scoring. Reweight only the date losing one B time.
            shift = (delta.mean() - delta)/(len(rows) - 1)
            leverage[label] = (shift.min(), shift.max())
        print(label, len(rows), "worse", sum(delta < 0), means[label],
              "gain", f"{delta.mean():.10f}")
        key, y, p = rows[delta.argmin()]
        print("worst t B A F earlier O", *key, "y", f"{y:.9f}", p)
    if limits:
        means["bounds"] = np.mean(limits, axis=0)
        print("bounds", means["bounds"])
    return means, leverage


def main(cases):
    np.set_printoptions(precision=10, linewidth=130, suppress=True)
    print("MSE order Own Scene Near Far Old. Bounds measured / common only.")
    scores, changes = [], []
    expected = [(1778, 1500), (1531, 1358), (3449, 2781)]
    for (day, records), target in zip(parent["read"]().items(), expected, strict=True):
        means, leverage = analyze(day, records, target, cases)
        scores.append(means)
        changes.append(leverage)
    for label in ("all", "common", "strong", "lost", "bounds"):
        if not all(label in s for s in scores):
            print(label, "unsupported across dates")
            continue
        x = np.array([s[label] for s in scores])
        avg = x.mean(axis=0)
        print(label, "equal dates", avg)
        if label != "bounds":
            print("percent saved", "%.6f" % (100*(1-avg[2]/avg[1])))
            x = x[:, 1] - x[:, 2]
            if all(label in d for d in changes):
                extrema = np.array([d[label] for d in changes])
                print("post hoc omit one B time", x.mean() +
                      np.array([extrema[:, 0].min(), extrema[:, 1].max()])/len(scores))
        print("omit July, September, October", (x.sum(axis=0) - x)/2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    main(parser.parse_args().cases)
