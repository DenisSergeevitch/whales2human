"""Replay the post hoc exchange and ridge checks in the review of PR #4758."""
import argparse
from collections import defaultdict
from functools import partial
import importlib.util
from itertools import combinations, product
from pathlib import Path
import sys

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("check", Path(__file__).with_name("check.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

import numpy as np
from scipy.special import expit


def predict(train, outcome, test, strength):
    penalty = np.eye(train.shape[1]) * strength
    penalty[0, 0] = 0
    beta = np.zeros(train.shape[1])
    for _ in range(50):
        p = expit(train @ beta)
        gradient = train.T @ (p - outcome) + penalty @ beta
        if max(abs(gradient)) < 1e-10:
            return expit(test @ beta)
        curvature = train.T @ ((p * (1 - p))[:, None] * train) + penalty
        beta -= np.linalg.solve(curvature, gradient)
    raise ValueError("Newton fit did not converge")


def losses(cases, strength):
    return check.score.average(check.score.evaluate(cases, partial(predict, strength=strength)))


def assignments(cases, manifest):
    locators = {int(row["dialogue_row"]): row for row in manifest}
    strata = defaultdict(list)
    for index, (_, number, _, _) in enumerate(cases):
        row = locators[number]
        strata[row["tag"], row["descending"]].append(index)
    choices = [list(combinations(group, sum(cases[i][3][-1] for i in group)))
               for group in strata.values()]
    for selection in product(*choices):
        fast = {i for group in selection for i in group}
        yield [(date, number, away, [*features[:-1], int(i in fast)])
               for i, (date, number, away, features) in enumerate(cases)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    manifest, calls, traces = check.score.inputs(parser.parse_args().data)
    cases, _ = check.recount(manifest, calls, traces)
    for strength in (0.1, 1, 3):
        fit = losses(cases, strength)
        _, _, first, fifth = check.score.gains(fit)
        print(f"ridge={strength:g} motion_first={fit['first']:.6f} motion_fifth={fit['fifth']:.6f} "
              f"gain_first={first:.6f} gain_fifth={fifth:.6f}")
    observed = check.score.gains(losses(cases, 1))[2:]
    total = 0
    exceed = [0, 0]
    for relabelled in assignments(cases, manifest):
        gain = check.score.gains(losses(relabelled, 1))[2:]
        total += 1
        for j, value in enumerate(gain):
            exceed[j] += value >= observed[j] - 1e-10
    print(f"exchange reached observed: click_one={exceed[0]}/{total} click_five={exceed[1]}/{total}")


if __name__ == "__main__":
    main()
