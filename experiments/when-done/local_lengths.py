"""Forward-only local calibration using lengths versus full local intervals."""

from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import date
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from endpoint import U, CAP, inputs, floor_loss


def length_counts(lengths):
    last = np.zeros(CAP)
    more = np.zeros(CAP)
    for n, frequency in Counter(lengths).items():
        last[min(n, CAP) - 1] += frequency
        more[: min(n - 1, CAP - 1)] += frequency
        more[-1] += frequency * max(0, n - CAP)
    assert last.sum() == len(lengths)
    assert more.sum() == sum(lengths) - len(lengths)
    return last, more


class Data:
    def __init__(self, seqs, first=1):
        rows = [s for s in seqs if len(s) + 1 >= first]
        n = [1 + len(s) for s in rows]
        self.last, self.size = length_counts(n)
        self.size[: first - 1] = 0
        seq = [[] for i in range(CAP)]
        for row in rows:
            for k, x in enumerate(row[first - 1 :], first):
                seq[min(k, CAP) - 1].append(x / U)
        self.samples = [np.sort(g) for g in seq]
        assert [len(v) for v in self.samples] == list(self.size)
        self.all = np.concatenate(self.samples)
        self.n = len(rows)

    def c(self, t):
        return np.array(
            [len(v) - np.searchsorted(v, t, side="right") for v in self.samples]
        )


def lengths_only(source, prior_lengths, t):
    """No local gaps, future row or current day are inputs to this function."""
    ends, more = length_counts(prior_lengths)
    assert np.all(source.size > 0)
    return ends, source.c(t) * (more / source.size)[:, None]


def posterior(last, C):
    q = last.sum() / (last.sum() + C.sum(axis=0))
    return (last[:, None] + q) / (1 + last[:, None] + C)


def evaluate(test, source, lengths, local):
    knots = np.unique(np.concatenate((source.all, local.all, test.all, [0.0, 1.0])))
    knots = knots[knots <= 1.0]
    t = knots[:-1]
    weights = 1000 * np.diff(knots) / test.n
    A = test.c(t)

    def score(p):
        return float(
            (A * p * p + test.last[:, None] * (1 - p) ** 2).sum(axis=0) @ weights
        )

    source_c = source.c(t)
    orig = score(posterior(source.last, source_c))
    adj = score(posterior(*lengths_only(source, lengths, t)))
    ref = score(posterior(local.last, local.c(t)))
    best = score(test.n / (test.n + A.sum(axis=0)))
    assert (
        abs(best - floor_loss(test.n, np.minimum(1000, np.sort(test.all) * 1000)))
        < 1e-8
    )
    return [orig, adj, ref, best]


def validate(rows, source):
    days = defaultdict(list)
    for day, g, z in rows:
        if not z:
            days[date.fromisoformat(day)].append(g)
    by_date = []
    skipped = []
    all_gaps = []
    pool_ids = []
    for day in sorted(days):
        prior = [d for d in days if (day - d).days >= 4]
        test = Data(days[day], 3)
        if not prior or not test.n:
            skipped.append([str(day), test.n])
            continue
        assert max(prior) < day
        earlier = [s for d in sorted(prior) for s in days[d]]
        lengths = [len(s) + 1 for s in earlier]
        scored = evaluate(test, source, lengths, Data(earlier))
        pool_ids.extend([len(by_date)] * len(test.all))
        all_gaps.extend(test.all)
        by_date.append(
            dict(
                day=str(day),
                n=test.n,
                from_days=len(prior),
                prior_rows=len(earlier),
                source=scored[0],
                lengths=scored[1],
                local=scored[2],
                own_oracle=scored[3],
            )
        )
    idx = np.argsort(all_gaps)
    times = np.minimum(1000, np.asarray(all_gaps)[idx] * 1000)
    dayids = np.asarray(pool_ids)[idx]
    n = sum(r["n"] for r in by_date)
    total = {
        name: sum(r["n"] * r[name] for r in by_date)
        for name in ["source", "lengths", "local", "own_oracle"]
    }
    oracle = floor_loss(n, times)
    report = {}
    for name in ("source", "lengths", "local"):
        daygaps = [r["own_oracle"] - r[name] for r in by_date]
        losses = [
            floor_loss(n - r["n"], times[dayids != i])
            - (total[name] - r[name] * r["n"]) / (n - r["n"])
            for i, r in enumerate(by_date)
        ]
        report[name] = dict(
            ms=total[name] / n,
            vs_oracle=oracle - total[name] / n,
            relative_gain=1 - total[name] / (n * oracle),
            day_wins=int(sum(v > 0 for v in daygaps)),
            day_mean=float(np.mean(daygaps)),
            omit_range=[min(losses), max(losses)],
        )
    relative = [x["source"] - x["lengths"] for x in by_date]
    return dict(
        rows=n,
        days=len(by_date),
        unscored=skipped,
        oracle=oracle,
        weighted_daily_oracle=total["own_oracle"] / n,
        scores=report,
        better_than_source=sum(v > 0 for v in relative),
        avg_over_source=float(np.mean(relative)),
        daily=by_date,
    )


def run(grouped):
    source = Data([s for d, s, z in grouped["S19A"]])
    return {name: validate(grouped[name], source) for name in ("S02", "S03")}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("gaps", type=Path)
    print(json.dumps(run(inputs(p.parse_args().gaps)), indent=2, allow_nan=False))
