"""Exercise the exchange and independently enumerate losses from #5065's second reader."""
import contextlib
import csv
import io
import itertools
import runpy
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent


def synthetic():
    audit = runpy.run_path(str(HERE / "audit.py"))
    names = ["AMAR1.20200101T" + t + "Z" for t in ("000000", "015959", "020000")]
    names += ["AMAR2.20200101T030000Z", "AMAR1.20200102T030000Z"]
    assert list(audit["edges"](names, 7200)) == [
        (names[0], names[2], 1), (names[2], names[0], 1)]
    for sign in (1, -1):
        files = {names[0]: [0], names[2]: [1]}
        rows = [SimpleNamespace(file=f, day=1, season="s", A=1, B=2, minute=2,
                                weight=1, usual=400, y=v)
                for f, v in zip(files, (10, 10*sign))]
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            audit["exchange"](rows, files, (np.zeros(2), np.zeros(2),
                              np.array([10, 10*sign]), 1), 7200, False, "toy", csv.writer(buf))
        scores = list(csv.reader(io.StringIO(buf.getvalue())))
        assert len(scores) == 2
        for row in scores:
            assert list(map(float, row[-3:])) == [100, 0, (10-10*sign)**2]
    print("Synthetic agreement, reversal, cutoffs and recorder separation passed")


def enumerate_losses(train, test, delay, absolute, history):
    def arrays(rows):
        features, y, denom = [np.array(col) for col in list(zip(*rows))[2:]]
        return features if history else features[:, -1:], y, 1 / denom

    x, y, w = arrays(train)
    z, target, weights = arrays(test)

    def predict(size):
        mat = x[:, :size] * np.sqrt(w[:, None])
        regularizer = np.eye(size) * (1e-9 if history else 0)
        return np.linalg.solve(mat.T @ mat + regularizer, mat.T @ (y * np.sqrt(w)))

    coeff = predict(x.shape[1])
    baseline = z[:, :-1] @ predict(x.shape[1]-1) if history else np.zeros(len(z))
    actual = z @ coeff
    files = defaultdict(list)
    for idx, ((key, a, b), *_) in enumerate(test):
        files[key].append(idx)
    eligible = defaultdict(list)
    for i, j in itertools.permutations(files, 2):
        if i[:2] == j[:2] and i[2].date() == j[2].date() and abs(
                (i[2]-j[2]).total_seconds()) >= delay:
            eligible[i[:2], i[2].date()].append((i, j))
    total = np.zeros(3)
    kept = set()
    for pairs in eligible.values():
        count = len({i for i, j in pairs})
        for i, j in pairs:
            left, right = files[i], files[j]
            kept.update(left)
            # Recover U independently from B's scaled and centered depth features.
            def usual(key):
                v = test[files[key][0]][2]
                return 500*v[3] - v[1]
            shift = usual(j) - usual(i) if absolute else 0
            delta = z[right, -1] + shift - z[left, -1, None]
            residual = target[left] - actual[left]
            other = (residual[:, None] - coeff[-1]*delta)**2
            total += count / len(pairs) * np.array([
                weights[left] @ (target[left] - baseline[left])**2,
                weights[left] @ residual**2,
                weights[left] @ other @ weights[right]])
    s, d = 100 * (1 - total[1:] / total[0])
    return len(kept), np.array([s, d, s-d, d-s/2])


if __name__ == "__main__":
    synthetic()
    parent = HERE.parent / "depth-order"
    runpy.run_path(str(parent / "score.py"))["inputs"]()
    cases = runpy.run_path(str(parent / "check.py"))["cases"]
    with (HERE.parent / "which-animal/kinds.csv").open() as src:
        other = {(r["recorder"][:3], r["recorder"][-3:], r["day"])
                 for r in csv.DictReader(src) if r["kind"] == "other"}
    saved = (HERE / "results.txt").read_text().splitlines()
    figures = iter([line.split()[1:] for line in saved if line.startswith("total ")])
    sizes = iter([int(line.split()[1]) for line in saved if line.startswith("rows ")])
    for exclude in (None, other):
        days = {}
        fit, early, late = [list(cases(s, exclude, days))
                            for s in ("2018-2019", "2017-2018", "2019-2020")]
        if exclude is None:
            old_fit, old_test = fit, early + late
        for history in (False, True):
            for gap, absolute in [(7200, False), (1800, False), (7200, True)]:
                if exclude is not None and (gap != 7200 or absolute):
                    continue
                n, values = enumerate_losses(fit, early+late, gap, absolute, history)
                print("strict", exclude is not None, "history", history, gap,
                      "absolute", absolute, n, *(f"{v:.5f}" for v in values))

                assert n == next(sizes)
                np.testing.assert_allclose(values, np.array(next(figures), float), atol=5.1e-6, rtol=0)
    assert next(figures, None) is None and next(sizes, None) is None

    # Post-score diagnostic. Same file support must give the same weighted edges.
    strict_test = early + late
    keys = {row[0][0] for row in strict_test}
    restricted = [r for r in old_test if r[0][0] in keys]
    assert {row[0][0] for row in restricted} == keys
    print("Strict file pool:", len(keys), "files before requiring another file")
    for label, rows in [("original rows on strict files", restricted),
                        ("strict rows with original slope", strict_test)]:
        n, values = enumerate_losses(old_fit, rows, 7200, False, False)
        print(label, n, *(f"{v:.5f}" for v in values))
