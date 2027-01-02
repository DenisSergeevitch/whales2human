"""Baseline and training coefficients for the #3388 audit.

Use only with the audited revisions listed in SOURCES.md. No May outcomes fitted.
"""

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path


DOMINANT = "2015-03-02"


def load_forecast(bench, data):
    """Use only #949 and its published dependencies for the primary analysis."""
    sys.path.insert(0, str(bench / "experiments"))
    import catch_up_forecast

    return catch_up_forecast.load(data)


def load_code(bench):
    sys.path.insert(0, str(bench / "experiments" / "pause-prefix"))
    import run

    return run


def fit(run, oc, train, omit, arm, cols):
    rows = run.forecast.comp(oc, train[arm], cols)
    return list(oc.fit_w([r for r in rows if r[0] != omit]))


def train_models(bench, data):
    run = load_code(bench)
    f = run.forecast
    cu, may, oc = f.load(data)
    groups, own, _ = cu.cohorts(may, oc, data)
    with contextlib.redirect_stdout(io.StringIO()):
        train, _ = run.designs(groups["S19A"], own, cu, oc)
        test, _ = run.designs(groups["S04"], own, cu, oc)
    assert len(train["both"]) == 959 and len(test["both"]) == 234
    dates = set(day for day, *_ in train["both"])
    assert len(dates) == 14 and all(day < "2018" for day in dates)
    models = {}
    for omit in [None, run.DOMINANT]:
        spec = {}
        for arm in ["both", "shift", "published", "strict"]:
            spec[arm] = [
                fit(run, oc, train, omit, arm, cols) for cols in [f.BASE, f.BANDS]
            ]
        assert spec["both"][0] == spec["shift"][0]
        models["omit" if omit else "all"] = spec
    return models


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for k in ["bench", "data"]:
        ap.add_argument(k, type=Path)
    args = ap.parse_args()
    models = train_models(args.bench.resolve(), args.data.resolve())
    print(json.dumps(models, sort_keys=True, indent=2, allow_nan=False))
