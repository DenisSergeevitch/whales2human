"""Run the F05 forecast and gates conditional on synthetic eligible windows."""

from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).parent
listener = run_path(str(HERE / "listener.py"))
forecast = listener["forecast"]
counts = run_path(str(HERE / "listener_sensitivity.py"))["OBSERVED"]


def evaluate(x, y, fast, date):
    groups = [date == d for d in np.unique(date)]
    if (
        len(groups) < 3
        or sum(y[g].any() for g in groups) < 2
        or sum(fast[g].any() and not fast[g].all() for g in groups) < 2
    ):
        return "unsupported", None

    def fit(values):
        losses, slopes = [], []
        for g in groups:
            pred, slope = forecast(values, y, ~g)
            losses.append(np.mean((pred - y[g]) ** 2))
            slopes.append(slope)
        return np.mean(losses), min(slopes)

    base = fit(x)[0]
    full, slope = fit(np.column_stack((x, fast)))
    gain = base - full
    if slope <= 0 or gain < 0.01:
        return "miss", None
    for omit in groups:
        keep = ~omit
        # Refit on the remaining dates. Recompute the means and scales in each fold.
        changes = []
        for g in groups:
            if g is omit:
                continue
            train = ~g[keep]
            a, _ = forecast(x[keep], y[keep], train)
            b, _ = forecast(np.column_stack((x[keep], fast[keep])), y[keep], train)
            changes.append(np.mean((a - y[g]) ** 2 - (b - y[g]) ** 2))
        if np.mean(changes) <= 0:
            return "miss", None
    rng = np.random.default_rng(0)
    hits = 0
    for _ in range(999):
        rotated = np.empty_like(fast)
        for g in groups:
            rotated[g] = np.roll(fast[g], rng.integers(g.sum()))
        null = base - fit(np.column_stack((x, rotated)))[0]
        hits += null >= gain - 1e-12
    tail = (hits + 1) / 1000
    return ("detect" if tail <= 0.05 else "miss"), tail


def draw(rng):
    date = np.concatenate([np.full(f + s, i) for i, (f, s, _) in enumerate(counts)])
    x = rng.normal(size=(len(date), 7))
    fast = np.concatenate(
        [rng.permutation([True] * f + [False] * s) for f, s, _ in counts]
    )
    risk = rng.choice([0.01, 0.04, 0.12], size=len(counts))[date]
    return x, fast, date, risk, rng.random(len(date))


def controls():
    x, fast, date, _, _ = draw(np.random.default_rng(1))
    y = date == 0
    if forecast(x, y, ~y)[0].any() or evaluate(x, y, fast, date)[0] != "unsupported":
        raise ValueError("Check zero-positive training or date support")
    result, tail = evaluate(x, fast, fast, date)
    events = [
        listener["Event"](str(d), str(d), i, f, tuple(features), 4 * f, "synthetic", i)
        for i, (d, f, features) in enumerate(zip(date, fast, x))
    ]
    out = StringIO()
    with redirect_stdout(out):
        listener["score"](events)
    if result != "detect" or f"tail {tail:.3f}" not in out.getvalue():
        raise ValueError("Strong control did not match listener.py")
    print("Synthetic controls passed, strong tail", tail)


if __name__ == "__main__":
    controls()
    rng = np.random.default_rng(140)
    results = {effect: Counter() for effect in (0, 0.1, 0.3)}
    for _ in range(200):
        x, fast, date, risk, u = draw(rng)
        for effect, counts_by_result in results.items():
            decision, _ = evaluate(x, u < risk + fast * effect, fast, date)
            counts_by_result[decision] += 1
    print("added_risk detect miss unsupported")
    for effect, rows in results.items():
        print(effect, rows["detect"], rows["miss"], rows["unsupported"])
