"""Algebra, clocks, simulations. No archive needed with the observed counts."""
import sys
from itertools import permutations, product
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from records import JP, split, dives


def test():
    z = np.zeros(720)
    z[60:90] = 700
    z[130:165], z[210:312], z[400:450], z[520:540], z[650:] = 200, 240, 120, 450, 600
    ledger = list(dives(split("t", "g", "b", "d", z)))
    assert [r["reason"] for r in ledger] == ["cold", "cold", "shallow", "score", "incomplete"]
    # Future pressure changes the target, never a forecast already issued.
    z[521:] = 0
    alt = list(dives(split("t", "g", "b", "d", z)))
    assert all(ledger[3][k] == alt[3][k] for k in ["mean", "last", "start", "n"])
    z[185] = np.nan
    assert not any(r["issued"] for r in dives(split("t", "g", "b", "d", z)))
    for h, y in [([3, 2, 1], 5), ([8, 3, 7], 7), ([2, 2], 2)]:
        m = np.mean(h)
        for w in [0, .5, 1]:
            saving = (y - m) ** 2 - (y - m - w * (np.array(h) - m)) ** 2
            np.testing.assert_allclose(saving.mean(), -w ** 2 * np.var(h), atol=1e-12)
    from context import mean_after_shuffle, reset_matrix
    y = np.array([10., 2, 6, 9, 1])
    for w in [.5, .9]:
        gains = []
        for a, b in product(permutations(y[:2]), permutations(y[2:])):
            z = np.array(a + b)
            m = np.array([z[:i].mean() for i in range(2, 5)])
            gains.extend((z[2:] - m)**2 - (z[2:] - m - w*(z[1:-1] - m))**2)
        exact = mean_after_shuffle(y, [0, 0, 1, 1, 1], w)
        np.testing.assert_allclose(exact, np.mean(gains), atol=1e-12)
    # Even a one-dive error cannot contaminate either retained side if the
    # two ambiguous positions are removed before the history is built.
    y = np.array([7., 3, 6, 12, 4, 7, 2, 9, 0, 4])
    for cut in [3, 4, 5]:
        a = reset_matrix(8, 3, .5)
        z = np.delete(y + 300 * (np.arange(len(y)) >= cut), [3, 4])
        base = np.delete(y, [3, 4])
        np.testing.assert_allclose(z @ a @ z, base @ a @ base, atol=1e-9)
    print("clocks and gains OK")


# Number of completed deep dives per continuous piece, not the number scored.
COUNTS = {"3c6b030a": [5], "6965854a": [5], "7999363d": [6],
          "da23d6e1": [10], "f64bed83": [13]}


def simulate(counts, w, panels=2000):
    rng = np.random.default_rng(286325)
    noise = {k: [rng.normal(size=(panels, n)) for n in ns] for k, ns in sorted(counts.items())}
    for world in ["independent", ".3", ".6", "ramp", "censored"]:
        units = {}
        for k, pieces in noise.items():
            scores = []
            for e in pieces:
                x = e.copy()
                if world == "censored":
                    x = x[:, :-1]
                if world == "ramp":
                    x += np.linspace(-1, 1, x.shape[1])
                if world in (".3", ".6"):
                    rho = float(world)
                    for j in range(1, x.shape[1]):
                        x[:, j] = rho * x[:, j-1] + np.sqrt(1 - rho ** 2) * e[:, j]
                if x.shape[1] < 3:
                    continue
                y = 700 + 100 * x
                m = np.cumsum(y, axis=1)[:, 1:-1] / np.arange(2, y.shape[1])
                d = y[:, 1:-1] - m
                denom = d ** 2
                gain = (y[:, 2:] - m) ** 2 - (y[:, 2:] - m - w * d) ** 2
                scores.append(np.stack([gain, denom], axis=-1))
            if scores:
                units[k] = np.concatenate(scores, axis=1)

        accept = np.ones(panels, dtype=bool)
        eligible = np.full(panels, w > 0, dtype=bool)
        for group in ["Nemuro", "Ogasawara"]:
            cells = {}
            size = 0
            for k, values in units.items():
                _, g, block, day = JP[k]
                if g == group:
                    cells.setdefault(block, {}).setdefault(day, []).append(values.mean(axis=1))
                    size += values.shape[1]
            if size < 2:
                eligible[:] = False
                continue
            means = [np.mean([np.mean(files, axis=0) for files in days.values()], axis=0)
                     for days in cells.values()]
            gain, variance = np.mean(means, axis=0).T
            eligible &= variance > 0
            accept &= gain > 0
        n = int((accept & eligible).sum())
        ci = binomtest(n, panels).proportion_ci()
        print(world, n, "of", panels, "abstain", int((~eligible).sum()),
              "95%", round(ci.low, 5), round(ci.high, 5))


if __name__ == "__main__":
    test()
    simulate(COUNTS, float((HERE / "weight.txt").read_text().splitlines()[0]))
