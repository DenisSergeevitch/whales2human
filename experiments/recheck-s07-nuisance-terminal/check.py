"""Independent waveform fit, correlations, held-block cutoffs and event recount."""

from collections import Counter
import importlib.util
from pathlib import Path
import sys

path = Path(__file__).with_name("score.py")
spec = importlib.util.spec_from_file_location("ending_input", path)
replay = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = replay
spec.loader.exec_module(replay)

import numpy as np


def match(y, centers, template):
    width = len(template)
    voiced = sum(np.correlate(y[:, i], template[:, i], "valid") for i in range(2))
    energy = np.convolve(np.einsum("ij,ij->i", y, y), np.ones(width), "valid")
    starts = centers - width // 2
    data = energy[starts]
    score = np.divide(voiced[starts], np.sqrt(data), out=np.zeros(len(starts)), where=data > 0)
    best = max(range(len(score)), key=lambda j: score[j])
    return float(score[best]), int(centers[best])


def fit(y, center, template):
    times = np.arange(center - 60, center + 60)
    observation = y[times].ravel()
    energy = float(observation @ observation)
    if not energy:
        return None
    fits = []
    for offset in sorted(range(-12, 13), key=lambda value: (abs(value), value)):
        zero = center + offset - len(template) // 2
        regressor = template[times - zero].ravel()
        power = float(regressor @ regressor)
        slope = max(0.0, float(regressor @ observation) / power) if power else 0.0
        residual = observation - slope * regressor
        fits.append((float(residual @ residual), zero, slope))
    loss, zero, slope = min(fits, key=lambda trial: trial[0])
    if loss > energy / 2 or slope == 0:
        return None
    indices = np.arange(len(y)) - zero
    valid = (indices >= 0) & (indices < len(template))
    output = np.zeros_like(y)
    output[valid] = slope * template[indices[valid]]
    return output


def recount(cases, regime):
    size = Counter(opportunity["block"] for opportunity in cases)
    for case in cases:
        n = len(cases) - size[case["block"]]
        if n < 20:
            yield dict(case, scored=None)
            continue
        decision = []
        for method in range(2):
            pool = sorted((other[regime][method][0] for other in cases
                           if other["block"] != case["block"]), reverse=True)
            threshold = pool[n // 20]
            silent, candidates = case[regime][method]
            recovered = sum(1 for value, distance, _ in candidates if threshold < value and 2 * distance <= 120)
            decision.append((recovered, len(candidates), int(threshold < silent), threshold))
        yield dict(case, scored=decision)


def decisions(cases, regime):
    return list(recount(cases, regime))


def synthetic():
    seed = np.random.default_rng(3235)
    nuisance = seed.normal(size=(1560, 2))
    background = np.zeros((7200, 2))
    background[2823:4383] = 4 * nuisance
    target = seed.normal(size=(180, 2))
    target /= np.linalg.norm(target)
    positive = background.copy()
    positive[3750:3930] += target
    for solver, filter_ in ((match, fit), (replay.best_match, replay.fit_nuisance)):
        subtraction = filter_(positive, 3600, nuisance)
        assert np.allclose(subtraction, background)
        assert np.array_equal(subtraction, filter_(background, 3600, nuisance))
        score, center = solver(positive - subtraction, np.arange(3800, 3851), target)
        assert center == 3840 and abs(score - 1) < 1e-12
        assert solver(background - subtraction, np.arange(3800, 3851), target)[0] == 0
    cases = [dict(block="in", masked=[(.10, [(1., 0, 0)])] * 2)]
    cases.extend(dict(block="out", masked=[(number / 100, [])] * 2) for number in range(20))
    expected = (1, 1, 0, .18)
    assert next(recount(cases, "masked"))["scored"] == [expected] * 2
    assert replay.decisions(cases, "masked")[0]["scored"] == [expected] * 2


if __name__ == "__main__":
    synthetic()
    replay.main(match, fit, decisions)
