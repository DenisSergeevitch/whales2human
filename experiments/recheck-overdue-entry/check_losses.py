"""Check the published overdue gains with an independent Newton fit."""
import argparse
import json
from pathlib import Path
import runpy
from statistics import mean

scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
import numpy as np


def fit(x, exposure, event):
    """Poisson log-rate with the registered unit ridge, except for the intercept."""
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0.] + [1.] * (len(beta) - 1))

    def loss(value):
        eta = x @ value
        return exposure @ np.exp(eta) - event @ eta + (value @ penalty @ value) / 2

    for _ in range(100):
        expected = exposure * np.exp(x @ beta)
        gradient = x.T @ (expected - event) + penalty @ beta
        hessian = (x.T * expected) @ x + penalty
        change = np.linalg.solve(hessian, gradient)
        if np.max(np.abs(change)) < 1e-9:
            return beta
        scale = 1.
        while loss(beta - scale * change) > loss(beta) + 1e-12:
            scale /= 2
        beta -= scale * change
    raise RuntimeError("Independent Poisson fit did not converge")


def gains(data, omit=None):
    tags, features, event, exposure = data
    outcome = {}
    for tag in sorted(set(tags[event])):
        if tag == omit:
            continue
        hold = tags == tag
        train = ~hold & (tags != omit)
        if not event[train].any():
            continue
        common = features[:, :10]
        mu = exposure[train] @ common[train] / exposure[train].sum()
        sd = np.sqrt(exposure[train] @ (common[train] - mu)**2 / exposure[train].sum())
        active = sd > 0
        x = np.column_stack((np.ones(len(tags)), (common[:, active] - mu[active]) / sd[active]))
        x_overdue = np.column_stack((x, features[:, 11]))
        errors = []
        for matrix in (x, x_overdue):
            beta = fit(matrix[train], exposure[train], event[train])
            eta = matrix[hold] @ beta
            errors.append((exposure[hold] @ np.exp(eta) - event[hold] @ eta) / event[hold].sum())
        outcome[tag] = errors[0] - errors[1]
    return outcome


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--score-output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.score_output.read_text(encoding="utf-8-sig").lstrip()
    _, end = json.JSONDecoder().raw_decode(raw)
    original = json.loads(raw[end:])
    trials, _ = scorer["build"](list(scorer["get_rows"](args.data / "retag.csv")), args.data)
    data = scorer["design"](trials)

    def check(refit, reference):
        assert refit.keys() == reference.keys()
        for tag, gain in refit.items():
            assert abs(gain - (reference[tag][0] - reference[tag][1])) < 1e-7, tag

    held = gains(data)
    check(held, original["held"])
    for tag, gain in held.items():
        print(f"{tag} baseline minus overdue {gain:.10f}")
    means = []
    for tag in scorer["TAGS"]:
        delete = gains(data, tag)
        if delete:
            check(delete, original["deletions"][tag])
            value = mean(delete.values())
            means.append(value)
            print(f"omit {tag} equal-group gain {value:.10f}")
        else:
            assert tag not in original["deletions"]
    print(f"Equal-group deletion range {min(means):.10f} to {max(means):.10f}")


if __name__ == "__main__":
    main()
