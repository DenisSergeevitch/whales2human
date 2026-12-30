"""Independent reconstruction of wearer-join-plan and join-end-audit/plan.

python -IB experiments/join-correction/ending_check.py DATA
Uses only the two pinned CSVs (S01 dates and S19A). No rotations. All
counts and timing are exact until covariates enter the Cox model.
"""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

import numpy as np

SEC = 10**22
SPAN = 60 * SEC
GROUPS = {
    "2014-04-16": "106a 106b", "2014-04-24": "114a 114b", "2014-04-29": "119a 119b",
    "2015-03-02": "061b", "2015-03-19": "078a 078b 078c", "2015-03-26": "085a",
    "2015-03-31": "090a 090b", "2015-04-01": "091a 091b", "2015-04-07": "097a",
    "2015-04-10": "100a 100b", "2016-04-12": "103a", "2016-04-24": "115b",
    "2016-05-12": "133a 133b", "2016-05-13": "134a",
}


class Call(NamedTuple):
    line: int
    tag: str
    role: str
    count: int
    gaps: tuple
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def final(self):
        return self.marks[-1]

    @property
    def complete(self):
        return self.count <= 40 and self.count == len(self.marks)


class Wait(NamedTuple):
    origin: Call
    length: int
    event: Call | None


def ticks(value):
    out = Fraction(value) * SEC
    assert out.denominator == 1
    return int(out)


def csv_rows(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"unexpected digest for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def read(folder):
    dates = {}
    for r in csv_rows(folder / "S01/DominicaCodas.csv",
                      "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"):
        dates[r["codaNUM2018"]] = r["Date"].replace("/", "-")
    votes, streams = defaultdict(Counter), defaultdict(list)
    rows = csv_rows(folder / "S19A/dswp-2014-2016-retagged-maor-2025.csv",
                    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    for i, row in enumerate(rows, 2):
        tag = row["Tag"]
        key = row["codaNUM2018"]
        if key in dates:
            votes[tag][datetime.strptime(dates[key], "%d-%m-%Y").date().isoformat()] += 1
        n = int(row["nClicks"])
        gaps = tuple(ticks(row[f"ICI{k}"]) for k in range(1, min(n, 41)))
        marks = [ticks(row["TsTo"])]
        for g in gaps:
            if g <= 0:
                break
            marks.append(marks[-1] + g)
        streams[tag].append(Call(i, tag, row["Focal"], n, gaps, tuple(marks)))
    assignment = {tag: votes[tag].most_common(1)[0][0] for tag in streams}
    assert assignment == {"sw" + k: d for d, names in GROUPS.items() for k in names.split()}
    shared = set()
    for a, b in combinations(streams, 2):
        if assignment[a] != assignment[b]:
            continue
        for u in streams[a]:
            for v in streams[b]:
                if u.count == v.count and "1.0" in (u.role, v.role):
                    if all(abs(i-j) <= SEC//500 for i, j in zip(u.gaps, v.gaps)):
                        shared.update((u.line, v.line))
    print("flags", len(shared))
    assert len(shared) == 457
    for k, stream in streams.items():
        stream.sort(key=lambda r: (r.start, r.line))
    return assignment, streams, shared


def intervals(stream, shared, counts):
    groups = []
    reaches = []
    for r in stream:
        if not reaches or r.start > reaches[-1] + 30 * SEC:
            groups.append([])
            reaches.append(r.final)
        groups[-1].append(r.line)
        reaches[-1] = max(reaches[-1], r.final)
    until = {line: end for cluster, end in zip(groups, reaches) for line in cluster}
    blocked = [r.final for r in stream if r.role == "0.0" and not r.complete]
    flagged = [r for r in stream if r.line in shared]
    b = [r for r in stream if r.role == "1.0"]
    counts["unknown role"] += sum(not r.role for r in stream)
    for origin, nxt in zip(b, b[1:] + [None]):
        t = origin.final
        if not origin.complete:
            counts["incomplete"] += 1
        elif any(r.start <= t and r.final >= t - SPAN for r in flagged):
            counts["flagged"] += 1
        elif nxt and nxt.start <= t:
            counts["overlap"] += 1
        elif any(v <= t < v + 7*SEC for v in blocked):
            counts["blocked"] += 1
        else:
            stop = min(t + SPAN, until[origin.line])
            event = nxt if nxt and nxt.start <= stop else None
            if event:
                stop = event.start
            for v in blocked:
                if t < v < stop:
                    stop, event = v, None
            for r in flagged:
                if t < r.start <= stop:
                    stop, event = r.start, None
            if stop == t:
                counts["empty"] += 1
            else:
                counts["start" if event else "censored"] += 1
                yield Wait(origin, stop - t, event)


def history(stream, shared):
    a = [r for r in stream if r.role == "0.0"]
    on = [r.start for r in a]
    ends = sorted(r.final for r in a if r.complete)
    own = sorted(r.final for r in stream if r.role == "1.0" and r.complete and r.line not in shared)
    length = max((r.final - r.start for r in a), default=0)

    def features(t, event):
        def entire(idx):
            zone = idx(ends, t-2*SEC)
            return (idx(on, t) > idx(on, t-SEC), idx(ends, t) > zone,
                    zone - idx(ends, t-SPAN), idx(on, t-SEC) - idx(on, t-SPAN),
                    idx(own, t) - idx(own, t-SPAN))
        original, strict = entire(bisect_right), entire(bisect_left)
        # Prefix pseudo-ends use the last visible mark of each A row.
        # The width bound only prunes rows with no marks in the window.
        older = recent = 0
        witness = None
        for r in a[bisect_left(on, t-SPAN-length):bisect_left(on, t)]:
            k = bisect_left(r.marks, t)
            age = t - r.marks[k-1]
            if 2*SEC < age <= SPAN:
                older += 1
            elif age <= 2*SEC:
                recent = max(recent, age)
                if (event and not original[1] and not strict[1] and r.complete and
                        3 <= k < r.count and r.marks[k] > t and age > SEC//4):
                    # Deleting only the strictly future suffix creates a complete
                    # shorter row with its final click in both end windows.
                    witness = (r.line, k, r.count, age/SEC, (r.marks[k]-t)/SEC)
        provisional = (strict[0], recent > SEC//4, older, *strict[3:])
        shifted = bisect_left(on, t-10*SEC) > bisect_left(on, t-11*SEC)
        return (*original, *strict, *provisional, shifted), witness

    return features


def check_future_suffix(stream, shared, t, x, witness):
    """Keep the roles, flags, cluster and risk set fixed. Remove future marks only."""
    line, k, _, _, _ = witness
    index = next(i for i, call in enumerate(stream) if call.line == line)
    r = stream[index]
    assert r.role == "0.0" and r.complete and r.marks[k-1] < t < r.marks[k]
    shorter = r._replace(marks=r.marks[:k], gaps=r.gaps[:k-1], count=k)
    assert shorter.complete and shorter.marks == tuple(s for s in r.marks if s <= t)
    revised = stream[:index] + [shorter] + stream[index+1:]
    after, _ = history(revised, shared)(t, False)
    assert [i for i in range(len(x)) if x[i] != after[i]] == [1, 6]
    assert not x[1] and after[1] and not x[6] and after[6] and x[11] and after[11]


def build(folder):
    assignment, streams, shared = read(folder)
    counts = Counter()
    rows, pointers, dates, witnesses = [], [], [], []
    for tag in sorted(streams):
        stream = streams[tag]
        waits = list(intervals(stream, shared, counts))
        features = history(stream, shared)
        for event in waits:
            if event.event is None:
                continue
            pointers.append(len(rows))
            dates.append(assignment[tag])
            # One risk set per event, observed choice first. Ties repeat the set.
            for w in [event] + [v for v in waits if v is not event and v.length >= event.length]:
                t = w.origin.final + event.length
                x, witness = features(t, w is event)
                if x[0] != x[5]:
                    simultaneous = [r.line for r in stream if r.role == "0.0" and r.start == t]
                    print("onset change", tag, event.event.line, "simultaneous A", simultaneous)
                if witness:
                    check_future_suffix(stream, shared, t, x, witness)
                    witnesses.append((tag, event.origin.line, event.event.line, t/SEC, witness))
                rows.append(x)
    print("eligibility", counts)
    print("prefix failures: tag, B origin/start lines, t, (A line, visible, total, age, wait to next)",
          len(witnesses), witnesses)
    pos = np.array(pointers)
    sizes = np.diff(np.r_[pos, len(rows)])
    data = np.asarray(rows, dtype=float)
    observed = data[pos, 0].sum()
    expected = (np.add.reduceat(data[:, 0], pos) / sizes).sum()
    print("events, risk entries, cue events, equal choices", len(pos), len(data), observed, expected)
    assert counts["start"] == 959 and counts["censored"] == 43
    assert observed == 262 and abs(expected - 135.9031) < .0001
    for before, after in [(0, 5), (5, 10), (0, 10)]:
        diff = data[:, before:before+5] != data[:, after:after+5]
        print("design", before//5, "to", after//5, "changes (on, end, older ends, older starts, own)",
              "events", diff[pos].sum(0), "any", diff[pos].any(1).sum(),
              "all", diff.sum(0), "any", diff.any(1).sum())
    for j in (2, 3, 4, 7, 8, 9, 12, 13, 14):
        data[:, j] = np.log1p(data[:, j])
    return np.asarray(dates), pos, sizes, data


def fit(x, pos, sizes, training):
    """Ridge Cox likelihood with one denominator per event and exact risk sets."""
    beta = np.zeros(x.shape[1])
    identity = np.eye(len(beta))
    chosen = x[pos[training]].sum(0)
    for _ in range(100):
        intensity = np.exp(x @ beta)
        total = np.add.reduceat(intensity, pos)
        weights = intensity * np.repeat(training / total, sizes)
        wx = x * weights[:, None]
        centroid = np.add.reduceat(wx, pos, axis=0)
        score = chosen - centroid.sum(0) - beta
        info = identity + x.T @ wx - centroid.T @ centroid
        step = np.linalg.solve(info, score)
        beta += step
        if np.max(abs(step)) < 1.e-10:
            return beta
    raise ArithmeticError("Newton did not converge")


def evaluate(x, pos, beta):
    linear = x @ beta
    return linear[pos] - np.log(np.add.reduceat(np.exp(linear), pos))


def compare(label, days, pos, sizes, x, replacement=None, omit=None):
    valid = days != omit if omit else np.ones(len(days), dtype=bool)
    folds = np.unique(days[valid])
    beta = fit(x, pos, sizes, valid)
    print(label, "omitted", omit, "beta", beta[0], "HR", math.exp(beta[0]))
    gains, replaced = np.zeros(len(days)), np.zeros(len(days))
    coefs = []
    for day in folds:
        test = days == day
        train = valid & ~test
        full = fit(x, pos, sizes, train)
        base = fit(x[:, 1:], pos, sizes, train)
        coefs.append(full[0])
        gains[test] = (evaluate(x, pos, full) - evaluate(x[:, 1:], pos, base))[test]
        if replacement is not None:
            delta = evaluate(replacement, pos, full) - evaluate(replacement[:, 1:], pos, base)
            replaced[test] = delta[test]
    se = np.std(coefs) * math.sqrt(len(coefs)-1)
    print(" jackknife HR interval", np.exp(beta[0] + np.array([-1., 1.])*1.96*se))
    means = [gains[days == d].mean() for d in folds]
    scored = [v for d, v in zip(folds, means) if (days == d).sum() >= 10]
    print(" positive dates with >=10 events", sum(m > 0 for m in scored), "/", len(scored))
    result = gains[valid]
    print(" LODO gain", result.mean(), "equal date", np.mean(means),
          "positive folds", sum(u > 0 for u in means), "/", len(folds),
          "events +/-/tie", sum(result > 1e-10), sum(result < -1e-10), sum(abs(result) <= 1e-10))
    if replacement is not None:
        print(" test-only 250 ms gain", replaced[valid].mean())
    return gains


def main(folder):
    days, pos, sizes, data = build(folder)
    designs = [np.ascontiguousarray(data[:, i:i+5]) for i in (0, 5, 10)]
    shifted = data[:, [15, 11, 12, 13, 14]]
    results = []
    for name, x in zip(("original", "strict", "250 ms", "10 s earlier"), designs + [shifted]):
        results.append(compare(name, days, pos, sizes, x, designs[2] if name == "original" else None))
    print("date events original strict 250ms shifted")
    for d in np.unique(days):
        print(d, sum(days == d), *(f"{g[days == d].mean():.9f}" for g in results))
    for name, x in (("250 ms", designs[2]), ("10 s earlier", shifted)):
        compare(name, days, pos, sizes, x, omit="2015-03-02")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
