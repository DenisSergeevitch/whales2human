"""Post-score T-1538 transfer. Arguments are input root and T-1535 script."""
from collections import Counter
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np


def pinned(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected script {path}")
    return runpy.run_path(str(path))


def external(o, v):
    # Reuse the original anchor, lag and feature functions on temporary
    # entries indexed outside the training library. No model sees these IDs.
    p, g = o["pulse"], o["g"]
    idx = sorted(o["labels"])
    assert len(idx) == 13 and len(o["groups"]) == 12
    assert not set(idx).intersection(g["idx"])
    blocks = []
    for c in (0, 1):
        profiles, peaks = [], []
        for i in idx:
            t, line = o["times"][i, c], o["linked"][i]
            x = o["resample_poly"](o["audio"][i, c].astype(float), 147, 320)
            g["links"][i] = line, t
            g["audio"][i] = x
            a, _, lag, _, _ = p["extract"](i)
            assert lag == o["peak"](x, t, line, 44100)
            profiles.append(a)
            peaks.append(lag)
        blocks.append(v["features"](dict(p, g={"idx": idx}, peak=peaks,
                                         profile=profiles)))
        for i in idx:
            del g["links"][i], g["audio"][i]
    return idx, np.vstack(blocks)


def main():
    source = Path(sys.argv.pop(2)).resolve()
    v = pinned(Path(__file__).with_name("id_verifier.py"),
               "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
    o = pinned(source, "ffd3b22b8e0c073406b1209c2e9c515b286d6e762a2b129bd68e7c3f988a924f")
    p = o["pulse"]
    x, y, day = v["features"](p), p["y"], p["days"]
    assert x.shape == (231, 40)
    idx, queries = external(o, v)
    assert np.array_equal(x, v["features"](p))
    for model, cols in [("full", slice(None)), ("peak", slice(-1, None))]:
        print("transfer", model)
        pred, support = v["verify"](x[:, cols], y, day, queries[:, cols])
        print("gallery", support)
        for i, a, b in zip(idx, pred[:13], pred[13:]):
            print(i, o["comp"][i], o["labels"][i], a, b)
        print("channel totals", Counter(pred[:13]), Counter(pred[13:]))
        totals = Counter()
        for d in sorted(set(day)):
            train, test = day < d, day == d
            i, j = np.triu_indices(len(y), 1)
            use = train[i] & train[j] & (day[i] != day[j])
            if len(set(y[i[use]] == y[j[use]])) < 2:
                print(d, "unsupported", train.sum(), test.sum())
                continue
            issued, support = v["verify"](x[train, cols], y[train], day[train],
                                           x[test, cols])
            known = set(y[train])
            outcomes = Counter()
            for a, b in zip(y[test], issued):
                if a in known:
                    outcome = "right" if b == a else "withheld" if b is None else "wrong"
                else:
                    outcome = "rejected" if b is None else "false"
                    print("new", d, a, b)
                outcomes[outcome] += 1
            print(d, support, test.sum(), outcomes)
            totals.update(outcomes)
        print("chronological", totals)


if __name__ == "__main__":
    main()
