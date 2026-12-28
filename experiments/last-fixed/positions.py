"""T-4279 follow-up. Score each older position and hold two calls fixed."""

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last  # noqa: E402
import windows  # noqa: E402

CATEGORIES = ("return", "same", "late pair", "early pair", "all different", "blank")


def role_group(row):
    a, b, c = row.roles
    if not (a and b and c):
        return "blank"
    if a == c:
        return "same" if b == c else "return"
    if b == c:
        return "late pair"
    return "early pair" if a == b else "all different"


def partition(data, score, which, names):
    totals = Counter()
    groups = {name: defaultdict(list) for name in names}
    for row, gain in zip(data, score, strict=True):
        if np.isfinite(gain):
            totals[row.day] += 1
            groups[which(row)][row.day].append(gain)
    overall = 0
    print("subset cases dates contribution mean")
    for label, days in groups.items():
        contribution = sum(sum(v)/totals[d] for d, v in days.items()) / len(totals)
        overall += contribution
        within = f"{np.mean([np.mean(v) for v in days.values()]):+.8f}" if days else "undefined"
        print(label, sum(map(len, days.values())), len(days), f"{contribution:+.8f}", within)
    return overall


def examine(data, roles=False):
    """No label in fitting. Group errors of the completed forecast."""
    probs = np.full((len(data), 4), np.nan)
    main = last.predictions(data, last.OLDER, forecasts=probs)
    accepted = np.isfinite(main[:, 0])
    pred = np.zeros_like(probs)
    total = []
    for pos in range(7):
        sample = np.full_like(probs, np.nan)
        score = last.predictions(data, pos, forecasts=sample)
        assert np.array_equal(accepted, np.isfinite(score[:, 0]))
        pred += sample/7
        _, _, points = last.describe(f"slot {pos+1}", data, score)
        g, j, t = points.mean(axis=0)
        print("gain against average shuffle", f"{g-t:+.8f}")
        total.append(g)
    assert np.allclose(pred, probs, rtol=0, atol=1e-11, equal_nan=True)
    _, _, full = last.describe("seven slots", data, main)
    print("mean individual gain, pooling gain",
          f"{np.mean(total):+.8f} {full[:, 0].mean()-np.mean(total):+.8f}")
    assert np.mean(total) <= full[:, 0].mean() + 1e-11
    if roles:
        v = points[:, 0]
        omit = (v.sum()-v)/(len(v)-1)
        print("seventh signs, omissions", *(int(z.sum()) for z in [v>1e-12, abs(v)<=1e-12, v < -1e-12]),
              f"{min(omit):+.8f} {max(omit):+.8f}")
        for fn, levels in [(role_group, CATEGORIES), (lambda w: w.strict_end, (True, False))]:
            assert abs(partition(data, score[:, 0], fn, levels) - v.mean()) < 1e-11
        parts = [(k, gap) for k in CATEGORIES for gap in (True, False)]
        both = partition(data, score[:, 0], lambda w: (role_group(w), w.strict_end), parts)
        assert abs(both - v.mean()) < 1e-11
    fixed = last.predictions(data, last.SIX, check=True)
    last.describe("fixed two", data, fixed)
    last.describe("common fixed two", data, fixed, main)
    last.describe("common fixed one", data, main, fixed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s02", type=Path)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    examine(windows.pacific(args.s02))
    examine(windows.dominica(args.s19a), roles=True)


if __name__ == "__main__":
    main()
