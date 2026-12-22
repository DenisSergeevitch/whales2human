"""T-739. Swap two completed buzz indicators at the same forecast time."""
import argparse
import hashlib
import warnings
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
MIN = 600  # tenths of seconds
TAGS = ("255b", "255c", "254a")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S160W release")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        obj = rdata.read_rda(path)
    m = obj["mtab"]
    m["base"] = obj["fitBool_baseline"]
    tags = {}
    for tag in TAGS:
        g = m[m.ind == "sw19_"+tag].sort_values("datetime")
        raw = g.datetime.to_numpy(float)*10
        t = np.rint(raw).astype(np.int64)
        if np.max(abs(t-raw)) > .0001 or not np.all(np.diff(t) == MIN):
            raise ValueError("Unexpected minute grid")
        tags[tag] = (t, g.index.to_numpy(int), g.base.fillna(False).to_numpy(bool),
                     g.depth_first.to_numpy(float, na_value=np.nan),
                     g.BUZZ_pres.to_numpy(float, na_value=np.nan))
        print(tag, len(g), "baseline", sum(tags[tag][2]))
    return tags


def cases(tags, a, b, guard, masked, details, include_agreement=False):
    bt, br, bm, d, bz = tags[b]
    at, ar, am, _, az = tags[a]
    ct, cr, cm, _, cz = tags["254a"]
    origin = max(at[0], bt[0], ct[0])
    counts = Counter()
    for i, t in enumerate(bt):
        j = bisect_right(at, t-(guard+1)*MIN)-1
        k = bisect_right(ct, t-(guard+1)*MIN)-1
        if i < 2 or i+1 == len(bt):
            counts["edge"] += 1
            continue
        if min(j, k) < 0 or t >= min(at[-1], ct[-1])+(guard+2)*MIN:
            counts["coverage"] += 1
            continue
        if masked and not (bm[i-2:i+2].all() and am[j] and cm[k]):
            counts["mask"] += 1
            continue
        if not np.isfinite(d[i-2:i+2]).all() or not np.isin([bz[i-1], az[j], cz[k]], [0, 1]).all():
            counts["invalid"] += 1
            continue
        if d[i] < 20:
            counts["shallow"] += 1
            continue
        counts[str(int(az[j]))+str(int(cz[k]))] += 1
        if not include_agreement and az[j] == cz[k]:
            continue
        ages = [(t-x-MIN)/10 for x in (at[j], ct[k])]
        assert all(60*guard <= x < 60*(guard+1) for x in ages)
        prev, last, y = abs(np.diff(d[i-2:i+2]))
        p = (prev+last)/2
        pred = [p*(1-.25*x) for x in (az[j], cz[k], 0, 1)]
        err = [float(abs(v-y)) for v in pred]
        block = (t-origin)//(10*MIN)
        if details:
            print("case", guard, int(masked), b, br[i], ar[j], cr[k], block,
                  *ages, int(az[j]), int(bz[i-1]), int(last < prev), y, *pred, *err)
        yield b, block, bool(bz[i-1]), last < prev, bool(az[j]), int(br[i]), err
    print(b, dict(counts))


def score(rows):
    if not rows:
        return []
    return [mean(col) for col in zip(*(r[-1] for r in rows))]


def balanced(rows):
    scores = [score([r for r in rows if r[0] == b]) for b in TAGS[:2]]
    return [mean(col) for col in zip(*scores)]


def report(tags, guard, masked, details):
    print("guard", guard, "baseline", masked)
    rows = []
    for a, b in (TAGS[:2], TAGS[1::-1]):
        part = list(cases(tags, a, b, guard, masked, details))
        print("direction", b, len(part), score(part))
        rows.extend(part)
    print("equal", len(rows), balanced(rows))
    for idx, name in enumerate(("buzz", "slowing", "A positive"), 2):
        for value in (False, True):
            subset = [r for r in rows if r[idx] == value]
            print(name, value, len(subset), score(subset))
    omissions = []
    for block in sorted({r[1] for r in rows}):
        subset = [r for r in rows if r[1] != block]
        s = balanced(subset)
        omissions.append([s[0]-x for x in s[1:]])
        print("omit", block, len(subset), s)
    print("ranges", len(omissions), [(min(c), max(c)) for c in zip(*omissions)])
    return {(r[0], r[5]): r for r in rows}


def intersect(now, older):
    common = now.keys() & older.keys()
    flipped = {k for k in common if now[k][4] != older[k][4]}
    for label, table in (("latest", now), ("older", older)):
        for group, keys in (("common", common), ("flip", flipped),
                            ("only", table.keys()-common)):
            subset = [table[k] for k in sorted(keys)]
            print(label, group, len(keys), dict(Counter(r[0] for r in subset)),
                  balanced(subset), "pooled A-C total", sum(r[-1][0]-r[-1][1] for r in subset))


def fixed_targets(tags, latest, older):
    tables = []
    for lag in (0, 1):
        tables.append({(r[0], r[5]): r for a, b in (TAGS[:2], TAGS[1::-1])
                       for r in cases(tags, a, b, lag, True, False, True)})
    shared = sorted(tables[0].keys() & tables[1].keys())
    print("disagreements outside fixed targets",
          sorted(latest.keys()-set(shared)), sorted(older.keys()-set(shared)))
    for lag, table in enumerate(tables):
        rows = [table[k] for k in shared]
        for b in TAGS[:2]:
            part = [r for r in rows if r[0] == b]
            print("fixed", lag, b, len(part), score(part))
        print("fixed", lag, len(rows), balanced(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    data = load(args.file)
    latest = report(data, 0, True, args.rows)
    older = report(data, 1, True, args.rows)
    report(data, 0, False, args.rows)
    intersect(latest, older)
    fixed_targets(data, latest, older)
