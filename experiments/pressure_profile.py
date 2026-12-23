"""Explore 110 ms differences on previously scored data. See pressure-profile-plan.md."""
import argparse
from pathlib import Path
import runpy

import numpy as np

primary = runpy.run_path(str(Path(__file__).with_name("pressure_time.py")))
TAGS = primary["TAGS"]
LOG = {"sw19_241a": 8*3600+32*60+44, "sw19_241b": 9*3600+43*60+14}
J = np.arange(-100, 101)
D = np.array([0, 11, -11])


def residuals(tag, series, second):
    t, z = series[:2]
    origin, _, _, edge = primary["fit"](series, TAGS[tag], 3.)
    if edge:
        raise ValueError("Boundary fit")
    print(tag, "fitted minus field log (s)", round(origin-LOG[tag], 2))
    hours = (t//3600).astype(int)
    e = primary["depth"](series, t-origin, 3.)-z
    for h in np.unique(hours[hours < 15]):
        subset = e[(hours < 15) & (hours != h) & np.isfinite(e)]
        print("omit hour, retained at original fit, error", h, len(subset),
              round(np.median(abs(subset)), 8))
    test = t >= 19.5*3600
    grid = np.arange(-111, 112) if second else J
    q = t[test, None]-(origin + grid/100)
    errors = primary["depth"](series, q, 3.)-z[test, None]
    keep = np.isfinite(errors).all(axis=1)
    hours = hours[test][keep]
    print(tag, "common minutes, hours", keep.sum(), len(set(hours)))
    if keep.sum() < 60 or len(set(hours)) < 4:
        raise ValueError("Insufficient coverage")
    return hours, errors[keep]


def profile(views, masks, label):
    matrices = [v[m] for (_, v), m in zip(views, masks)]
    if not all(map(len, matrices)):
        raise ValueError("Empty subset")
    margins = []
    for bias in (False, True):
        a, b = [np.median(abs(e-(np.median(e, axis=0) if bias else 0)), axis=0)
                for e in matrices]
        scores = (a + b[J + D[:, None] + 111])/2
        idx = scores.argmin(axis=1)
        best = scores[np.arange(len(D)), idx]
        margins.extend(best[1:]-best[0])
        print(label, *map(len, matrices), "centered" if bias else "raw",
              "j", J[idx], "score", best.round(8))
    return margins


def main(root):
    data = primary["read"](root)
    views = [residuals(k, data[k], i) for i, k in enumerate(TAGS)]
    print("relative changes (cs)", D)
    hours = [h for h, _ in views]
    outcomes = [profile(views, [h >= 0 for h in hours], "full")]
    for omit in np.unique(np.concatenate(hours)):
        outcomes.append(profile(views, [h != omit for h in hours], f"omit-{omit}"))
    for early in (True, False):
        profile(views, [(h < 24) == early for h in hours], "early" if early else "late")
    worst = np.min(outcomes, axis=0)
    print("minimum margins, raw then centered", worst.round(8))
    print("passes" if min(worst) >= .01 else "fails")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
