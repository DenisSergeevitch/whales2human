"""Post-score transfer of T-1544 to the T-1538 verifier."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy
import sys

import numpy as np


root = Path(__file__).parent
verifier = Path(sys.argv.pop(2))
outsider = Path(sys.argv.pop(2))
from hashlib import sha256
assert sha256(verifier.read_bytes()).hexdigest() == (
    "f51d0999d3f543d21deca71c4cf6378703c3963cbeee7f233c31624d7486d0bc")
u = runpy.run_path(str(verifier))
v = u["pinned"](verifier.with_name("id_verifier.py"),
                "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
c = u["pinned"](root / "id_cepstrum.py",
                "9644ed24c744e12b6032eec70715c1648a02153f8788d841e7e4a5f122730126")
with redirect_stdout(io.StringIO()):
    o = u["pinned"](outsider,
                    "ffd3b22b8e0c073406b1209c2e9c515b286d6e762a2b129bd68e7c3f988a924f")
p = o["pulse"]
y, day, keep = p["y"], p["days"], p["keep"]
x = v["features"](p)
x[:, 9:39] = [c["profile"](p, i, -88) for i in p["g"]["idx"]]
# Keep the original lag and anchor checks during stereo extraction.
extract = p["extract"]


def substitute(i):
    _, early, lag, gap, count = extract(i)
    return c["profile"](p, i, -88), early, lag, gap, count


p["extract"] = substitute
idx, queries = u["external"](o, v)
p["extract"] = extract

_, baseline = u["external"](o, v)
both = np.c_[v["features"](p), x]


def agree(train, labels, dates, test):
    first, _ = v["verify"](train[:, :40], labels, dates, test[:, :40])
    second, _ = v["verify"](train[:, 40:], labels, dates, test[:, 40:])
    return [a if a == b else None for a, b in zip(first, second)], None


def replay(x, queries, verify):
    records = []
    for t in p["g"]["score_days"]:
        test = (day == t) & keep
        for hide in sorted(set(y[test])):
            train = (day != t) & (y != hide)
            pred, _ = verify(x[train], y[train], day[train], x[test])
            records.extend((t, hide, a, b) for a, b in zip(y[test], pred))
    records = np.array(records, dtype=object)
    print("masked", v["counts"](records))
    v["report"](records, p["g"]["score_days"])

    pred, _ = verify(x, y, day, queries)
    print("outsiders", list(zip(idx, pred[:13], pred[13:])))
    total = np.zeros(5, dtype=int)
    for t in sorted(set(day)):
        train, test = day < t, day == t
        if len(set(day[train])) < 2:
            print("unsupported", t, test.sum())
            continue
        pred, _ = verify(x[train], y[train], day[train], x[test])
        known = np.isin(y[test], y[train])
        issued = np.array([a is not None for a in pred])
        correct = y[test] == np.array(pred, dtype=object)
        counts = [correct.sum(), (known & issued & ~correct).sum(), (known & ~issued).sum(),
                  (~known & issued).sum(), (~known & ~issued).sum()]
        print(t, counts)
        total += counts
    print("chronological right wrong withheld false rejected", total)


print("cepstrum")
replay(x, queries, v["verify"])
print("agreement")
replay(both, np.c_[baseline, queries], agree)
