"""Reproduce the two-stage synthetic audit. All counts use whole backgrounds."""
import hashlib
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes
import screen

CAL, TEST = 71483026, 71483027
RULES = ("Energy", "Scan", "Anchored")
NAMES = ("W+", "W-", "P+", "P-")
FAMILIES = ("W2", "P5")


def batch(key):
    panel, mode, start = key
    group = []
    for i in range(start, start+5):
        x = scenes.test_scene(panel, mode, i, calibration=panel == CAL)
        sham = x[1].copy()
        sham[:, 1150:3600] = x[0, :, 1150:3600]
        group.append(np.concatenate([x[:1], sham[None], x[1:] if panel == TEST else x[:0]]))
    scores, labels = screen.score(np.concatenate(group))
    return scores.reshape(5, -1, 3), labels.reshape(5, -1)


def generate(pool, panel):
    keys = [(panel, mode, i) for mode in range(4) for i in range(0, 1000, 5)]
    scores, labels = zip(*pool.map(batch, keys))
    x, y = np.concatenate(scores), np.concatenate(labels)
    assert x.shape == (4000, 2 if panel == CAL else 26, 3)
    assert y.shape == x.shape[:2] and np.array_equal(x[:, 0, :2], x[:, 1, :2])
    return x, y


def cells(pair):
    a, b = pair.T
    result = [int(x.sum()) for x in (a & ~b, b & ~a, a & b, ~a & ~b)]
    assert sum(result) == len(a)
    return result


def splits():
    yield "all", np.ones(4000, bool)
    for m in range(4):
        keep = np.arange(4000)//1000 == m
        yield str(m), keep
        yield "omit"+str(m), ~keep


def screens(test, hits):
    print("screen subset n bg sham either | W2 +only -only both neither | P5 same")
    for j, name in enumerate(RULES):
        for label, keep in splits():
            outcome = hits[keep, :, j]
            neg = outcome[:, :2]
            print(name, label, len(neg), *neg.sum(axis=0), neg.any(axis=1).sum(),
                  *cells(outcome[:, 2:4]), *cells(outcome[:, 4:6]))
        diff = abs(test[:, [2, 4], j] - test[:, [3, 5], j])
        print(name, "max score gap W2 P5", *(f"{v:.7g}" for v in diff.max(axis=0)))


def readout(hits, raw):
    final = np.where(hits, raw, -2)  # -2 screen miss, -1 reader rejection
    print("input screen_miss reject W+ W- P+ P-")
    for i, label in enumerate(("bg", "sham", *NAMES)):
        print(label, *np.bincount(final[:, i]+2, minlength=6))
    print("family subset n | any_label +only -only both neither | correct same",
          "| mixed_any_label mixed_trials")
    for f, name in enumerate(FAMILIES):
        target = final[:, 2+2*f:4+2*f]
        mixed = final[:, 6+6*f:12+6*f]
        for label, keep in splits():
            pair = target[keep]
            print(name, label, len(pair), *cells(pair >= 0),
                  *cells(pair == np.arange(2*f, 2*f+2)),
                  (mixed[keep] >= 0).sum(), mixed[keep].size)
        print(name, "mixed screen passes", *(mixed != -2).sum(axis=0))
        print(name, "mixed reader labels", *(mixed >= 0).sum(axis=0))
    print("shift family | screen +only -only both neither | correct same | wrong_labels")
    for h, first in [(4, 18), (16, 22)]:
        for f, name in enumerate(FAMILIES):
            pair = final[:, first+2*f:first+2*f+2]
            correct = pair == np.arange(2*f, 2*f+2)
            print(h, name, *cells(pair != -2), *cells(correct),
                  ((pair >= 0) & ~correct).sum())
    return final


def verdict(hits, final):
    # Nine one-sided bounds, with the two paired differences twice as wide.
    radius = sqrt(log(9/.05)/(2*len(hits)))
    fp = hits[:, :2, 2].any(axis=1).mean()
    ok = [fp+radius <= .05]
    print("Anchored union FP, upper", f"{fp:.6f}", f"{fp+radius:.6f}", ok[0])
    for f, name in enumerate(FAMILIES):
        pair = hits[:, 2+2*f:4+2*f]
        joint = pair.all(axis=1)
        discord = (pair[:, 0, 2] != pair[:, 1, 2]).sum()
        ok.append(discord == 0)
        print(name, "discordances", discord, "Anchored-only Energy-only both neither",
              *cells(joint[:, [2, 0]]))
        right = final[:, 2+2*f:4+2*f] == np.arange(2*f, 2*f+2)
        mixed = final[:, 6+6*f:12+6*f] >= 0
        checks = [("detect", joint[:, 2].mean(), .75, radius),
                  ("gain", joint[:, 2].mean()-joint[:, 0].mean(), .20, 2*radius),
                  ("read", right.all(axis=1).mean(), .65, radius),
                  ("mixed", mixed.mean(axis=1).mean(), .10, -radius)]
        for label, estimate, target, delta in checks:
            limit = estimate - delta
            ok.append(limit >= target if delta > 0 else limit <= target)
            print(name, label, f"{estimate:.6f}", "lower" if delta > 0 else "upper",
                  f"{limit:.6f}", ok[-1])
    print("all locked conditions", all(ok))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    digest = hashlib.sha256((HERE/"scenes.py").read_bytes()).hexdigest()
    assert digest == "c323040bb4a5751c11b8ed18fc6101fa73d2395393a0f782026452f8bc6fed98"
    assert np.array_equal(screen.D, scenes.SLOTS)
    with Pool(3) as pool:
        cal, _ = generate(pool, CAL)
        ctrl = cal.max(axis=1)
        cutoff = np.sort(ctrl, axis=0)[3959]
        print("Energy Scan Anchored thresholds", *(f"{v:.8f}" for v in cutoff))
        print("calibration alarms", *(ctrl > cutoff).sum(axis=0))
        test, raw = generate(pool, TEST)
    hits = test > cutoff
    screens(test, hits)
    final = readout(hits[:, :, 2], raw)
    verdict(hits, final)
