"""Post-review T-1410 single-peak rules. Same arguments as id_distance.py."""
import hashlib
from pathlib import Path
import runpy

import numpy as np

source = Path(__file__).with_name("id_distance.py")
if hashlib.sha256(source.read_bytes()).hexdigest() != (
        "51b0782d8ec91bb9a706145e800afb962f7713435ee20ee1463cc829666b2a3b"):
    raise ValueError("Use T-1410 at b4f8ef7ea")
base = runpy.run_path(str(source))
peak = base["p"]["peak"]
days, keep, y = base["days"], base["keep"], base["y"]
date, hidden, actual = base["rows"][:, :3].T
outside = actual == hidden
correct = np.zeros(len(date), bool)
close = np.zeros_like(correct)
strict = np.zeros_like(correct)
apart = np.zeros_like(correct)
for d, h in sorted(set(zip(date, hidden))):
    train = (days != d) & (y != h)
    test = (days == d) & keep
    idx = np.flatnonzero((date == d) & (hidden == h))
    assert np.array_equal(y[test], actual[idx])
    medians = {i: np.median(peak[train & (y == i)]) for i in set(y[train])}
    for j, lag in zip(idx, peak[test]):
        first, second = sorted(medians, key=lambda i: (abs(lag-medians[i]), i))[:2]
        correct[j] = first == actual[j]
        close[j] = abs(lag-medians[first]) <= 4.41
        strict[j] = abs(lag-medians[first]) <= 1
        apart[j] = abs(medians[first]-medians[second]) > 8.82


def counts(issue, mask):
    return [int(np.sum(mask & condition)) for condition in (
        outside, outside & issue, ~outside, correct & issue,
        ~outside & ~correct & issue, ~outside & ~issue)]


all_rows = np.ones_like(correct)
for name, issue in [("one sample", strict), ("forced", all_rows), ("close", close), ("both", close & apart)]:
    print("review", name, "pooled", counts(issue, all_rows))
    for label in sorted(set(hidden)):
        print("review", name, label, counts(issue, hidden == label))
    for d in sorted(set(date)):
        n, f, k, r, w, _ = counts(issue, date != d)
        old = counts(base["old"], date != d)[1]
        print("review", name, d, counts(issue, date == d),
              "omit", f, old, f/n, r/(r+w) if r+w else np.nan, r/k)
