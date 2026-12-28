"""T-3279. Audit matched histories and swap donor descents on the same clock."""
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "partner-coda-first-click"))
import lib
import score


def check_shared(info, clicks):
    # The four scored dives excluded by T-3279 posthoc.txt. The fifth
    # (091a, 7803) never contributed a step to the scored table.
    drop = {("090a", 21311), ("090a", 29778), ("090b", 28329), ("091b", 5809)}
    assert ("091a", 7803) not in {r["dive"] for r in info}
    for dive in sorted(drop):
        r, = [x for x in info if x["dive"] == dive and x["ev"]]
        t = clicks[r["L"]]
        j = next(i for i in np.flatnonzero((t >= r["b"]) & (t < r["b"]+5))
                 if score.train_start(t, i))
        k = t[(t >= t[j]) & (t < t[j]+60)]
        other = clicks[r["P"]] + r["shift"]
        d = other[(other > t[j]-6) & (other < t[j]+66)][None, :] - k[:, None]
        hits = max((np.abs(d-lag).min(axis=1) <= .010).sum() for lag in d[abs(d) <= 5])
        print("shared", *dive, hits, len(k))
        assert 2*hits >= len(k)
    return drop


def matches(rows, covered):
    pool = [r for r in rows if not covered or r["covered"]]
    controls = defaultdict(list)
    for r in pool:
        if not r["cue"]:
            controls[r["cell"]].append(r)
    targets = [r for r in pool if r["cue"]]
    if not covered:
        for x in targets:
            if x["ev"]:
                same = [y for y in pool if not y["cue"] and y["L"] == x["L"]
                        and y["dive"] != x["dive"]]
                print("hit", *x["dive"], "cell", *x["cell"], "uses",
                      sum(y["cell"] == x["cell"] for y in targets),
                      "other dive controls by time or depth alone",
                      *(sum(y["cell"][i] == x["cell"][i] for y in same) for i in (0, 1)))
    print("screen", covered, len(pool), len(targets), sum(r["ev"] for r in targets))
    for name, include in [
            ("original", lambda x, y: True),
            ("same_dive", lambda x, y: x["dive"] == y["dive"]),
            ("same_listener", lambda x, y: x["L"] == y["L"] and x["dive"] != y["dive"]),
            ("other_listener", lambda x, y: x["L"] != y["L"])]:
        supported, hits, expected, balanced = 0, 0, 0., 0.
        for i, x in enumerate(targets):
            by_dive = defaultdict(list)
            for y in controls[x["cell"]]:
                if include(x, y):
                    by_dive[y["dive"]].append(int(y["ev"]))
            events = [v for values in by_dive.values() for v in values]
            print("set", covered, name, i, *x["dive"], x["b"]-x["dive"][1],
                  int(x["ev"]), len(events), len(by_dive), sum(events))
            if events:
                supported += 1
                hits += int(x["ev"])
                expected += fmean(events)
                balanced += fmean(fmean(v) for v in by_dive.values())
        print("support", covered, name, supported, hits, expected, balanced)
        if not covered and name == "original":
            assert (len(targets), supported, hits, round(expected, 2)) == (48, 48, 2, .13)


def swap(rows, codas, clicks, depth):
    local = [r for r in rows if r["L"] == "061c"]
    events = sorted((r for r in local if r["ev"]), key=lambda r: r["dive"])
    assert len(events) == len({r["dive"] for r in local}) == 4
    ends = [c["end"] for c in codas["061b"] if c["focal"] == 1]
    k, z = clicks["061b"], depth["061b"]
    matrix = []
    for i, r in enumerate(events):
        age = r["b"] - r["dive"][1]
        values = []
        for donor in events:
            t = donor["dive"][1]+age-r["shift"]
            ok = (k[0] <= t <= k[-1] and 10 <= int(t) < len(z)
                  and np.isfinite(z[[int(t)-10, int(t)]]).all())
            values.append(int(any(t-30 <= end < t for end in ends)) if ok else None)
        assert values[i] == r["cue"]
        matrix.append(values)
        print("assignment", i, *values)
    deranged = Counter()
    for order in permutations(range(4)):
        if all(i != j for i, j in enumerate(order)):
            trial = [matrix[i][j] for i, j in enumerate(order)]
            if None not in trial:
                deranged[sum(trial)] += 1
    print("deranged", sorted(deranged.items()))
    for omit in [None, *range(4)]:
        ids = [i for i in range(4) if i != omit]
        counts = Counter()
        for order in permutations(ids):
            trial = [matrix[i][j] for i, j in zip(ids, order)]
            if None not in trial:
                counts[sum(trial)] += 1
        real = sum(matrix[i][i] for i in ids)
        print("omit", omit, real, sorted(counts.items()),
              sum(n for h, n in counts.items() if h >= real), sum(counts.values()))


def main(csv, clall, folder):
    tags = sorted({t for pair in lib.PAIRS for t in pair})
    for tag in tags:
        lib.check_prh(folder, tag)
    c, k = lib.codas(csv), lib.clicks(clall, tags)
    z = {t: lib.depth(folder, t) for t in tags}
    X, info, counts, listing = score.build(c, k, z)
    cue = score.cue_features(info, listing)[0]
    print("parent", counts)
    assert len(info) == 2008
    drop = check_shared(info, k)
    spans = {t: lib.coverage(c[t]) for t in c}
    rows = []
    for x, r, exposed in zip(X, info, cue):
        if r["dive"] in drop:
            continue
        t = r["b"]-r["shift"]
        rows.append(dict(r, cue=int(exposed), covered=lib.inside(spans[r["P"]], t-30, t),
                         cell=((r["b"]-r["dive"][1])//30, x[0]//50)))
    assert len(rows) == 1843 and sum(r["ev"] for r in rows) == 34
    for covered in (False, True):
        matches(rows, covered)
    swap(rows, c, k, z)


if __name__ == "__main__":
    main(*sys.argv[1:])
