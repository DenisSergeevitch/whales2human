"""T-1741. Does opening mismatch predict a different return count? See plan.md."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import accumulate
from math import log
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

SEC = 10_000_000
TOL = SEC // 500
DAYS = {
    "2014-04-16": ("106a", 30625, "106b"),
    "2014-04-24": ("114b", 23360, "114a"),
    "2014-04-29": ("119a", 33440, "119b"),
    "2015-03-02": ("061b", 26800),
    "2015-03-19": ("078a", 35570, "078b", "078c"),
    "2015-03-26": ("085a", 34230),
    "2015-03-31": ("090a", None, "090b"),
}
HASHES = {p: h for h, p in (line.split() for line in
          Path(__file__).parents[1].joinpath("inputs.sha256").read_text().splitlines())}


class Call(NamedTuple):
    row: int
    rec: str
    role: int
    t: tuple

    @property
    def start(self):
        return self.t[0]

    @property
    def gap(self):
        return self.t[1]-self.start


class Case(NamedTuple):
    day: str
    b: Call
    a: Call
    y: Call
    context: tuple

    @property
    def change(self):
        return int(len(self.b.t) != len(self.y.t))


def verify(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[key]:
        raise ValueError(f"Unexpected digest for {key}")


def annotations(path, keep=None, key="S01/sperm-whale-dialogues.csv"):
    verify(path, key)
    tags = defaultdict(list)
    if keep is None:
        keep = {tag for group in DAYS.values() for tag in group if isinstance(tag, str)}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[2:6] in keep:
                cols = ["TsTo"] + [f"ICI{j}" for j in range(1, int(row["nClicks"]))]
                t = tuple(accumulate(round(float(row[k])*SEC) for k in cols))
                assert all(x < y for x, y in zip(t, t[1:]))
                tags[rec[2:6]].append(Call(i, rec, int(row["Whale"]), t))
    return tags


def views(tags, folder, days=DAYS):
    for date, (tag, flag, *siblings) in days.items():
        rate = 12.5 if tag in ("133b", "134a") else 10
        name = f"sw{date[2:4]}_{tag}prh{13 if rate == 12.5 else 10}.mat"
        verify(folder/name, "S06/"+name)
        mat = loadmat(folder/name, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        assert mat["fs"] == rate
        motion = np.column_stack((mat["p"], mat["pitch"])).astype(float)
        stop = int(len(motion)*SEC/rate)
        if flag:
            stop = min(stop, flag*SEC)
        if rate == 12.5:
            motion = motion[np.arange((4*len(motion)+4)//5)*5//4]
        disputed = set()
        for other in [tag, *siblings]:
            rows = tags[other]
            print("view", date, other, len(rows), sum(len(c.t) for c in rows),
                  "extent", min(c.start for c in rows)/SEC, max(c.t[-1] for c in rows)/SEC)
            if other == tag:
                continue
            for b in tags[tag]:
                if b.role != 1 or len(b.t) < 2:
                    continue
                gaps = np.diff(b.t)
                if any(c.role == 1 and len(c.t) == len(b.t) and
                       np.max(abs(gaps-np.diff(c.t))) <= TOL for c in rows):
                    disputed.add(b.row)
        segments = defaultdict(list)
        for c in tags[tag]:
            segments[c.rec].append(c)
        print("day", date, "stop", stop/SEC, "segments", len(segments), "disputed", len(disputed))
        for seq in segments.values():
            yield date, sorted(seq, key=lambda c: (c.start, c.row)), motion, stop, disputed


def context(seq, i, motion, shift):
    """No click after issue enters the history, including on an earlier train."""
    b, a = seq[i-1:i+1]
    recent = [c for c in seq[:i] if c.start >= a.start-30*SEC]
    prev = [c for c in recent[:-1] if c.role == 1]
    n = sum(t <= a.t[1] for t in b.t)
    changed = bool(prev) and sum(t <= a.t[1] for t in prev[-1].t) != n
    history = (log(n), n == 5, log(b.gap/SEC), log((a.start-b.start)/SEC),
               len(recent), bool(prev), changed)
    if motion is None:
        return history
    bins = []
    for lag in (1, 6):
        end = (a.start-(lag*SEC)+shift)*10//SEC
        if not 4 <= end < len(motion) or not np.isfinite(motion[end-4:end+1]).all():
            return None
        bins.append(np.median(motion[end-4:end+1], axis=0))
    return (*history, *bins[0], *(bins[0]-bins[1]))


def select(view, shift=0, guard=SEC//10, separate=False, details=False):
    day, seq, motion, stop, disputed = view
    freq = Counter(c.start for c in seq)
    for i, a in enumerate(seq):
        if a.role != 2:
            continue
        if len(a.t) < 2 or freq[a.start] != 1 or a.t[1] >= stop:
            yield "no cue", None
            continue
        if not i or seq[i-1].role != 1 or freq[seq[i-1].start] != 1 or a.start-seq[i-1].start > 30*SEC:
            yield "no recent B", None
            continue
        b = seq[i-1]
        issue = a.t[1]
        if len(b.t) < 2 or b.t[1] > issue or any(a.start <= t <= issue for t in b.t):
            yield "short or active B", None
            continue
        if any(a.start-TOL <= t <= issue for c in seq if c != a for t in c.t):
            yield "busy", None
            continue
        x = context(seq, i, motion, shift)
        if x is None:
            yield "motion", None
            continue
        group = "far" if 4*max(a.gap, b.gap) >= 5*min(a.gap, b.gap) else "near"
        if details:
            cut = [c._replace(t=tuple(t for t in c.t if t <= issue)) for c in seq[:i+1]]
            assert x == context(cut, i, motion, shift)
        # Eligibility after the forecast. Never search ahead for a better return.
        if i+1 == len(seq):
            reason = "missing"
        else:
            y = seq[i+1]
            if freq[y.start] > 1 or y.role != 1:
                reason = "intervening"
            elif y.start-issue < guard:
                reason = "early"
            elif y.start-issue > 5*SEC:
                reason = "late"
            elif y.t[-1] >= stop:
                reason = "stop"
            elif b.t[-1] > issue:
                reason = "resumed"
            elif b.row in disputed or y.row in disputed:
                reason = "credit"
            elif separate and y.start <= a.t[-1]:
                reason = "overlap"
            else:
                yield group+" scored", Case(day, b, a, y, x)
                continue
        yield group+" "+reason, None


def fit(train, y):
    """Newton steps with a line search. The 10 below is twice the penalty."""
    sd = train.std(axis=0)
    keep = train.max(axis=0) != train.min(axis=0)

    def design(z):
        centered = (z[:, keep]-train[:, keep].mean(axis=0))/sd[keep]
        return np.column_stack((np.ones(len(z)), centered))

    if y.min() == y.max():
        return lambda test: np.full(len(test), y.mean()), 0.
    x = design(train)
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0.] + [10.]*(len(beta)-1))

    def loss(b):
        return np.logaddexp(0, (1-2*y)*(x@b)).sum() + 5*(b[1:]@b[1:])

    for _ in range(80):
        p = expit(x@beta)
        grad = x.T@(p-y)+penalty@beta
        if max(abs(grad)) < 1e-7:
            break
        delta = np.linalg.solve((x.T*(p*(1-p)))@x+penalty, grad)
        while loss(beta-delta) > loss(beta)+1e-12:
            delta *= .5
        beta -= delta
    else:
        raise ArithmeticError("No convergence")
    return lambda test: expit(design(test)@beta), beta[-1] if keep[-1] else 0.


def ridge(train, test, y):
    predict, slope = fit(train, y)
    return predict(test), slope


def evaluate(cases, rotate=False, details=False):
    dates = np.array([c.day for c in cases])
    y = np.array([c.change for c in cases], dtype=float)
    a = np.array([log(c.a.gap/SEC) for c in cases])
    if rotate:
        groups = defaultdict(list)
        for j, c in enumerate(cases):
            groups[c.a.rec].append(j)
        for indices in groups.values():
            a[indices] = np.roll(a[indices], 1)
        print("movable", sum(len(g) for g in groups.values() if len(g) > 1))
    base = np.array([c.context for c in cases])
    full = np.column_stack((base, a, abs(a-base[:, 2])))
    scores = []
    for d in sorted(set(dates)):
        test = dates == d
        train = ~test
        forecasts = [np.zeros(test.sum()), np.full(test.sum(), y[train].mean())]
        for width in (11, 12, 13):
            p, slope = ridge(full[train, :width], full[test, :width], y[train])
            forecasts.append(p)
        loss = np.mean((np.array(forecasts)-y[test])**2, axis=1)
        scores.append(loss)
        if details:
            print("fold", d, test.sum(), int(y[test].sum()), *loss.round(7), "slope", round(slope, 6))
            for j, k in enumerate(np.flatnonzero(test)):
                c = cases[k]
                print("case", c.day, c.b.row, c.a.row, c.y.row, c.change,
                      *(f"{p[j]:.9f}" for p in forecasts[2:]))
    avg = np.mean(scores, axis=0)
    print("loss", len(y), int(y.sum()), *avg.round(8), "gain", round(avg[-2]-avg[-1], 8))


def main(csv_path, folder):
    records = list(views(annotations(csv_path), folder))
    for mode, kwargs in [("primary", {"details": True}), ("early bins", {"shift": -SEC}),
                         ("late bins", {"shift": SEC//2}), ("500 ms", {"guard": SEC//2}),
                         ("separate", {"separate": True})]:
        counts, changes, cases = Counter(), Counter(), []
        for record in records:
            for reason, case in select(record, **kwargs):
                counts[reason] += 1
                if case:
                    cases.append(case)
                    changes[reason] += case.change
        print(mode, dict(counts), "changes", dict(changes))
        evaluate(cases, details=mode == "primary")
        if mode == "primary":
            print("scored segments", len({c.a.rec for c in cases}))
            evaluate(cases, rotate=True)
            for day in sorted({c.day for c in cases}):
                print("omit", day, end=" ")
                evaluate([c for c in cases if c.day != day])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
