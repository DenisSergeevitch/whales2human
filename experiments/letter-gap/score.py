"""Reconstruct the third log gap in S03 from Dominica fits at click three."""
from collections import namedtuple
from pathlib import Path
import runpy
import sys

import numpy as np

audit = runpy.run_path("experiments/spectrum-export/audit.py")
Panel = namedtuple("Panel", "day key design target fourth")
RIVALS = ("quadratic", "repeat", "nearest25")


def panel(label, rows):
    valid = audit["valid"]
    prefix = [r for r in rows if len(r[2]) >= 3]
    kept = [r for r in prefix if all(map(valid, r[3][:3]))]
    print(label, "joined, short, invalid gap, kept", len(rows), len(rows)-len(prefix),
          len(prefix)-len(kept), len(kept))
    if not kept:
        raise SystemExit("Insufficient support")
    day, key, text, gaps = zip(*kept)
    switch = np.array([s[1] != s[2] for s in text])
    day = np.array(day)
    print(label, "dates, switches, switch dates, same", len(np.unique(day)), switch.sum(),
          len(np.unique(day[switch])), (~switch).sum())
    if switch.sum() < 20 or len(np.unique(day[switch])) < 5:
        raise SystemExit("Insufficient switch support")
    x, y, z = np.log(np.array(gaps)[:, :3]).T
    design = np.column_stack((np.ones(len(x)), x, y, x*x, x*y, y*y, switch))
    return Panel(day, np.array(key), design, z, np.array([valid(g[3]) for g in gaps]))


def errors(train, test, omit=None):
    use = train.day != omit
    a, b = train.design[use], train.target[use]
    base = np.linalg.lstsq(a[:, :6], b, rcond=None)[0]
    full = np.linalg.lstsq(a, b, rcond=None)[0]
    # The parent reader orders by numeric key. Stable sort preserves that tie rule.
    assert len(b) >= 25 and np.all(np.diff(train.key[use]) > 0)
    q = test.design
    medians = []
    for xy in q[:, 1:3]:
        distance = np.linalg.norm(a[:, 1:3] - xy, axis=1)
        nearest = np.argsort(distance, kind="stable")[:25]
        medians.append(np.median(b[nearest]))
    pred = np.column_stack((q[:, :6] @ base, q[:, 2], medians, q @ full))
    return np.abs(pred - test.target[:, None]), full[-1]


def fmt(values):
    return " ".join(f"{v:.8f}" for v in values)


def daily(test, loss, mask, show=False):
    rows = []
    for d in np.unique(test.day[mask]):
        use = mask & (test.day == d)
        avg = loss[use].mean(axis=0)
        rows.append(avg)
        if show:
            switched = int(test.design[use, -1].sum())
            print(d, use.sum(), switched, use.sum()-switched, fmt(avg))
    return np.array(rows)


def gains(avg):
    return avg[..., :3] - avg[..., 3:4]


def omission_ranges(label, means):
    print(label, "omissions", len(means))
    for name, array in (("loss", means), ("gain", gains(means)),
                        ("relative", 1-means[:, 3:4]/means[:, :3])):
        print(name, "min", fmt(array.min(axis=0)), "max", fmt(array.max(axis=0)))


def main(folder):
    calls, other = audit["data"](folder)
    train = panel("Dominica", calls)
    test = panel("Galapagos", other)
    if len(train.day) < 25 or len(np.unique(test.day)) < 10:
        raise SystemExit("Insufficient training rows or test dates")
    loss, beta = errors(train, test)
    print("Switch coefficient", fmt([beta]))
    print("Mean absolute log errors. Gains are rival minus augmented.")
    print("test_date rows switches same", *RIVALS, "augmented")
    all_rows = np.ones(len(loss), dtype=bool)
    days = daily(test, loss, all_rows, show=True)
    avg = days.mean(axis=0)
    switch = test.design[:, -1].astype(bool)
    print("subset rows dates", *RIVALS, "augmented")
    print("all", len(loss), len(days), fmt(avg))
    for name, mask in (("switch", switch), ("same", ~switch), ("fourth", test.fourth)):
        subset = daily(test, loss, mask)
        print(name, mask.sum(), len(subset), fmt(subset.mean(axis=0)))
    fourth = daily(test, loss, test.fourth).mean(axis=0)

    size = len(days)
    draw = np.random.default_rng(3570).integers(0, size, size=(10000, size))
    ci = np.percentile(gains(days)[draw].mean(axis=1), [2.5, 97.5], axis=0, method="linear")
    drop_test = (days.sum(axis=0)-days)/(size-1)
    omission_ranges("Test", drop_test)
    print("omit_training_date rows_removed switches_removed", *RIVALS, "augmented")
    drop_train = []
    for d in np.unique(train.day):
        refit, _ = errors(train, test, omit=d)
        mean = daily(test, refit, all_rows).mean(axis=0)
        drop_train.append(mean)
        use = train.day == d
        print(d, use.sum(), int(train.design[use, -1].sum()), fmt(mean))
    omission_ranges("Training", np.array(drop_train))

    relative = 1-avg[-1]/avg[:3]
    minimum = gains(drop_test).min(axis=0)
    passed = (relative >= .02) & (ci[0] > 0) & (minimum > 0) & (gains(fourth) > 0)
    print("rival positive_dates gain relative ci_low ci_high min_test_omission fourth_gain pass")
    for j, rival in enumerate(RIVALS):
        print(rival, (gains(days)[:, j] > 0).sum(),
              fmt([gains(avg)[j], relative[j], *ci[:, j], minimum[j], gains(fourth)[j]]), passed[j])
    print("All requirements met", passed.all())
    # Give a locator and derived losses only, with no measured intervals.
    worse = np.flatnonzero(switch & (loss[:, 3] > loss[:, 0]))
    if len(worse):
        i = worse[0]
        print("First switched loss to quadratic by key. S03 date, key, quadratic, augmented",
              test.day[i], test.key[i], fmt(loss[i, [0, 3]]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
