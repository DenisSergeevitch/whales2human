"""Recount the matched S07 experiment with separately implemented scoring."""
import argparse
from collections import Counter
from dataclasses import dataclass
from math import ceil
from pathlib import Path
import runpy

fixture = runpy.run_path(str(Path(__file__).with_name("score.py")))
import numpy as np


FRAMES = np.arange(960)
LAGS = np.arange(-60, 61)
TAPS = np.array([0, 6, 12, 18, 24])
RULES = ("shared", "local", "relaxed", "wrong_parent")


def delay_stack(waveform, lags):
    lookup = FRAMES[None, :] - lags[:, None]
    inside = (lookup >= 0) & (lookup < 960)
    return waveform[lookup.clip(0, 959)] * inside[..., None]


def fit_prefix(direct, delayed):
    design = np.concatenate([delay_stack(pulse, TAPS).transpose(1, 0, 2)
                             for pulse in direct[:2]])
    fitted = []
    for channel in range(2):
        x = design[:, :, channel]
        energy = (x**2).sum()
        if energy == 0:
            return None
        ridge = np.sqrt(.001 * energy / 5.0)
        y = delayed[:2, :, channel].flatten()
        fitted.append(np.linalg.lstsq(np.vstack((x, np.eye(5) * ridge)),
                                      np.r_[y, np.zeros(5)], rcond=None)[0])
    return np.array(fitted).T


def local(waveform, delayed):
    lagged = delay_stack(waveform, LAGS)
    power_x = (lagged**2).sum(axis=1)
    power_y = (delayed**2).sum(axis=0)
    cross = (lagged * delayed).sum(axis=1)
    joint_ratio = np.sqrt(np.divide(power_y.sum(), power_x.sum(axis=1),
                                   out=np.zeros(len(LAGS)), where=power_x.sum(axis=1) > 0))
    eligible = (.2 <= joint_ratio) & (joint_ratio <= .8)
    local_joint = 0.
    if np.any(eligible):
        values = np.abs(cross[eligible].sum(axis=1)) / np.sqrt(power_x[eligible].sum(axis=1) * power_y.sum())
        local_joint = np.max(values)
    raw_denom = np.sqrt(power_x * power_y)
    separate = np.divide(abs(cross), raw_denom, out=np.zeros_like(cross), where=raw_denom > 0)
    return local_joint, separate.max(axis=0).mean()


def signed_cosine(estimate, observed):
    powers = (estimate**2).sum() * (observed**2).sum()
    return (estimate * observed).sum() / np.sqrt(powers) if powers > 0 else None


def recount_case(case):
    direct, echo, other = case
    assert np.array_equal(echo[:2], other[:2])
    assert np.allclose((echo**2).sum(axis=(1, 2)), (other**2).sum(axis=(1, 2)), rtol=1e-12, atol=0)
    coefficients = fit_prefix(direct, echo)
    altered_direct = direct.copy()
    altered_direct[2:] *= -1
    altered_delayed = echo.copy()
    altered_delayed[2:] = 0
    assert np.array_equal(coefficients, fit_prefix(altered_direct, altered_delayed))
    predicted = [
        (delay_stack(waveform, TAPS) * coefficients[:, None, :]).sum(axis=0)
        for waveform in direct[2:]
    ] if coefficients is not None else [None, None]
    result = []
    for delayed in (echo[2:], other[2:]):
        rows = []
        for i, candidate in enumerate(delayed):
            local_joint, relaxed = local(direct[i + 2], candidate)
            if coefficients is None:
                return None
            shared = signed_cosine(predicted[i], candidate)
            wrong = signed_cosine(predicted[1 - i], candidate)
            if shared is None or wrong is None:
                return None
            rows.append([shared, local_joint, relaxed, wrong])
        result.append(np.array(rows))
    return result


def pair_sign(echo, other):
    return int(echo > other + 1e-10) - int(other > echo + 1e-10)


@dataclass
class Decision:
    a: int
    b: int
    echo: list
    other: list
    signs: list


def check(directory, manifest):
    donors, clips, edges = fixture["inventory"](directory, manifest)
    assert len(clips) == 219
    windows = sorted(int(center + lag) for center in (12000, 24000, 36000, 48000)
                     for lag in (0, 3840))
    assert all(b - a >= 960 for a, b in zip(windows, windows[1:]))
    assert windows[-1] + 479 == 52319
    decisions = {"fixed": [], "drift": []}
    independent_exceptions = {"fixed": [], "drift": []}
    originals = []
    for panel, a, b, case in fixture["paired_scenes"](donors):
        original = fixture["score_case"](case)
        originals.append((panel, a, b, original))
        independent = recount_case(case) if case is not None else None
        if independent is None:
            assert original is None or any(value is None for rows in original.values()
                                           for row in rows for value in row)
            independent_exceptions[panel].append([a, b, ["abstained"] * len(RULES)])
            continue
        np.testing.assert_allclose(independent, [original["echo"], original["second"]],
                                   rtol=0, atol=2e-11)
        echo, other = np.mean(independent, axis=1).tolist()
        signs = [pair_sign(x, y) for x, y in zip(echo, other)]
        decisions[panel].append(Decision(a, b, echo, other, signs))
        if min(signs) < 1:
            independent_exceptions[panel].append([a, b, signs])
    result = fixture["summarize"](originals, donors, clips, edges)
    for panel, rows in decisions.items():
        summary = result["panels"][panel]
        n = len(rows)
        assert n == summary["scored_pairs"]
        assert n * 4 == summary["late_candidate_windows"]
        assert independent_exceptions[panel] == summary["exceptions"]
        for i, rule in enumerate(RULES):
            if not n:
                continue
            tally = Counter(row.signs[i] for row in rows)
            original = summary["methods"][rule]
            assert (tally[1], tally[0], tally[-1]) == tuple(
                original[key] for key in ("wins", "ties", "reversals"))
            threshold = sorted(row.echo[i] for row in rows)[-ceil(n * .8)]
            assert np.isclose(threshold, original["threshold"], rtol=0, atol=2e-11)
            assert sum(row.echo[i] >= threshold for row in rows) == original["echo_at_threshold"]
            assert sum(row.other[i] >= threshold for row in rows) == original["second_at_threshold"]
        if rows:
            for donor in donors:
                subset = [row for row in rows if donor != row.a and donor != row.b]
                expected = [len(subset)] + [
                    sum(row.signs[0] - row.signs[i] for row in subset) / 2
                    for i in range(1, len(RULES))
                ]
                if subset:
                    assert expected == summary["omissions"][str(donor)]
            print(f"{panel}: {n} paired scenes, all scores, exception lists, operating counts "
                  f"and {len(summary['omissions'])} component deletions agree")
        else:
            print(f"{panel}: no eligible paired scenes")
    print("Matched prefix, candidate levels, timing and prefix-fit cutoff checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    check(args.directory, args.manifest)
