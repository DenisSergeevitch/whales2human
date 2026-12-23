"""Challenge the fixed bound with complete-date subsets and fresh refits."""
import csv
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import o, tab


def refit(events, project, tags):
    omit = frozenset(o.TAGS).difference(tags)
    # Exclude omitted days in addition to each test day and query day.
    p = o.folds(events, lambda gap, skip: project(gap, skip | omit))()
    loss = o.errors(events, p)
    gain = loss[:, 0] - loss[:, 1]
    gap = np.abs(p[:, 0] - p[:, 1])
    assert np.all(np.abs(gain) <= gap+1e-9)
    labels = np.array([e.b.tag for e in events])
    return [np.mean([x[labels == t].mean() for t in tags]) for x in (gain, gap)]


def main(root, out):
    calls = o.read(root)
    o.pressure = lambda root, tag: ()
    events = o.collect(root, calls)
    assert all(0 < e.y <= 2000 for e in events)
    project = o.projector(calls)
    with (out / "dates.csv").open() as f:
        days = {r["tag"]: r for r in csv.DictReader(f)}
    fixed = {t: float(days[t]["abs_ceiling"]) for t in o.TAGS}
    rows = []
    for k in range(4, 8):
        for tags in combinations(o.TAGS, k):
            sample = [e for e in events if e.b.tag in tags]
            row = dict(tags="+".join(tags), n=len(sample), days=k,
                       fixed_bound=np.mean([fixed[t] for t in tags]),
                       refit_gain="", refit_bound="")
            rows.append(row)
            if len(sample) < 40:
                continue
            row["refit_gain"], row["refit_bound"] = refit(sample, project, tags)
            if k == 6:
                t, = set(o.TAGS).difference(tags)
                assert abs(row["refit_gain"] - float(days[t]["gain_omit_refit"])) < 1e-9
    tab(out/"subsets.csv", rows)
    valid = [r for r in rows if r["n"] >= 40]
    assert len(rows) == 64 and len(valid) == 61
    assert abs(max(r["fixed_bound"] for r in valid) - np.mean(sorted(fixed.values())[-4:])) < 1e-9
    assert abs(valid[-1]["refit_bound"] - np.mean(list(fixed.values()))) < 1e-9
    assert abs(valid[-1]["refit_gain"] - np.mean([float(v["gain"]) for v in days.values()])) < 1e-9
    print("Insufficient support:", sorted(r["n"] for r in rows if r["n"] < 40))
    for key in ("fixed_bound", "refit_bound", "refit_gain"):
        print(key, "at least 5 ms", sum(r[key] >= 5 for r in valid), "/", len(valid),
              "max at", max(valid, key=lambda r: r[key]))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
