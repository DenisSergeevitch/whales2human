"""With a path, aggregate event rows. Without one, score the public aggregates."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np


def read(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def build(folder):
    grouped = defaultdict(Counter)
    left, right = read(folder / "future.csv"), read(folder / "grid.csv")
    assert len(left) == len(right) == 3906
    keys = list(left[0].keys())[7:]
    for a, b in zip(left, right, strict=True):
        assert all(a[k] == b[k] for k in list(a.keys())[:6])
        assert a["oldG"] == b["mirrorShared"]
        for g in ("G", "P"):
            assert int(a["new"+g])-int(a["old"+g]) == int(a[g+"gain"])-int(a[g+"loss"])
        for group in (["all", "one"] if a["single"] == "1" else ["all"]):
            line = grouped[group, a["week"], a["season"], a["displacement"]]
            line["n"] += 1
            for key in keys:
                line[key] += int(a[key])
            line["post"] += int(b["split"])-int(b["shared"])
            line["pre"] += int(b["mirrorSplit"])-int(b["mirrorShared"])
    w = csv.writer(sys.stdout, lineterminator="\n")
    header = ["n", *keys, "post", "pre"]
    w.writerow(["group", "week", "season", "offset", *header])
    for key, row in sorted(grouped.items()):
        w.writerow([*key, *(row[k] for k in header)])


def score():
    data = read(Path(__file__).with_name("halves.csv"))
    for name in ("all", "one"):
        a = [v for v in data if v["group"] == name]
        groups = [[v for v in a if v["offset"] == tag] for tag in ("0", "-2", "2")]
        assert len(a) == 210 and len({v["week"] for v in a}) == 70
        assert all(len({v["week"] for v in triple}) == 1 for triple in zip(*groups, strict=True))

        def get(key):
            return np.array([[int(v[key]) for v in group] for group in groups])

        n = get("n")[0]
        assert (n > 0).all() and (get("n") == n).all()
        print(name, "n", n.sum(), "centres C E L")
        for group, tag in zip(groups, "CEL"):
            print(tag, "weeks with gains losses",
                  *(sum(int(v[k]) > 0 for v in group) for k in ("Ggain", "Gloss")))
        for key in list(a[0].keys())[5:]:
            print(key, *get(key).sum(1))
        ix = np.random.default_rng(4442).integers(len(n), size=(10000, len(n)))
        print("change per 100, week interval, 2022 2023 2024")
        for k, x in [("priorGrouped", get("newG")-get("oldG")),
                     ("priorPeaks", get("newP")-get("oldP")),
                     ("postGrid", get("post")), ("preGrid", get("pre"))]:
            change = 100*(x[0]-x[1:].mean(0))
            boot = change[ix].sum(1)/n[ix].sum(1)
            season = get("season")[0]
            print(k, *(f"{v:.6f}" for v in [change.sum()/n.sum(),
                    *np.percentile(boot, (2.5, 97.5)),
                    *(change[season == s].sum()/n[season == s].sum() for s in np.unique(season))]))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build(Path(sys.argv[1]))
    else:
        score()
