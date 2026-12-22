"""Invented checks. With a pinned PDF argument, also audit stroke time ties."""

from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import MIN, Panel, read
from replay import count, direction, ridge, Prediction, summary, rotations


def panel(length, **series):
    x = list(range(0, length * MIN, MIN))
    marks = {k: [t * MIN for t in ts] for k, ts in series.items()}
    return Panel(length * MIN, x, [20] * len(x), marks, {})


def opportunity():
    blank = panel(100, buzz=[], coda=[], search=[])
    caller = panel(100, buzz=[11, 12, 16, 52, 56], coda=[5], search=[8, 12])
    motion = panel(100, stroke=[32, 32, 34, 35, 36, 48, 48, 49, 52])
    motion.depths[47] = 100
    motion.depths[48] = 10
    # A starts 16 minutes later than B. The first possible decision on B at 44 lacks an earlier depth on A.
    # B at 48 sees A at 32.
    sample = {"222a": (blank, motion), "222b": (caller, panel(100, stroke=[]))}
    (r,), _ = direction(sample, "222a")
    assert r.grid == 12 and r.rate == 0.75 and r.flag == r.future == 1 and r.follow
    assert r.own[:7] == [0.25, 0, 0, 100, 80, 80, 80] and len(r.own) == 28
    assert r.extra[14:16] == [0, 1] and len(r.extra) == 18
    (cap,), _ = direction(sample, "222a", capped=True)
    assert cap.rate == 0.5
    # Later marks cannot change the issued history or the row's inclusion.
    caller.marks["buzz"] = [16 * MIN]  # end of cue is excluded
    (r,), _ = direction(sample, "222a")
    assert r.flag == r.future == 0
    motion.x = motion.x[:48]
    (r,), _ = direction(sample, "222a")
    assert not r.follow and r.rate == 0.75
    assert not direction(sample, "222a", shift=-60)[0]
    motion.depths[47] = 99
    assert not direction(sample, "222a")[0]


def algebra():
    x = np.array([[-1.0, 9], [1, 9]])
    assert np.allclose(ridge(x, np.array([2.0, 4.0]), np.array([[2.0, 33.0]])), [3 + 4 / 32])

    # Error and cue pairs where pooled rows and equal-wearer means disagree.
    def trial(n, error):
        r = np.ones(n)
        z = error * r
        loss = np.array([z * z, z * z, (z - 0.5 * r) ** 2]).T
        return Prediction([None] * n, z, r, loss)

    a, b = trial(10, 1), trial(1, -1)
    score = summary([a, b])
    assert score["gain"] == -0.25 and score["ceiling"] == 0
    assert summary([a])["ceiling"] == 1
    null = rotations(dict(a=a, b=b, c=a, d=b))
    assert null["tail"] == 1 and null["exact_at_least"] == null["possible"] == 100


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep the tests enabled")
    assert count([-1, 0, 0, MIN - 1, MIN], 0, 0, 1) == 3
    p = Panel(5 * MIN, [0, 4 * MIN], [1, 2], {}, {})
    assert p.before(0) is None and p.before(4 * MIN) == 1
    assert p.before(4 * MIN + 1) == 2 and p.before(8 * MIN + 1) is None
    opportunity()
    algebra()
    print("Boundaries, forecast inputs, clock direction, ridge and weights passed")
    if len(sys.argv) == 2:
        for tag, (_, motion) in read(Path(sys.argv[1])).items():
            times = Counter(motion.marks["stroke"])
            total = sum(times.values())
            shared = sum(n for n in times.values() if n > 1)
            print(tag, shared, "of", total, "stroke fills share a time with another fill")
