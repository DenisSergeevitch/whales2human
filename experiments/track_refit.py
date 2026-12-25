"""Sample development assignments. Optimize over evaluation choices for each fit."""
from math import fsum
from pathlib import Path
from random import Random
import json
import runpy
import sys

roles = runpy.run_path(str(Path(__file__).with_name("track_roles.py")))
src = roles["records"]


def draw(items, trial, panel):
    # Reuse the earlier Monte Carlo seeds. Keep the two recorder views
    # coupled where the day, tag and section are identical.
    for key, seq, choices in items:
        rng = Random(f"20261223-uniform-{panel}-{trial}-" + "/".join(key))
        weights = [1 / len(choices)] * len(choices)
        selected = rng.choices(choices, weights, k=1)[0]
        yield key[0], seq, [selected] + [n for n in choices if n != selected]


def replay(panels, i):
    train = [(d, ep) for d, seq, c in draw(panels["dev"], i, "dev")
             for ep in src["episodes"](seq, c[0], 1)]
    fits = roles["model"]["train"](train, 1)
    result = {}
    for panel in ("later", "alt"):
        items = draw(panels[panel], i, "eval")
        x = roles["evaluate_panel"](fits, items, 1)
        # The first choice in every section now denotes the paired draw.
        result[panel] = dict(paired=x["average"]["original"],
                             paired_drop=min(v["original"] for v in x["omit"].values()),
                             mean=x["average"]["mean"], low=x["average"]["min"],
                             low_drop=min(v["min"] for v in x["omit"].values()),
                             daily={d: q["original"] for d, q in x["days"].items()})
    return result


def summarize(results):
    for panel in ("later", "alt"):
        summary = {}
        for key in ("paired", "paired_drop", "mean", "low", "low_drop"):
            values = [row[panel][key] for row in results]
            summary[key] = dict(min=min(values), max=max(values),
                                mean=fsum(values) / len(values),
                                negative=sum(v < 0 for v in values),
                                zero=values.count(0.))
        print(json.dumps(dict(draws=len(results), panel=panel, **summary), allow_nan=False))


def run(data, count):
    panels = src["sections"](data, keyed=True)
    results = []
    for trial in range(count):
        result = replay(panels, trial)
        print(json.dumps(dict(trial=trial, **result), allow_nan=False), flush=True)
        results.append(result)
    summarize(results)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        sample = [(("d", "t", "s"), [], [4, 3, 5]), (("e", "u", "a"), [], [None])]
        for i in range(10):
            a, b = list(draw(sample, i, "eval"))
            assert list(draw(sample[:1], i, "eval")) == [a]
            assert sorted(a[2]) == [3, 4, 5] and b[2] == [None]
        print("Coupled section check passed")
    elif len(sys.argv) in (2, 3):
        count = int(sys.argv[2]) if len(sys.argv) == 3 else 199
        assert 1 <= count <= 199
        run(sys.argv[1], count)
    else:
        raise SystemExit("Pass --test or the root of the data directory and optional draw count")
