"""Reconstruct and check the primary buzz interval forecasts from the R tables."""

import argparse
import hashlib
from heapq import nsmallest
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


FIT = {"05-199": ("199a", "199b", "199c"), "17-182": ("182a", "182b"),
       "17-186": ("186a", "186b")}
SCORE = {"19-1": ("241a", "241b"), "19-3": ("244a", "245a"),
         "19-8": ("255b", "255c"), "19-9": ("259a", "259b")}
LIMITS = {"17-182": "2017-07-01T22:18Z", "17-186": "2017-07-06T04:12Z"}
FILES = (
    ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    ("Supplementary_data.Rdata", "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
)
KEY = ["group", "A", "B", "ar", "br"]
NUMBERS = ["x", "y", "q", "Hlo", "Hhi", "Clo", "Chi", "Flo", "Fhi", "H", "C", "F"]


def tag_history(data, name, cutoff):
    tag = data.loc[data.tag == name]
    t, z, s, x, covered = tag[["time", "depth", "stroke", "buzz", "covered"]].to_numpy(
        dtype=float, na_value=np.nan).T
    if cutoff:
        covered = (covered == 1) & (t <= pd.Timestamp(cutoff).timestamp())
    assert np.all(np.diff(t) == 60), name
    good_depth = (covered == 1) & np.isfinite(z)
    history = {}
    for i in range(5, len(tag)):
        span = slice(i - 5, i)
        if not (good_depth[i - 5:i + 1].all() and np.isfinite(s[span]).all()
                and np.isfinite(x[span]).all()):
            continue
        d = z[i] - z[i - 1]
        movement = [z[i], d, abs(d), np.sign(d), z[i - 1] - z[i - 2],
                    z[i] - z[i - 5], s[i - 1], s[span].mean()]
        next_change = z[i + 1] - z[i] if i + 1 < len(z) and good_depth[i + 1] else np.nan
        history[t[i]] = (tag.index[i], tag.index[i - 1], movement,
                         x[i - 1], x[span].mean(), x[i - 5:i - 1].mean(), next_change)
    return t, history


def reconstruct(raw, groups, transfer):
    fields = (["ind", "datetime", "depth_first", "fluken", "BUZZ_pres"] if transfer else
              ["Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"])
    data = raw["mtab"][fields].copy()
    data.columns = ["tag", "time", "depth", "stroke", "buzz"]
    data["covered"] = raw["fitBool_baseline"] if transfer else True
    if not transfer:
        data["buzz"] = data.buzz.where(data.buzz.isna(), (data.buzz > 0).astype(float))
    records, missing = [], Counter()
    for group, names in groups.items():
        tags = {n: tag_history(data, f"sw{group[:2]}_{n}", LIMITS.get(group)) for n in names}
        for a, b in zip(names, (*names[1:], names[0])):
            clocks, donor = tags[a]
            for t, (br, _, bm, bx, bmean, _, y) in tags[b][1].items():
                if bm[0] < 100 or bm[2] < 10:
                    continue
                j = np.searchsorted(clocks, t - 60, side="right") - 1
                if j < 0 or t - clocks[j] >= 120 or clocks[j] not in donor:
                    continue
                _, ar, am, x, _, amean, _ = donor[clocks[j]]
                if not np.isfinite(y):
                    missing[group, int(x)] += 1
                    continue
                h = [*bm, bx, bmean]
                gap = am[0] - bm[0]
                features = [*h, *am, amean, abs(gap), int(gap * bm[1] > 0)]
                records.append((group, a, b, ar, br, x, y, features))
    cases = pd.DataFrame(records, columns=[*KEY, "x", "y", "features"])
    return cases.sort_values(["group", "A", "br"]).reset_index(drop=True), missing


def neighbours(train, score, dimensions):
    fit = np.stack(train.features)[:, :dimensions]
    target = np.stack(score.features)[:, :dimensions]
    scale = fit.std(axis=0)
    scale[scale == 0] = 1
    # Distances from raw differences. Use a heap and explicit interpolation
    # at ranks 3.9 and 35.1 (zero-based) to check the primary implementation.
    closest = []
    for row in target:
        dist = np.linalg.norm((fit - row) / scale, axis=1)
        closest.append(nsmallest(40, range(len(dist)), key=dist.__getitem__))
    y = np.sort(train.y.to_numpy()[closest], axis=1)
    limits = (.1*y[:, 3] + .9*y[:, 4], .9*y[:, 35] + .1*y[:, 36])
    return limits, train.x.to_numpy()[closest].mean(axis=1)


def loss(y, lo, hi):
    return hi - lo + 10 * np.maximum.reduce((lo - y, y - hi, np.zeros_like(y)))


def best_coefficient(score, weight):
    lo, hi, residual = score.Clo, score.Chi, score.x - score.q
    half = (hi - lo) / 2
    y_gap = abs(score.y - (hi + lo) / 2)
    width_slope = half * residual
    with np.errstate(divide="ignore", invalid="ignore"):
        crossings = (y_gap - half) / width_slope
    candidates = np.r_[0, 1, crossings[(crossings > 0) & (crossings < 1)]]
    losses = [weight @ loss(score.y, lo - k * width_slope, hi + k * width_slope) for k in candidates]
    best = np.argmin(losses)
    return candidates[best], losses[0] - losses[best]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    paths = [args.input / name for name, _ in FILES]
    for path, (_, expected) in zip(paths, FILES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    train, fit_missing = reconstruct(rdata.read_rda(paths[0]), FIT, False)
    score, test_missing = reconstruct(rdata.read_rda(paths[1]), SCORE, True)
    assert len(train) >= 40
    print("fit", len(train), "test", len(score), "missing follow-up by group and X", fit_missing, test_missing)
    (score["Hlo"], score["Hhi"]), _ = neighbours(train, score, 10)
    (score["Clo"], score["Chi"]), score["q"] = neighbours(train, score, 21)
    delta = (score.Chi - score.Clo) / 2 * 0.20 * (score.x - score.q)
    score["Flo"], score["Fhi"] = score.Clo - delta, score.Chi + delta
    for model in "HCF":
        score[model] = loss(score.y, score[model + "lo"], score[model + "hi"])

    reference = pd.read_csv(args.cases)
    score, reference = (frame.sort_values(KEY).reset_index(drop=True) for frame in (score, reference))
    pd.testing.assert_frame_equal(score[KEY], reference[KEY], check_dtype=False)
    np.testing.assert_allclose(score[NUMBERS], reference[NUMBERS], rtol=2e-10, atol=2e-10)
    print(f"Verified {len(score)} matched source locators, exposures, outcomes, forecasts and losses")
    print(score.groupby(["group", "x"]).size().unstack(fill_value=0))
    recipient_loss = score.groupby(["group", "B"])[list("HCF")].mean()
    pair_loss = recipient_loss.groupby("group").mean()
    print(pair_loss.to_string(float_format=lambda value: f"{value:.9f}"))
    print("Equal-pair losses H C F", *pair_loss.mean())
    weight = (1 / (len(pair_loss) * score.groupby("group").B.transform("nunique")
                   * score.groupby(["group", "B"]).B.transform("size"))).to_numpy()
    print("Diagnostic coefficient and gain over C", *best_coefficient(score, weight))


if __name__ == "__main__":
    main()
