"""Follow-up after scoring. All opening and other-click labels here are offline."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import clocks, prepare
from audio import decode, detector, features, logistic
from replay import read


def challenge(root):
    sheets = read(root)
    data = prepare(root, sheets)
    for day in ("140", "143"):
        test = [f for f in data if f[2:5] == day]
        train = [f for f in data if f not in test]
        scores = detector(data, train, test)
        paired, peaks, sets = [], [], []
        for names in (train, test):
            panel = []
            for f in names:
                x, levels, marks = data[f]
                rows, z = sheets[f], scores[f]
                others = [r for r in rows if r.role == 0]
                times = [int(100 * t) for r in others for t in r.clicks]
                panel_f = list(clocks(rows, levels, z))
                if names is test:
                    cut = panel_f[len(panel_f) // 2][0]
                    raw = decode(root / (f + ".flac"))
                    prefix, noise = features(raw[: 600 * cut])
                    np.testing.assert_allclose(prefix, x[:cut], rtol=0, atol=1e-10)
                    np.testing.assert_allclose(noise, levels[:cut], rtol=0, atol=1e-10)
                    for r in others:
                        a, b = (int(100 * t) for t in r.clicks[:2])
                        paired.append([a < 100, a == b, z[a] > z[b], levels[a, 0] > levels[b, 0]])
                for i, base, cue, _, marked, _, y, *_ in panel_f:
                    lo, hi = i - 80, i - 20
                    clicks = int(any(lo <= t < hi for t in times))
                    true = np.flatnonzero(marks[lo:hi]) + lo
                    assert bool(len(true)) == bool(marked)
                    if names is test and marked:
                        best = lo + z[lo:hi].argmax()
                        distance = abs(best - true).min()
                        peaks.append([distance == 0, distance <= 1, y])
                    panel.append([*base, clicks, marked, cue, max(z[true], default=0), y])
            sets.append(np.array(panel))
        print(
            day,
            "paired",
            len(paired),
            "early/same frame/first wins/level wins",
            np.sum(paired, axis=0),
        )
        print("marked bands", len(peaks), "exact/adjacent/starts", np.sum(peaks, axis=0))
        a, b = sets
        losses = []
        for extra in ([], [-4], [-3], [-2]):
            cols = list(range(a.shape[1] - 4)) + extra
            v = logistic(a[:, cols], a[:, -1], 10)(b[:, cols])
            losses.append(np.mean(np.logaddexp(0, v) - b[:, -1] * v))
        print(
            "conditional gains marked/audio/oracle",
            ((losses[0] - np.array(losses[1:])) * 1000).round(6),
        )


if __name__ == "__main__":
    challenge(Path(sys.argv[1]) / "S04")
