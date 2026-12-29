"""Post hoc comparison on the original analytic sample. See plan.md."""
from pathlib import Path
import random
import runpy
import sys
from statistics import mean

score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def contrast(design, select):
    sampled = {b: [] for b in design}
    for key, block, anchors, profiles in sorted(
            (key, b, anchors, profiles)
            for b, strata in design.items() for key, anchors, profiles in strata):
        sampled[block].append((key, anchors, [select(p) for p in profiles]))
    return mean(x-y for x, y in next(score["estimate"](sampled)).values())


def run(path):
    design = score["panel"](*score["roster"](path))
    first = contrast(design, lambda p: p[:5])
    print("first", first, "last", contrast(design, lambda p: p[-5:]))
    for mode in ("random", "circular"):
        rng = random.Random(4952)

        def select(profile):
            n = len(profile)
            if mode == "random":
                return [profile[i] for i in rng.sample(range(n), 5)]
            start = rng.randrange(n)
            return [profile[(start+i) % n] for i in range(5)]

        draws = sorted(contrast(design, select) for _ in range(5000))
        print(mode, "mean", mean(draws), "range", draws[124], draws[4874],
              "nonpositive", sum(x <= 1e-12 for x in draws),
              "at or below first", sum(x <= first + 1e-12 for x in draws))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
