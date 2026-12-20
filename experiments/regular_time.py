"""T-216. Predict regular activity next minute on a second tag."""
import argparse
import hashlib
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
import rdata

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = (("sw05_199", "abc"), ("sw17_182", "ab"), ("sw17_186", "ab"))
FIELDS = ["depth_first", "depth_mean", "pitch_mean", "fl_rate", "nBUZZ", "BUZZ_prop", "RC_prop"]
MIN = 60000


def load(frame, key):
    rows = frame[frame.Tag_ID == key]
    times = np.rint(rows.Start_UTC.to_numpy()*1000).astype(np.int64)
    x = rows[FIELDS].to_numpy(dtype=float, na_value=np.nan)
    assert np.all(np.diff(times) == MIN)
    assert np.ptp(times-1000*rows.sfromtot.to_numpy()) < .01
    # Filter R missing values before reductions on duration fields.
    durations = x[:, -2:]
    complete = durations[np.isfinite(durations).all(axis=1)]
    assert complete.min() >= 0 and complete.sum(1).max() <= 60.000001
    base = (rows.Session == "Baseline").to_numpy(dtype=bool)
    good = base & np.isfinite(x).all(axis=1)
    return times, x, base, good, rows.index.to_numpy()


def features(x, j):
    d = x[j, 0]
    change = d-x[j-1, 0]
    return [d, change, d-x[j-3, 0], d-x[j-5, 0], abs(change), d > 300, d > 600,
            *x[j-1, 2:], x[j-3:j, -1].mean(), x[j-5:j, -1].mean()]


def matches(donor, recipient, label):
    ta, a, _, valid_a, ida = donor
    tb, b, base, valid_b, idb = recipient
    links = np.searchsorted(ta, tb-90000, side="right")-1
    counts = Counter()
    rows = []
    for j, i in enumerate(links):
        if not base[j] or not np.isfinite(b[j, [0, -1]]).all():
            counts["B session or missing"] += 1
        elif j < 5 or not valid_b[j-5:j].all():
            counts["B history"] += 1
        elif b[j, 0] < 100 or b[j-1, -1] <= 0:
            counts["B depth or inactive"] += 1
        elif i < 5 or tb[j]-ta[i] >= 150000 or not valid_a[i-5:i+1].all():
            counts["A outside or history"] += 1
        elif a[i, 0] < 100 or a[i-1, -1] <= 0:
            counts["A depth or inactive"] += 1
        else:
            assert 30000 <= tb[j]-ta[i]-MIN < 90000
            own = features(b, j)
            cue = features(a, i)+list(a[i, 1:-1])
            context = own+cue+[abs(b[j, 0]-a[i, 1])]
            rows.append((own, cue, context, a[i, -1], b[j, -1], b[j-1, -1],
                         tb[j], ida[i], idb[j], a[i-1, -1], a[i, -2], tb[j]-ta[i]-MIN))
    print("gate", label, len(tb), dict(counts), "kept", len(rows))
    return rows


def fit(rows, column, target):
    x = np.array([r[column] for r in rows])
    y = np.array([r[target] for r in rows])
    mu, sd = x.mean(axis=0), x.std(axis=0)
    z = (x-mu)/sd
    beta = np.linalg.solve(z.T@z+20*np.eye(len(mu)), z.T@(y-y.mean()))
    return lambda v: np.clip((v-mu)/sd@beta+y.mean(), 0, 60)


def loss(y, p):
    return (np.clip(p, 0, 60)-y)**2


def evaluate(rows, models, rng, label, details, own_only):
    own, cue, context, a, y, last, t, ia, ib, prior, buzz, lag = map(np.array, zip(*rows))
    pred, expected, base = [f(v) for f, v in zip(models, [own, cue, context])]
    if own_only:
        base = pred
    update = .1*(a-expected)
    losses = np.array([loss(y, p) for p in (last, pred, base, base+update, base-update,
                                           base+update.mean())])
    shift = np.array([loss(y, base+np.roll(update, k)).mean() for k in range(1, len(y))])
    # At t all outcomes ending by t are available, even across a gap in eligibility.
    corrected = base.copy()
    for j in range(5, len(t)):
        assert t[j]-t[j-1] >= MIN
        corrected[j] += (y-base)[j-5:j].mean()
    calibrated = loss(y, corrected)-loss(y, corrected+update)
    gain = losses[2]-losses[3]
    print("direction", label, len(y), "lead ms", np.unique(lag), "MSE", losses.mean(axis=1),
          "wins ties losses", (gain > 0).sum(), (gain == 0).sum(), (gain < 0).sum(),
          "calibrated saving", calibrated.mean())
    for name, mask in [("active", (prior >= 30) & (last >= 30)),
                       ("no buzz", buzz == 0), ("buzz", buzz > 0)]:
        print(name, mask.sum(), losses[2:4, mask].mean(axis=1) if mask.any() else "NA")
    for j in range(len(t)):
        if details or j in (np.argmin(gain), np.argmax(gain)):
            print("row", label, ia[j], ib[j], *[round(v[j], 6) for v in
                  (a, expected, last, y, pred, base, np.clip(base+update, 0, 60), gain)])
    cross = np.mean((y-pred)*(a-expected))
    power = np.mean((a-expected)**2)
    return (losses.mean(axis=1), rng.choice(shift, 999), calibrated.mean(), t, gain,
            {(label[-1], int(stamp)) for stamp in t[y < 30]}, cross, power)


def run(path, transfer, details, own_only):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check the supplementary release")
    frame = rdata.read_rda(path)["mtab"]
    for prefix, tags in (GROUPS if transfer else GROUPS[:1]):
        data = {tag: load(frame, prefix+tag) for tag in tags}
        cases = {i+j: matches(data[i], data[j], prefix+i+j) for i, j in permutations(tags, 2)}
        if prefix == GROUPS[0][0]:
            train = sum(cases.values(), [])
            models = [fit(train, k, v) for k, v in enumerate([4, 3, 4])]
        if min(map(len, cases.values())) < 2:
            print(prefix, "insufficient for shifts")
            continue
        rng = np.random.default_rng(148)
        out = [evaluate(r, models, rng, prefix+k, details, own_only) for k, r in cases.items()]
        scores = np.mean([o[0] for o in out], axis=0)
        rotations = np.mean([o[1] for o in out], axis=0)
        blocks = [t//(10*MIN) for _, _, _, t, *_ in out]
        gains = [np.mean([o[4][b != k].mean() for b, o in zip(blocks, out)])
                 for k in np.unique(np.concatenate(blocks)) if all((b != k).any() for b in blocks)]
        if own_only:
            cross, power = np.mean([o[-2:] for o in out], axis=0)
            slope = max(cross/power, 0) if power else 0
            print(prefix, "diagnostic B alone, oracle slope, fraction saved without reclipping",
                  slope, slope*cross/scores[1])
        print(prefix, "under 30", len(set.union(*(o[5] for o in out))), "MSE", scores,
              "rotation", rotations.mean(), "tail", (1+(rotations <= scores[3]).sum())/1000,
              "calibrated gain", np.mean([o[2] for o in out]),
              "drop block", (min(gains), max(gains)) if gains else "NA")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--own", action="store_true", help="post hoc B-only update")
    args = parser.parse_args()
    run(args.archive, args.transfer, args.details, args.own)
