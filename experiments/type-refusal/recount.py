"""Post hoc denominator and label-spacing audit following review of T-3578."""

from collections import Counter
import importlib.util
import math
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

# Use the original hash checks, row filters and year blocks.
spec = importlib.util.spec_from_file_location(
    "frozen", Path(__file__).with_name("check.py")
)
frozen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frozen)


def task_stats(rows, source):
    years = frozen.blocks(rows)
    for i, hold in enumerate(years):
        for n in range(3, 11):
            part = [(d.year, x, y) for d, k, x, y in rows if k == n]
            if not part:
                continue
            year, raw, label = map(np.asarray, zip(*part))
            z = np.log(raw)
            test = np.isin(year, hold)
            train = np.isin(year, years[(i + 2) % 3])
            cal = ~(test | train)
            for name in sorted(set(label[test])):
                focal = label == name
                if min((focal & test).sum(), (focal & train).sum()) < 3:
                    continue
                keep = train & ~focal
                rivals = sorted(set(label[keep]))
                known = np.isin(label, rivals)
                if (
                    len(rivals) < 2
                    or min((known & test).sum(), (known & cal).sum()) < 20
                ):
                    continue
                ref = z[keep]
                omitted = z[test & focal]
                tree = cKDTree(ref)
                dist = tree.query(z[test & known])[0]
                target = 0.8 * len(dist)
                rank = math.ceil(target) - 1
                cutoff = np.partition(dist, rank)[rank]
                assert cutoff > 0
                frac = (target - (dist < cutoff).sum()) / (dist == cutoff).sum()

                def accepted(v):
                    return (v < cutoff) + frac * (v == cutoff)

                assert np.isclose(accepted(dist).mean(), 0.8)
                mass = accepted(tree.query(omitted)[0])
                # Cross-check accepted mass and use frozen lexical tie breaking for names.
                check_dist, predicted = frozen.scores(ref, label[keep], omitted, 1)
                assert np.allclose(mass, accepted(check_dist), atol=1e-12, rtol=0)
                if source == "dom" and mass.mean() >= 0.05:
                    assert np.all((mass == 0) | (mass == 1))
                    names = Counter(predicted[mass > 0].tolist())
                    print(
                        "Dominica block",
                        i,
                        name,
                        int(mass.sum()),
                        "/",
                        len(mass),
                        sorted(names.items()),
                    )
                center = omitted.mean(axis=0)
                gap = min(
                    np.linalg.norm(center - z[keep & (label == j)].mean(axis=0))
                    for j in rivals
                )
                yield n, len(mass), mass.sum(), gap / cutoff


def summarize(data, source):
    rows = frozen.panel(data[source], source, "primary")
    stats = list(task_stats(rows, source))
    clicks, size, error, spacing = np.asarray(stats).T
    rates = error / size
    print(source, "tasks by clicks", sorted(Counter(int(n) for n in clicks).items()))
    print(
        "tasks, omitted rows, false assignment mass, % per task, per row",
        len(stats),
        int(size.sum()),
        f"{error.sum():.4f}",
        f"{100 * rates.mean():.2f}",
        f"{100 * error.sum() / size.sum():.2f}",
    )
    for limits in ([1, 2, 3], [0.75, 1, 1.5, 2, 3]):
        bins = np.searchsorted(limits, spacing, side="left")
        counts = np.bincount(bins, minlength=len(limits) + 1)
        means = [rates[bins == j].mean() if k else np.nan for j, k in enumerate(counts)]
        print("upper boundaries", *limits, "then above")
        print("tasks", *counts)
        print(
            "false % per task",
            *(f"{100 * v:.2f}" if np.isfinite(v) else "-" for v in means),
        )
    return counts, np.asarray(means)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input validation requires assertions")
    data = {k: frozen.read(Path(sys.argv[1]), k) for k in frozen.PINS}
    data["idcall"] = frozen.bal(data["idcall"], data["med"])
    weights, _ = summarize(data, "dom")
    _, pacific = summarize(data, "pacific")
    summarize(data, "idcall")
    use = weights > 0
    assert np.isfinite(pacific[use]).all()
    print(
        "Pacific % with Dominica six-bin task weights",
        f"{100 * np.average(pacific[use], weights=weights[use]):.2f}",
    )
