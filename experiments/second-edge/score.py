"""Score public paired weekly totals."""
import csv
from pathlib import Path

import numpy as np


def main():
    root = Path(__file__).resolve().parent
    with (root / "weeks.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (root / "files.csv").open() as f:
        source = list(csv.DictReader(f))
    assert len(rows) == len(source) == 70
    for v, r in zip(rows, source):
        assert all(v[k] == r[k] for k in ("week", "season", "cases", "interior"))
    assert len(set(v["week"] for v in rows)) == len(rows)

    def field(name):
        return np.array([float(v[name]) for v in rows])

    def show(*vals):
        print(*(f"{v:.6f}" for v in vals))

    n = field("kept")
    assert np.all(n == field("observed")-field("edge")-field("close"))
    assert np.all(field("interior") == field("observed")+field("filled"))
    m = len(n)
    ix = np.random.default_rng(4442).integers(m, size=(10000, m))

    def ratio(x):
        draws = x[ix].sum(1)/n[ix].sum(1)
        return x.sum()/n.sum(), *np.percentile(draws, (2.5, 97.5))

    def net(name):
        return field("C"+name)-(field("E"+name)+field("L"+name))/2

    def change(a, b):
        return 100*(net(a)-net(b))

    miss = sum(field(tag+"miss").sum() for tag in "CEL")
    print("weeks with cases", m, "with positions", np.count_nonzero(n))
    keys = "cases interior observed filled edge close kept marks bad".split()
    print(*keys)
    print(*(int(field(k).sum()) for k in keys))
    print("native misses of", int(miss), int(3*n.sum()))
    print("centres C real, E two seconds earlier, L two seconds later")
    for keys in ["shared split up down rawShared rawSplit mirrorShared mirrorSplit",
                 "full ordinary0 fixed0 ordinaryBefore fixedBefore ordinaryAfter fixedAfter"]:
        print(keys)
        for tag in "CEL":
            print(tag, *(int(field(tag+k).sum()) for k in keys.split()))
    main_score = change("split", "shared")
    print("difference vs controls per 100, week interval")
    for prefix in ("", "raw", "mirror"):
        x = main_score if not prefix else change(prefix+"Split", prefix+"Shared")
        print(prefix or "primary", end=" ")
        show(*ratio(x))
    for phase in ("0", "Before", "After"):
        for method in ("ordinary", "fixed"):
            print(method+phase, end=" ")
            show(*ratio(100*net(method+phase)))
        print("fixed minus ordinary", phase, end=" ")
        show(*ratio(change("fixed"+phase, "ordinary"+phase)))
    print("noise dB real minus controls")
    show(*ratio(net("noise_dB")))
    print("mirror dB")
    show(*ratio(net("mirror_dB")))
    print("season weeks N shared split early_change late_change primary raw noise_dB")
    for season in sorted(set(field("season"))):
        j = field("season") == season
        size = n[j].sum()
        print(int(season), j.sum(), int(size), *(int(field(k)[j].sum()) for k in ("Cshared", "Csplit")),
              *(int((field(k+"split")-field(k+"shared"))[j].sum()) for k in "EL"), end=" ")
        show(*(x[j].sum()/size for x in (main_score, change("rawSplit", "rawShared"), net("noise_dB"))))
    loco = (main_score.sum()-main_score)/(n.sum()-n)
    print("drop each week, minimum maximum")
    show(loco.min(), loco.max())


if __name__ == "__main__":
    main()
