"""After scoring: compare absolute errors and change just x at fixed fits."""
from math import exp, log1p, log
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from one import NARROW, WIDE, fixed, point, load, f, PAIR, ROOT


def loss(r, x):
    return log1p(exp((1-2*r["y"])*(r["eta"]+log(1.5)*(x-r["q"]))))


def terms(a, b):
    # Positive C or F means larger loss for a. Positive G means larger saving.
    assert (a["pair"], a["y"]) == (b["pair"], b["y"])
    c, u, g = (a[k]-b[k] for k in ("C", "F", "G"))
    x = mean(loss(r, b["x"])-loss(r, a["x"]) for r in (a, b))
    assert abs(g-(c-u)) < 1e-10
    return c, u, g, x, g-x


def compare(a, b, omit=(), detail=False):
    pairs = []
    for p in PAIR:
        keys = sorted(i for i in a.keys() & b.keys() if a[i]["pair"] == p and i not in omit)
        v = [terms(a[k], b[k]) for k in keys]
        score = tuple(map(mean, zip(*v)))
        if detail:
            print(p, len(keys), *(f"{x:+.9f}" for x in score))
        pairs.append(score)
    return tuple(map(mean, zip(*pairs)))


def spread(cases):
    for k, seq in zip(("C", "F", "G", "x", "rest"), zip(*cases)):
        print(k, f"{min(seq):+.9f}", f"{max(seq):+.9f}", sum(v > 1e-10 for v in seq))


def run(tags):
    def score(p):
        return f.evaluate(p, rotation=False)
    a, b = [score(fixed(tags, limits, rotate=False)) for limits in (NARROW, WIDE)]
    print("primary minus wide on common rows: n C F G flag remainder")
    print("equal", *(f"{v:+.9f}" for v in compare(a, b, detail=True)))
    changed = sorted(k for k in a.keys() & b.keys() if a[k]["x"] != b[k]["x"])
    outcomes = [k for k in changed if a[k]["y"]]
    print("flipped and B starts among them", len(changed), len(outcomes))
    print("omit one changed B row, min max number_positive")
    spread([compare(a, b, [k]) for k in changed])
    print("omit both B starts together, fixed fits on common rows")
    print(*(f"{v:+.9f}" for v in compare(a, b, outcomes)))
    for title, table in [("primary", a), ("wide", b)]:
        rest = {k: v for k, v in table.items() if k not in outcomes}
        print(title, "own remaining rows and pct", len(rest), f'{f.summarize(rest)["equal"]["pct"]:+.9f}')
    print("primary minus 68 points, min max number_positive")
    spread([compare(a, score(point(tags, s*1000, rotate=False))) for s in range(-101, -33)])


if __name__ == "__main__":
    run(load(Path(sys.argv[1]), ROOT))
