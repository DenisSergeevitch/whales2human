"""Frozen float64 precision challenge plus an integer endpoint tie diagnostic."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys

import numpy as np


DIGEST = "99447f6ed4212a7689e4e2bc37df53593ae52c9a5eff0a402bee2bf0fba44752"
RATES = (None, 288000, 10000, 2000, 1000)


def integer_choice(pre, post):
    # Squared distance in ticks, without any floating point subtraction.
    z = post[0, 1:] - post[0, 0]
    scores = []
    for x in pre:
        delta = x[-1, 1:] - x[-1, 0] - z
        scores.append(sum(int(v)**2 for v in delta))
    winners = [j for j, score in enumerate(scores) if score == min(scores)]
    return winners[0] if len(winners) == 1 else None


def record(c, decision, clean, target, floating):
    c.update(queries=1, correct=int(decision == target),
             wrong=int(decision is not None and decision != target), refused=int(decision is None),
             changed=int(decision != clean), gained=int(decision == target and clean != target),
             lost=int(decision != target and clean == target),
             changed_vs_float=int(decision != floating),
             float_correct_to_tie=int(decision is None and floating == target),
             float_wrong_to_tie=int(decision is None and floating is not None and floating != target))


def score(api, arrivals):
    pre, post = api["fragments"](arrivals)
    assert len(pre) == len(post) == len(arrivals) == 5
    keys = sorted(pre, key=lambda k: tuple(pre[k].ravel()))
    arrays = [pre[k].astype(np.float64) for k in keys]
    counts = defaultdict(Counter)
    for label, x in post.items():
        x = x.astype(np.float64)
        target = keys.index(label)
        clean = api["choose"](dict(enumerate(arrays)), x)
        for rate in RATES:
            if rate is None:
                choices = clean
            else:
                ticks = [np.rint(a * rate).astype(np.int64) for a in arrays]
                late = np.rint(x * rate).astype(np.int64)
                rounded = {i: a / rate for i, a in enumerate(ticks)}
                choices = api["choose"](rounded, late / rate)
                assert choices == api["choose"](dict(reversed(list(rounded.items()))), late / rate)
                exact = integer_choice(ticks, late)
                record(counts[rate, "integer_last"], exact, clean[0], target, choices[0])
            for i, method in enumerate(("last", "linear")):
                record(counts[rate, method], choices[i], clean[i], target, choices[i])
    return counts


def audit(driver):
    if sha256(driver.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the original id-centre-rejoin.py")
    api = runpy.run_path(str(driver))
    totals = defaultdict(Counter)
    for run, index, arrivals in api["scenes"]():
        for (rate, method), counts in score(api, arrivals).items():
            for panel in (run, "all"):
                totals[panel, rate, method].update(counts)
    for (run, rate, method), c in totals.items():
        assert c["queries"] == c["correct"] + c["wrong"] + c["refused"] == (620 if run == "all" else 155)
        base = totals[run, None, "linear" if method == "linear" else "last"]
        assert c["correct"] == base["correct"] + c["gained"] - c["lost"]
        yield dict(run=run, ticks_per_second=rate or "clean", method=method, **c)


if __name__ == "__main__":
    here = Path(__file__)
    module = Path(sys.argv[1]) if len(sys.argv) > 1 else here.with_name("id-centre-rejoin.py")
    rows = list(audit(module))
    with here.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
