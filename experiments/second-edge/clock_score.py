"""One-second block originally containing each centre. Replay from clock.csv."""
import csv
from pathlib import Path
import numpy as np


def main():
    with Path(__file__).with_name("clock.csv").open() as fp:
        rows = list(csv.DictReader(fp))

    def matrix(name, q, field):
        a = [v for v in rows if v["sample"] == name and int(v["quarter"]) == q]
        return np.array([[int(v[field]) for v in a if int(v["offset"]) == dt]
                         for dt in (0, -2, 2)])

    def diff(x):
        return x[0]-x[1:].mean(0)

    def report(*arr):
        print(*(f"{v:.5f}" for v in arr))

    print("C real E earlier L later. Q -1 before, 0 first, 1 second quarter after")
    for name in ("all", "one"):
        for q in (-1, 0, 1):
            def get(field):
                return matrix(name, q, field)
            n = get("n")[0]
            assert np.all(n == get("n")) and len(n) == 70
            print(name, "Q", q, "n", n.sum())
            for key in list(rows[0])[6:]:
                totals = get(key).sum(1)
                if name == "all":
                    assert np.array_equal(totals, matrix("phase", q, key).sum(1))
                if name == "all" or key in ("oldG", "newG"):
                    print(key, *totals)
            ix = np.random.default_rng(4442).integers(len(n), size=(10000, len(n)))
            before, after = get("oldG"), get("newG")
            for key, x in [("native", before), ("substitute", after), ("net", after-before),
                           ("netPeak", get("newP")-get("oldP"))]:
                delta = 100*diff(x)
                boot = delta[ix].sum(1)/n[ix].sum(1)
                years = get("season")[0]
                print(key, end=" ")
                report(delta.sum()/n.sum(), *np.percentile(boot, (2.5, 97.5)),
                       *(delta[years == y].sum()/n[years == y].sum() for y in np.unique(years)))
    print("phase by Q, n, real grouped change, E, L, net per 100, real raw gains/losses crossing")
    for q in (-1, 0, 1):
        def strata(key):
            return matrix("phase", q, key)
        change = strata("newG")-strata("oldG")
        for j, n in enumerate(strata("n")[0]):
            print(q, j, n, *change[:, j], f"{100*diff(change)[j]/n:.5f}",
                  strata("PgainGate")[0, j], strata("PlossGate")[0, j])
    assert not (strata("PgainGate")[:, 3].any() or strata("PlossGate")[:, 3].any())


if __name__ == "__main__":
    main()
