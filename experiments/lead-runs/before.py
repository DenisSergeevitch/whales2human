"""Predict a three-pair lead from the opening alone. Compare opportunities at both landmarks."""

import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from random import Random
from statistics import mean, median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import shifted, summary
from runs import S, date, prepare, read, selected, starts, windows


def outcomes(sample, kind):
    hits = [0, 0, 0, 0]
    for w in sample:
        if kind == "early hold" and not w.switch:
            continue
        j = 0 if (w.switch if kind == "retention" else w.early) else 2
        hits[j] += int(w.held() and (kind == "retention" or w.switch))
        hits[j + 1] += 1
    return hits


def diff(counts):
    a, b, c, d = counts
    return a / b - c / d if min(b, d) > 0 else None


def disjoint(items):
    stop = defaultdict(int)
    for w in items:
        if w.i >= stop[w.key]:
            yield w
            stop[w.key] = w.i + 8


def summarize(title, seq):
    w = windows(seq, 4)
    full = [e for e in w if len(e.calls) == 8]
    print(
        "source",
        title,
        "openings / observed next / changed / followed 3 / changed among those / forecast positive outcomes",
    )
    for early in [True, False]:
        n = sum(
            (v[i + 1].t - v[i].t <= S // 2) == early
            for v in seq.values()
            for i in starts(v)
        )
        z = [e for e in w if e.early == early]
        complete = [e for e in full if e.early == early]
        print(
            " early",
            early,
            n,
            len(z),
            sum(e.switch for e in z),
            len(complete),
            sum(e.switch for e in complete),
            sum(e.switch and e.held() for e in complete),
        )
    for label, s in [("all", full), ("disjoint", list(disjoint(full)))]:
        for metric in ["entry", "retention", "early hold"]:
            scores = outcomes(s, metric)
            print(" ", label, metric, scores, "difference", diff(scores))
    return full


def clusters(full, days):
    for metric in ["entry", "retention", "early hold"]:
        arr = np.array(
            [outcomes((w for w in full if w.day == d), metric) for d in days]
        )
        by = []
        loo = []
        for d, row in zip(days, arr):
            print("day", metric, d, row.tolist())
            if diff(row) is not None:
                by.append(diff(row))
            val = diff(arr.sum(axis=0) - row)
            if val is not None:
                loo.append(val)
        print(
            "matched dates",
            metric,
            len(by),
            "mean",
            round(mean(by), 6),
            "positive",
            sum(u > 0 for u in by),
            "negative",
            sum(u < 0 for u in by),
        )
        print("omit one", metric, "min max", np.round([min(loo), max(loo)], 6).tolist())
        rng = np.random.default_rng(51220)
        groups = rng.integers(0, len(days), size=(50000, len(days)))
        a, b, c, d = arr[groups].sum(axis=1).T
        ok = (b > 0) & (d > 0)
        gap = a[ok] / b[ok] - c[ok] / d[ok]
        print(
            "resampled dates",
            metric,
            "usable",
            len(gap),
            "p2.5,50,97.5",
            np.round(np.percentile(gap, [2.5, 50, 97.5]), 6).tolist(),
        )


def phase(seq):
    def score(s):
        full = [w for w in windows(s, 4) if len(w.calls) == 8]
        return outcomes(full, "entry"), {w.day for w in full}

    observed, days = score(seq)
    ctrls = {}
    for k, v in seq.items():
        who = Counter(x.who for x in v)
        if min(who.values()) >= 4:
            ctrls[k] = (
                max(who),
                v[-1].t - v[0].t + round(median(b.t - a.t for a, b in pairwise(v))),
            )
    rng = Random(51220)
    values = []
    supported = []
    ns = []
    for _ in range(4999):
        data = {
            k: shifted(seq[k], who, rng.randrange(p), p)
            for k, (who, p) in ctrls.items()
        }
        counts, d = score(data)
        a = diff(counts)
        ns.append(counts[1] + counts[3])
        if a is not None:
            values.append(a)
            if days <= d:
                supported.append(a)
    print(
        "entry null, full observed",
        observed,
        "diff",
        diff(observed),
        "dates",
        len(days),
        "n quantiles",
        summary(ns),
    )
    for s in (values, supported):
        print(
            " control",
            len(s),
            summary(s),
            "tail",
            (1 + sum(v >= diff(observed) - 1e-12 for v in s)) / (1 + len(s))
            if s
            else None,
        )


def main(root):
    raw = read(root, "S19A")
    tags = selected(raw)
    seq, _ = prepare(raw, tags)
    full = summarize("main", seq)
    clusters(full, sorted({date(t) for t in tags}))
    summarize("split", prepare(raw, tags, split=True)[0])
    summarize("S01", prepare(read(root, "S01"), tags)[0])
    summarize("May", prepare(read(root, "S04"))[0])
    phase({k: v for k, v in seq.items() if k[1] == 2 and len(v) == len(raw[k[0]])})


if __name__ == "__main__":
    main(sys.argv[1])
