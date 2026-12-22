"""Post-review sensitivity. Rebuild risk sets and refit without each eligible sheet."""

import sys
from collections import Counter
from functools import cache
from pathlib import Path

import numpy as np
from scipy.special import logsumexp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import EXTRA, conflicts, covariates, fit, intervals, read

# Reused rows and event ages are identical across most deletions.
at_age = cache(covariates)


def groups(source):
    bad = conflicts(source)
    result = []
    for tag in ("sw140a", "sw140b", "sw143a"):
        spans = [
            (o, a, event, tuple(rows))
            for f, rows in source.items()
            if f.startswith(tag) and f not in EXTRA and rows[0].role is not None
            for o, a, event, _ in intervals(rows, bad, Counter())
        ]
        for i, (origin, age, event, rows) in enumerate(spans):
            if event:
                peers = [at_age(rows, origin + age)]
                peers.extend(at_age(r, o + age) for j, (o, a, _, r) in enumerate(spans)
                             if i != j and a >= age)
                result.append((tag, np.asarray(peers)))
    return result


def compare(src):
    sets = groups(src)
    gains = []
    for day in ("sw140", "sw143"):
        train = [(t, x) for t, x in sets if not t.startswith(day)]
        b, c = fit(train), fit(train, 1)
        gains.append(np.mean([
            logsumexp((x[:, 1:] - x[0, 1:]) @ c) - logsumexp((x - x[0]) @ b)
            for t, x in sets if t.startswith(day)
        ]))
    return np.exp(fit(sets)[0]), *gains


def audit(sheets):
    for name, exclude in [("launch", EXTRA), ("all30", set())]:
        src = {k: v for k, v in sheets.items() if k not in exclude}
        ref = compare(src)
        print(name, "reference", "%.6f %.7f %.7f" % ref)
        if name == "launch":
            np.testing.assert_allclose(ref, [2.102036, .04456, .00417], atol=1e-5)
        estimates = {}
        for file in sorted(src):
            if file in EXTRA or src[file][0].role is None:
                continue
            estimates[file] = compare({k: v for k, v in src.items() if k != file})
            print(file, "%.6f %.7f %.7f" % estimates[file])
        assert len(estimates) == 19
        values = np.array(list(estimates.values()))
        print("range", values.min(0), values.max(0))
        for j in (1, 2):
            print("nonpositive", j, [k for k, v in estimates.items() if v[j] <= 0])


if __name__ == "__main__":
    audit(read(Path(sys.argv[1]) / "S04"))
