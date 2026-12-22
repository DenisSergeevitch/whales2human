"""T-688. Given three clicks, does their source help predict the wearer's turn?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

DEV = ("106a", "114b", "119b", "061b", "078a", "085a", "090b")
LATER = ("097a", "100b", "103a", "115b", "134a")
# W02, in file seconds. No release flag supplied for the five later tags.
RELEASE = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TOL = Decimal(".002")


def checked(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Check the version of {path.name}")
    return path


@dataclass(frozen=True)
class Call:
    tag: str
    row: int
    rec: str
    t: Decimal
    other: bool
    n: int
    gaps: tuple


def calls_by_tag(root, tags):
    days = {tag[:3] for tag in tags}
    calls, ids = defaultdict(list), defaultdict(set)
    with checked(root / "retag.csv", RETAG).open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if tag[:3] not in days:
                continue
            other = {"0.0": True, "1.0": False}[r["Focal"]]
            if int(r["Whale"]) < 1 or other != (int(r["Whale"]) > 1):
                raise ValueError(f"Ambiguous source at line {i}")
            if not other:
                ids[tag].add(r["IDN"])
            gaps = tuple(Decimal(r[f"ICI{k}"] or "0") for k in range(1, 41))
            if min(gaps) < 0:
                raise ValueError(f"Negative interval at line {i}")
            calls[tag].append(Call(tag, i, r["REC"], Decimal(r["TsTo"]),
                                   other, int(r["nClicks"]), gaps))

    disputed = set()
    seen = defaultdict(list)
    for group in calls.values():
        for c in group:
            if c.other:
                continue
            peers = seen[c.tag[:3], c.n]
            for p in peers:
                if c.tag != p.tag and all(abs(x-y) <= TOL for x, y in
                                          zip(c.gaps[:c.n-1], p.gaps)):
                    disputed.update((p.row, c.row))
            peers.append(c)
    wearers = {}
    for tag in tags:
        wearers[tag], = ids[tag]
    return calls, wearers, disputed


def sensors(root, tag):
    pins = Path(__file__).parents[1] / "translator" / "sensors.sha256"
    (pin, name), = (s.split() for s in pins.read_text().splitlines() if f"_{tag}prh" in s)
    fields = ("p", "head", "pitch", "roll")
    mat = loadmat(checked(root / name, pin), variable_names=(*fields, "fs"), squeeze_me=True)
    fs = Decimal(str(mat["fs"]))
    if fs not in (10, Decimal("12.5")):
        raise ValueError(f"Unexpected sampling rate on {tag}")
    values = np.column_stack([mat[k] for k in fields])
    if tag in RELEASE:
        values = values[:int(fs * (RELEASE[tag] - 30))]
    return fs, values


def past(starts, t):
    """Count and age separately for the wearer and the other voices."""
    out = []
    for times in starts:
        i, j = bisect_left(times, t-10), bisect_left(times, t)
        out.extend((j-i, float(t-times[j-1]) if j > i else 10.))
    return out


def measure(c, starts, samples, shift=0, compass=True, early=False):
    # Samples at onset -14, -13, ..., +4 seconds, each floored separately.
    issue = 15 + shift
    end = issue - int(early)
    w = samples[end-8:end+1]
    d, _, pitch, roll = w[-1]
    x = [d, pitch, np.sin(roll), np.cos(roll), d-w[-3, 0], d-w[0, 0], pitch-w[-3, 2]]
    angles = samples[:, 1:] * [int(compass), -1, 1]
    pose = Rotation.from_euler("ZYX", angles)

    def rate(a, b, seconds):
        relative = pose[a].inv() * pose[b]
        return np.log1p(np.degrees(relative.magnitude()) / seconds)

    for step in (1, 2):
        i = np.arange(end-8, end, step)
        x.extend(rate(i, i + step, step))
    repeat = x[-1]
    x.extend(map(float, c.gaps[:2]))
    x.extend(past(starts, c.t + shift))
    return x, rate(issue+1, issue+3, 2), repeat


@dataclass
class Case:
    call: Call
    wearer: str
    forward: tuple
    before: tuple
    tilt: tuple
    early: tuple


def select(root, tags):
    calls, ids, disputed = calls_by_tag(root, tags)
    cases = []
    for tag in tags:
        fs, values = sensors(root, tag)
        seq = sorted(calls[tag], key=lambda c: (c.t, c.row))
        starts = [[c.t for c in seq if c.other == role and c.row not in disputed]
                  for role in (False, True)]
        all_starts = [c.t for c in seq]
        marks = sorted((t, c.row) for c in seq
                       for t in accumulate((g for g in c.gaps if g), initial=c.t))
        times = [t for t, _ in marks]
        count = Counter(codas=len(seq), declared=sum(c.n for c in seq), marks=len(marks),
                        records=len({c.rec for c in seq}))
        ready = Decimal("-Infinity")
        for c in seq:
            t = c.t
            first = (t, t+c.gaps[0], t+sum(c.gaps[:2]))
            if min(c.gaps[:2]) <= 0 or first[-1] > t+1:
                count["prefix"] += 1
            elif c.row in disputed:
                count["credit"] += 1
            elif bisect_right(all_starts, t+1) - bisect_left(all_starts, t-1) > 1:
                count["overlap"] += 1
            elif any(row != c.row for u in first for _, row in
                     marks[bisect_left(times, u-TOL):bisect_right(times, min(t+1, u+TOL))]):
                count["collision"] += 1
            elif t < 14:
                count["history"] += 1
            elif int((t+4)*fs) >= len(values):
                count["end"] += 1
            elif not np.isfinite(values[int((t-14)*fs):int((t+4)*fs)+1]).all():
                count["nonfinite"] += 1
            elif t < ready:
                count["spacing"] += 1
            else:
                ready = t+2
                count["incoming" if c.other else "own"] += 1
                samples = values[[int((t+s)*fs) for s in range(-14, 5)]]
                cases.append(Case(c, ids[tag], measure(c, starts, samples),
                                  measure(c, starts, samples, shift=-6),
                                  measure(c, starts, samples, compass=False),
                                  measure(c, starts, samples, early=True)))
        print(tag, dict(count))
    return cases


def ridge(x, y, train, test):
    a = x[train]
    mu, sd = a.mean(0), a.std(0)
    active = np.ptp(a, axis=0) > 0
    z = (x[:, active] - mu[active]) / sd[active]
    b = y[train].mean()
    w = np.zeros(x.shape[1])
    v = z[train]
    w[active] = np.linalg.solve(v.T @ v + 10*np.eye(v.shape[1]), v.T @ (y[train]-b))
    return b + z[test] @ w[active], w[-1]


def contrasts(cases, dates, history):
    """Incoming minus own. Both means must be present in each comparison."""
    data = defaultdict(list)
    for c, h in zip(cases, history):
        if c.call.tag in dates:
            data[c.call.tag].append((c.call.rec, c.call.other, c.before[1], c.forward[1], h))

    def gap(group):
        own, other = [], []
        for rec, incoming, *values in group:
            (other if incoming else own).append(values)
        if other and own:
            return np.mean(other, axis=0) - np.mean(own, axis=0)

    overall, mixed = [], []
    print("incoming minus own: before, after, predicted after | mixed excerpts")
    for tag in dates:
        group = data[tag]
        result = gap(group)
        if result is not None:
            overall.append(result)
        recs = defaultdict(list)
        for row in group:
            recs[row[0]].append(row)
        matched = [g for rows in recs.values() if (g := gap(rows)) is not None]
        if matched:
            mixed.append(np.mean(matched, axis=0))
        print(tag, result, len(matched), mixed[-1] if matched else "-")
    print("date means", np.mean(overall, axis=0), "mixed", np.mean(mixed, axis=0))


def evaluate(cases, later, channel="forward", *, plant=False, primary=False, rows=None):
    tags = np.array([a.call.tag for a in cases])
    ids = np.array([a.wearer for a in cases])
    incoming = np.array([a.call.other for a in cases])
    x, y, repeat = map(np.array, zip(*(getattr(a, channel) for a in cases)))
    if plant:
        y = np.maximum(0, y - .15*incoming)
    dev = np.isin(tags, DEV)
    full = np.column_stack((x, incoming))
    coef = ridge(full, y, dev, dev)[1]
    dates = [d for d in (LATER if later else DEV) if d in tags]

    def folds(omit=None):
        for tag in dates:
            if tag != omit:
                test = tags == tag
                who = ids[test][0]
                train = dev & (ids != who)
                if omit:
                    train &= tags != omit
                yield train, test

    def forecast(xmat, splits):
        out = np.full(len(tags), np.nan)
        for train, test in splits:
            out[test] = ridge(xmat, y, train, test)[0]
        return out

    pairs = list(folds())
    history = forecast(x, pairs)
    source = forecast(full, pairs)

    def errors(mask):
        return np.array([np.mean((y[mask]-p[mask])**2) for p in (repeat, history, source)])

    all_scores, other_scores, weights = [], [], np.zeros(len(y))
    print(channel, "planted" if plant else "actual", "full training coefficient", round(coef, 7))
    print("tag total incoming source wins/losses | repeat history source | incoming only")
    for tag, (_, test) in zip(dates, pairs):
        a = test & incoming
        weights[test] = 1 / (test.sum() * len(pairs))
        all_scores.append(errors(test))
        if a.any():
            other_scores.append(errors(a))
        delta = (history[test]-y[test])**2 - (source[test]-y[test])**2
        print(tag, test.sum(), a.sum(), (delta > 0).sum(), (delta < 0).sum(),
              all_scores[-1], errors(a) if a.any() else "-")
    for name, scores in (("all", all_scores), ("incoming", other_scores)):
        r, h, s = np.mean(scores, axis=0)
        print(f"{name} repeat={r:.9f} history={h:.9f} source={s:.9f} "
              f"saved={h-s:+.9f} ({100*(1-s/h):+.5f}%)")

    # MSE saved by subtracting c on incoming rows = 2*c*moment - c*c*mass.
    mask = (weights > 0) & incoming
    mass = weights[mask].sum()
    moment = weights[mask] @ (history[mask]-y[mask])
    step = max(0., moment / mass)
    print(f"best cut={step:.7f} max saved={mass*step**2:.9f}")
    if rows:
        with rows.open("x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(("tag", "row", "incoming", "observed", "history", "source", "repeat"))
            for k in np.flatnonzero(weights):
                writer.writerow((tags[k], cases[k].call.row, int(incoming[k]), y[k],
                                 history[k], source[k], repeat[k]))
    if primary:
        contrasts(cases, dates, history)
        gains = []
        for tag in dates:
            reduced = list(folds(tag))
            h = forecast(x, reduced)
            s = forecast(full, reduced)
            gains.append(np.mean([np.mean((y[t]-h[t])**2 - (y[t]-s[t])**2)
                                  for _, t in reduced]))
        se = np.std(gains) * np.sqrt(len(gains)-1)
        print("omit in date order", np.array(gains), "jackknife SE", round(se, 8))
    if not later and (primary or plant):
        groups = defaultdict(list)
        for j, a in enumerate(cases):
            groups[a.call.tag, a.call.rec].append(j)
        recs = [np.array(groups[key]) for key in sorted(groups)]
        rng = np.random.default_rng(429)
        print("recordings", len(recs), "mixed", sum(incoming[g].any() and not incoming[g].all()
                                                    for g in recs))
        tail = 0
        for _ in range(999):
            for g in recs:
                full[g, -1] = np.roll(incoming[g], rng.integers(len(g)))
            alt = forecast(full, pairs)
            tail += weights @ ((alt-y)**2 - (source-y)**2) <= 1e-12
        print(f"rotations at least as good {tail}/999, add-one {(1+tail)/1000:.3f}")


def spaced(cases):
    ready = defaultdict(int)
    for a in cases:
        c = a.call
        if c.t >= ready[c.tag]:
            yield a
            ready[c.tag] = c.t+10


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--later", action="store_true", help="score only the five later dates")
    parser.add_argument("--rows", type=Path, help="new external CSV for every primary forecast")
    args = parser.parse_args()
    np.set_printoptions(precision=8)
    cases = select(args.data, DEV + LATER if args.later else DEV)
    evaluate(cases, args.later, rows=args.rows, primary=True)
    evaluate(cases, args.later, "before")
    evaluate(cases, args.later, "tilt")
    print("10 s spacing")
    evaluate(list(spaced(cases)), args.later)
    print("15 ms floor")
    evaluate([a for a in cases if min(a.call.gaps[:2]) >= Decimal(".015")], args.later)
    if not args.later:
        evaluate(cases, False, plant=True)
    print("post-development checks")
    evaluate(cases, args.later, "early")
    print("without 119b and 090b")
    evaluate([a for a in cases if a.call.tag not in ("119b", "090b")], args.later)
    print("post hoc: omit compass flags from #429")
    flagged = {"106b", "114b", "119b", "134a"}
    evaluate([a for a in cases if a.call.tag not in flagged], args.later)


if __name__ == "__main__":
    main()
