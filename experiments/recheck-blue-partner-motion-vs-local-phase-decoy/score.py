"""Score the frozen S2494B motion forecast. See plan.md."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from math import comb

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

HASHES = (
    "083608e75c62bcdadd44cc3b69afde315947e743b5c36dd89687459b2a711618",
    "1f8cd07da6f16f99ce53b86ed7779284fbb94bf1a2bcf02f13d639f6b4682359",
    "b4c84e3c2693e93e973a274e004e329dfc00f36d019849cf4ffa47ea88a8cef3",
    "719ccac468d92efa34c5a643ec87a0c1dbd2d4bde04c62da5602beb99efb2918",
)
BLOCK = 14400
OFFSETS = (0, -5, -2, 2, 5)


def read_tag(directory, tag, hashes):
    files = [directory / f"Bm190916-TDR{tag} {kind}.mat" for kind in ("1Hzprh", "lunges")]
    for path, expected in zip(files, hashes):
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
                raise ValueError(f"Digest differs: {path.name}")
    data = loadmat(files[0], variable_names=["DN", "p", "pitch", "roll"])
    seconds = (data["DN"].ravel() - 719529) * 86400
    valid = np.isfinite(seconds)
    seconds = np.rint(seconds[valid]).astype(np.int64)
    unique, first, counts = np.unique(seconds, return_index=True, return_counts=True)
    origin = unique[0]
    posture = np.full((unique[-1] - origin + 1, 3), np.nan)
    samples = np.column_stack([data[key].ravel()[valid] for key in ("p", "pitch", "roll")])
    posture[unique[counts == 1] - origin] = samples[first[counts == 1]]
    mark_times = loadmat(files[1], variable_names=["LungeDN"])["LungeDN"].ravel()
    marks = np.unique(np.rint((mark_times[np.isfinite(mark_times)] - 719529) * 86400000))
    return origin, posture, marks


def windows(tag, seconds, future, offset=0):
    origin, posture, marks = tag
    depth = posture[:, 0]
    below = np.isfinite(depth) & (depth > 15)
    previous_shallow = np.r_[False, np.isfinite(depth[:-1]) & (depth[:-1] <= 15)]
    index = np.arange(depth.size)
    starts = np.maximum.accumulate(np.where(below & previous_shallow, index, -1))
    invalid = np.maximum.accumulate(np.where(~below, index, -1))
    idx = seconds - (origin + offset)
    local = idx[:, None] + np.arange(-10, future + 1)
    inside = (local >= 0) & (local < depth.size)
    samples = posture[np.clip(local, 0, depth.size - 1)].copy()
    samples[~inside] = np.nan
    age_index = np.clip(idx, 0, depth.size - 1)
    eligible_dive = below[age_index] & (starts[age_index] > invalid[age_index])
    dive = np.where(eligible_dive, starts[age_index] + origin + offset, -1)
    prefix = samples[:, :11]
    depth_now = prefix[:, -1, 0]
    vertical = (depth_now - prefix[:, 0, 0]) / 10
    motion = np.mean(np.abs((np.diff(prefix[:, :, 1:], axis=1) + np.pi) % (2 * np.pi) - np.pi), axis=1)
    marks = marks + offset * 1000
    mark_index = np.searchsorted(marks, seconds * 1000, side="left")
    last_mark = np.r_[-np.inf, marks][mark_index]
    mark_age = np.minimum(180, seconds - last_mark / 1000)
    end_angles = prefix[:, -1, 1:]
    angles = np.column_stack((np.sin(end_angles), np.cos(end_angles)))
    followup = np.isfinite(samples[:, 11:, 0]).all(axis=1)
    return dict(dive=dive, finite=np.isfinite(prefix).all(axis=(1, 2)), motion=motion,
                context=np.column_stack((depth_now, vertical, seconds - dive, mark_age)),
                angles=angles, steady=(np.diff(prefix[:, :, 0], axis=1) >= 0).all(axis=1),
                future=followup, future_depth=samples[:, 10:, 0])


def build(tag_b, tag_a, offset, pressure, output=None):
    end_b = tag_b[0] + len(tag_b[1]) - 1
    end_a = tag_a[0] + offset + len(tag_a[1]) - 1
    start = max(tag_b[0], tag_a[0] + offset)
    t = np.arange(-(-start // 10) * 10, min(end_b, end_a) + 1, 10)
    blocks = t // BLOCK
    future = 30 if pressure else 20
    b = windows(tag_b, t, future)
    a = windows(tag_a, t, future, offset)
    depth_min = 30 if pressure else 15
    after_border = t - blocks * BLOCK
    within = (after_border >= 180) & (after_border + future < BLOCK)
    starts = (b["dive"] >= blocks * BLOCK) & (a["dive"] >= blocks * BLOCK)
    prefix = b["finite"] & a["finite"] & starts & within
    prefix &= (b["context"][:, 0] > depth_min) & (a["context"][:, 0] > depth_min)
    if pressure:
        prefix &= b["steady"]
    cover = b["future"] & a["future"]
    decoy = np.full(t.size, -1, dtype=int)
    dims = 3 if pressure else 4
    context = np.column_stack((b["context"][:, :dims], a["context"][:, :dims]))
    bounds = np.tile(np.array([15, .5, 30, 30])[:dims], 2)
    for i in np.flatnonzero(prefix & cover):
        left = max(0, i - 180)
        candidates = np.arange(left, i - 5)
        accepted = prefix[candidates] & (blocks[candidates] == blocks[i])
        accepted &= (b["dive"][candidates] != b["dive"][i]) & (a["dive"][candidates] != a["dive"][i])
        candidates = candidates[accepted]
        distances = (context[candidates] - context[i]) / bounds
        keep = (np.abs(distances) <= 1).all(axis=1)
        if keep.any():
            costs = np.sum(distances[keep] ** 2, axis=1)
            decoy[i] = candidates[keep][np.flatnonzero(costs == costs.min())[-1]]
    if pressure:
        depth = b["future_depth"]
        crossed = (depth[:, :-1] > 10) & (depth[:, 1:] <= 10)
        next_delay = np.where(crossed.any(axis=1), np.argmax(crossed, axis=1) + 1., np.inf)
    else:
        marks = tag_b[2]
        next_mark = np.r_[marks, np.inf][np.searchsorted(marks, t * 1000, side="right")]
        next_delay = (next_mark - t * 1000) / 1000
    matched = decoy >= 0
    early = next_delay <= 10
    positive = (next_delay > 10) & (next_delay <= future)
    if output is not None:
        reason = np.select(
            [~(b["finite"] & a["finite"]), ~within, ~starts,
             ~(b["context"][:, 0] > depth_min) | ~(a["context"][:, 0] > depth_min),
             pressure & ~b["steady"], ~cover, ~matched],
            ["prefix_gap", "block_edge", "unknown_or_cross_block_dive", "too_shallow",
             "already_ascending", "followup_gap", "no_decoy"], default="matched")
        output.extend([int(t[i]), str(reason[i]), int(t[decoy[i]]) if matched[i] else None,
                       int(positive[i]) if prefix[i] and cover[i] else None,
                       int(early[i]) if prefix[i] and cover[i] else None]
                      for i in range(t.size))
    keep = np.flatnonzero(matched)
    shapes = a["motion"][keep]
    baseline = np.column_stack((context[keep], b["angles"][keep], b["motion"][keep]))
    design = (baseline, np.column_stack((baseline, shapes)),
              np.column_stack((baseline, a["motion"][decoy[keep]])))
    counts = {
        "ticks": int(t.size), "prefix": int(prefix.sum()), "eligible": int((prefix & cover).sum()),
        "eligible_positive": int((prefix & cover & positive).sum()),
        "eligible_early": int((prefix & cover & early).sum()),
    }
    return dict(t=t[keep], block=blocks[keep], y=positive[keep], early=early[keep],
                b=b["dive"][keep], a=a["dive"][keep], decoy=t[decoy[keep]], x=design,
                opposed=b["context"][keep, 1] * a["context"][keep, 1] < 0, counts=counts)


def logit(train, y, test):
    if y.min() == y.max():
        return np.full(len(test), (y.sum() + .5) / (len(y) + 1))
    center = train.mean(axis=0)
    spread = train.std(axis=0)
    spread[spread == 0] = 1
    x = np.column_stack((np.ones(len(train)), (train - center) / spread))
    z = np.column_stack((np.ones(len(test)), (test - center) / spread))

    def objective(coef):
        linear = x @ coef
        penalty = .01 * coef.copy()
        penalty[0] = 0
        return (np.mean(np.logaddexp(0, linear) - y * linear) + penalty @ coef / 2,
                x.T @ (expit(linear) - y) / len(y) + penalty)

    fit = minimize(objective, np.zeros(x.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-9, "maxiter": 2000})
    if np.max(np.abs(fit.jac)) > 1e-7:
        raise RuntimeError(f"Fit did not converge: {fit.message}")
    return expit(z @ fit.x)


def dive_brier(dives, error):
    _, inverse, counts = np.unique(dives, return_inverse=True, return_counts=True)
    return np.average(error, weights=1 / counts[inverse], axis=0).tolist()


def evaluate(table, use):
    block = table["block"]
    splits = np.unique(block[use])
    if len(splits) < 2:
        return None, None, {}
    y = table["y"].astype(float)
    dives = table["b"]
    predictions = np.full((len(y), 3), np.nan)
    for group in splits:
        test = use & (block == group)
        train = use & (block != group)
        for j, design in enumerate(table["x"]):
            predictions[test, j] = logit(design[train], y[train], design[test])
    error = (predictions - y[:, None]) ** 2

    def aggregate(subset):
        return dive_brier(dives[subset], error[subset])

    return aggregate(use), predictions, {str(i): aggregate(use & (block == i)) for i in splits}


def summarize(table, use):
    losses, predictions, blocks = evaluate(table, use)
    _, decoy_counts = np.unique(table["decoy"][use], return_counts=True)
    summary = dict(matched=int(use.sum()), positives=int(table["y"][use].sum()),
                   early=int(table["early"][use].sum()),
                   b_dives=len(np.unique(table["b"][use])), a_dives=len(np.unique(table["a"][use])),
                   blocks=len(np.unique(table["block"][use])),
                   opposed=int(table["opposed"][use].sum()), decoys=decoy_counts.size,
                   max_decoy_reuse=int(decoy_counts.max()) if decoy_counts.size else 0,
                   brier=losses, block_brier=blocks)
    return summary, predictions


def prefix_check(tag_b, tag_a, table):
    if not len(table["t"]):
        return 0
    decisions = table["t"][np.unique(np.linspace(0, len(table["t"]) - 1, 9).astype(int))]
    count = 0
    for offset in OFFSETS:
        for tag, shift in ((tag_b, 0), (tag_a, offset)):
            origin, posture, marks = tag
            for t in decisions:
                idx = t - origin - shift
                if not 10 <= idx < len(posture):
                    continue
                original = windows(tag, np.array([t]), 20, shift)
                mutated = (origin, posture[:idx + 1],
                           np.r_[marks[marks < (t - shift) * 1000], (t - shift) * 1000])
                masked = windows(mutated, np.array([t]), 20, shift)
                for feature in ("dive", "finite", "motion", "context", "angles", "steady"):
                    np.testing.assert_equal(original[feature], masked[feature])
                count += 1
    return count


def run(directory, save_cases=None):
    b = read_tag(directory, 14, HASHES[:2])
    a = read_tag(directory, 15, HASHES[2:])
    cases = {}
    results = {}
    for name, pressure in (("lunge", False), ("ascent", True)):
        alignments = {}
        for offset in OFFSETS:
            rows = [] if save_cases else None
            table = build(b, a, offset, pressure, rows)
            alignments[offset] = table
            if rows is not None:
                cases[f"{name}:{offset}"] = {"windows": rows}
        common = alignments[0]["t"]
        for table in alignments.values():
            common = np.intersect1d(common, table["t"], assume_unique=True)
        results[name] = {"alignment": {}, "omission": {}}
        for offset, table in alignments.items():
            use = np.ones(len(table["t"]), dtype=bool)
            full, predictions = summarize(table, use)
            shared, _ = summarize(table, np.isin(table["t"], common, assume_unique=True))
            results[name]["alignment"][offset] = {"full": full, "common": shared, **table["counts"]}
            if offset == 0:
                for omitted in np.unique(table["block"]):
                    subset = table["block"] != omitted
                    summary, _ = summarize(table, subset)
                    results[name]["omission"][str(omitted)] = summary
            if save_cases and predictions is not None:
                cases[f"{name}:{offset}"]["scores"] = [
                    [int(t), *[float(p) for p in pred]]
                    for t, pred in zip(table["t"], predictions)]
        results[name]["prefix_checks"] = prefix_check(b, a, alignments[0])
    if save_cases:
        save_cases.write_text(json.dumps({"results": results, "cases": cases}, allow_nan=False),
                              encoding="utf-8")
    print(json.dumps(results, indent=2, allow_nan=False))


def review_clock_support(directory):
    """Separate nominal support selection from pairwise offset refits."""
    b = read_tag(directory, 14, HASHES[:2])
    a = read_tag(directory, 15, HASHES[2:])
    tables = {offset: build(b, a, offset, pressure=False) for offset in OFFSETS}
    nominal = tables[0]
    keep = np.ones(len(nominal["t"]), dtype=bool)
    _, predictions, block_losses = evaluate(nominal, keep)
    error = (predictions - nominal["y"][:, None]) ** 2
    positive_blocks = {str(block) for block in nominal["block"][nominal["y"]]}
    wins = sum(block_losses[block][1] < block_losses[block][2] for block in positive_blocks)
    n_blocks = len(positive_blocks)

    pairwise = {}
    for offset, shifted in tables.items():
        if offset == 0:
            continue
        common, at_zero, at_shift = np.intersect1d(
            nominal["t"], shifted["t"], assume_unique=True, return_indices=True,
        )
        np.testing.assert_array_equal(nominal["y"][at_zero], shifted["y"][at_shift])
        nominal_use = np.isin(nominal["t"], common, assume_unique=True)
        shifted_use = np.isin(shifted["t"], common, assume_unique=True)
        keep &= nominal_use
        zero_brier = evaluate(nominal, nominal_use)[0]
        shift_brier = evaluate(shifted, shifted_use)[0]
        zero_gain = zero_brier[2] - zero_brier[1]
        shift_gain = shift_brier[2] - shift_brier[1]
        pairwise[offset] = {
            "matched": len(common), "positives": int(nominal["y"][at_zero].sum()),
            "zero_brier": zero_brier, "shift_brier": shift_brier,
            "zero_gain": zero_gain, "shift_gain": shift_gain, "gain_change": shift_gain - zero_gain,
        }

    def nominal_subset(use):
        brier = dive_brier(nominal["b"][use], error[use])
        return {"matched": int(use.sum()), "positives": int(nominal["y"][use].sum()),
                "event_rate": float(nominal["y"][use].mean()),
                "brier": brier, "gain": brier[2] - brier[1]}

    return {
        "analysis": "post hoc: common-window selection and pairwise clock refits",
        "nominal_forecasts_retained": nominal_subset(keep),
        "nominal_forecasts_dropped": nominal_subset(~keep),
        "nominal_positive_block_wins": wins,
        "nominal_positive_blocks": n_blocks,
        "nominal_positive_block_binomial_tail_if_independent": (
            sum(comb(n_blocks, k) for k in range(wins, n_blocks + 1)) / 2 ** n_blocks
        ),
        "pairwise_refits": pairwise,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--cases", type=Path)
    output.add_argument("--review-clock-support", action="store_true")
    args = parser.parse_args()
    if args.review_clock_support:
        print(json.dumps(review_clock_support(args.input), indent=2, allow_nan=False))
    else:
        run(args.input, args.cases)
