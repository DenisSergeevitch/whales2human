"""Replay T-1010 from the two locally stored, hash-checked minute archives."""

import argparse
import csv
import hashlib
import itertools
import math
import warnings
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rdata


EARLY = {
    "199": ("199a", "199b", "199c"),
    "182": ("182a", "182b"),
    "186": ("186a", "186b"),
}
LATE = {
    "241": ("241a", "241b"),
    "245": ("244a", "245a"),
    "255": ("255b", "255c"),
    "259": ("259a", "259b"),
}
INPUTS = (
    ("Manuscript_mtab_etab.Rd",
     "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    ("Supplementary_data.Rdata",
     "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
)
MINUTE = 600  # integer tenths of a second
RIDGE = 0.02
CUE_WEIGHT = math.log(1.5)


@dataclass(frozen=True)
class Minute:
    tick: int
    row: int
    depth: float
    mark: float
    baseline: bool


@dataclass(frozen=True)
class Case:
    group: str
    caller: str
    recipient: str
    cue: Minute
    decision: Minute
    followup: Minute
    side: int
    gap: float
    lag: float
    approach: float
    prior: float
    retreat: float
    features: tuple

    @property
    def outcome(self):
        return int(self.retreat >= 10)


def load_tags(folder, late):
    filename, expected = INPUTS[late]
    data = (folder / filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {filename}")
    # This decodes serialization as data, without loading R or executing R code.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        archive = rdata.conversion.convert(rdata.parser.parse_data(data, extension=".rda"))
    table = archive["mtab"]
    if late:
        tag_key, time_key = "ind", "datetime"
        table = table.assign(mark=table["BUZZ_pres"], baseline=archive["fitBool_baseline"])
    else:
        tag_key, time_key = "Tag_ID", "Start_UTC"
        table = table.assign(mark=table["nBUZZ"], baseline=table["Session"] == "Baseline")
    groups = LATE if late else EARLY
    wanted = set(itertools.chain.from_iterable(groups.values()))
    tags = {}
    for label, track in table.groupby(tag_key, observed=True):
        name = label[-4:]
        if name not in wanted:
            continue
        if name in tags:
            raise ValueError(f"Duplicate tag suffix {name}")
        ts = track[time_key].to_numpy(float)
        ticks = np.rint(10 * ts).astype(np.int64)
        if not np.allclose(ticks, 10 * ts, rtol=0, atol=1e-4):
            raise ValueError(f"Clock off the 0.1 s grid on {name}")
        marks = track["mark"].to_numpy(float, na_value=np.nan, copy=True)
        valid = marks[np.isfinite(marks)]
        if np.any((valid < 0) | (valid != np.floor(valid)) | (late & (valid > 1))):
            raise ValueError(f"Unexpected buzz category on {name}")
        marks[np.isfinite(marks)] = valid > 0
        tags[name] = sorted(
            (Minute(int(tick), int(row), depth, mark, baseline)
             for tick, row, depth, mark, baseline in zip(
                 ticks, track.index, track["depth_first"].to_numpy(float, na_value=np.nan),
                 marks, track["baseline"].fillna(False).to_numpy(bool))),
            key=lambda minute: minute.tick,
        )
        if len(set(ticks)) != len(ticks):
            raise ValueError(f"Duplicate clock minute on {name}")
    if tags.keys() != wanted:
        raise ValueError(f"Missing tag(s) in {filename}: {sorted(wanted - tags.keys())}")
    return tags


def consecutive(rows):
    return all(right.tick - left.tick == MINUTE for left, right in zip(rows, rows[1:]))


def history(depths, marks, side):
    changes = [right - left for left, right in zip(depths, depths[1:])]
    return (side * changes[-1], side * (depths[-1] - depths[0]),
            sum(map(abs, changes)), marks[-1], sum(marks))


def select_direction(group, caller, recipient, source, receiver):
    cases, exclusions = [], Counter()
    ticks = [row.tick for row in source]
    for i, decision in enumerate(receiver):
        if i < 3 or not consecutive(receiver[i-3:i+1]):
            exclusions["B history"] += 1
            continue
        if i + 1 == len(receiver) or not consecutive(receiver[i:i+2]):
            exclusions["B follow-up"] += 1
            continue
        b = receiver[i-3:i+2]
        if not all(row.baseline for row in b[:-1]):
            exclusions["B baseline"] += 1
            continue
        t = decision.tick
        j = bisect_right(ticks, t - MINUTE - 300) - 1
        if j < 3 or j + 1 == len(source):
            exclusions["A window"] += 1
            continue
        a = source[j-3:j+2]
        lag = (t - a[-1].tick) / 10
        if not consecutive(a) or not 30 <= lag < 90:
            exclusions["A window"] += 1
            continue
        if not all(row.baseline for row in a[:-1]):
            exclusions["A baseline"] += 1
            continue
        a_depth = [row.depth for row in a]
        b_depth = [row.depth for row in b]
        a_marks = [row.mark for row in a[:-1]]
        b_marks = [row.mark for row in b[:3]]
        if not all(map(math.isfinite, a_depth + b_depth + a_marks + b_marks)):
            exclusions["missing depth or mark"] += 1
            continue
        gap = abs(decision.depth - a[-1].depth)
        if min(decision.depth, a[-1].depth) < 20 or not 20 <= gap <= 200:
            exclusions["depth or gap"] += 1
            continue
        side = 1 if decision.depth > a[-1].depth else -1
        approach = side * (a[-1].depth - a[-2].depth)
        if approach < 10:
            exclusions["A not approaching"] += 1
            continue
        prior = side * (decision.depth - b[2].depth)
        if prior > 5 or side * (decision.depth - b[1].depth) > 10:
            exclusions["B already retreating"] += 1
            continue
        retreat = side * (b[-1].depth - decision.depth)
        features = (decision.depth, a[-1].depth, side, gap, lag,
                    *history(b_depth[:4], b_marks, side),
                    *history(a_depth[1:], a_marks[:3], side))
        cases.append(Case(group, caller, recipient, a[-2], decision, b[-1],
                          side, gap, lag, approach, prior, retreat, features))
    return cases, exclusions


def select(tags, groups):
    cases = []
    for group, names in groups.items():
        excluded = Counter()
        n = len(cases)
        for caller, recipient in itertools.permutations(names, 2):
            found, reasons = select_direction(group, caller, recipient,
                                              tags[caller], tags[recipient])
            cases.extend(found)
            excluded.update(reasons)
            print(f"direction {group} {caller}->{recipient}: "
                  f"{len(found)}/{len(tags[recipient])}, "
                  f"marks {sum(c.cue.mark for c in found):.0f}, "
                  f"retreats {sum(c.outcome for c in found)}")
        print(f"screen {group}: selected {len(cases) - n}, excluded {dict(excluded)}")
    return cases


def sigmoid(logit):
    return np.exp(-np.logaddexp(0, -logit))


def loss(y, logit):
    return np.logaddexp(0, (1 - 2 * y) * logit)


def ridge_logistic(x, y, weights):
    if not 0 < weights @ y < 1:
        raise ValueError("Both classes are required in training")
    penalty = np.diag([0, *([RIDGE] * (x.shape[1] - 1))])
    coef = np.zeros(x.shape[1])

    def objective(beta):
        return weights @ loss(y, x @ beta) + (beta @ penalty @ beta) / 2

    for _ in range(80):
        p = sigmoid(x @ coef)
        gradient = x.T @ (weights * (p - y)) + penalty @ coef
        if np.max(np.abs(gradient)) < 1e-10:
            return coef
        hessian = x.T @ (x * (weights * p * (1 - p))[:, None]) + penalty
        step = np.linalg.solve(hessian, gradient)
        old = objective(coef)
        for reduction in range(32):
            updated = coef - step / 2**reduction
            if objective(updated) <= old + 1e-15:
                coef = updated
                break
        else:
            raise ValueError("Ridge step failed to reduce the objective")
    raise ValueError("Ridge fit did not converge")


def group_indices(cases):
    out = defaultdict(list)
    for index, case in enumerate(cases):
        out[case.group].append(index)
    return out


def fit(train, test):
    observed = np.asarray([c.features for c in train])
    indices = group_indices(train)
    weights = np.zeros(len(train))
    for rows in indices.values():
        weights[rows] = 1 / (len(indices) * len(rows))
    center = weights @ observed
    scale = np.sqrt(weights @ ((observed - center) ** 2))
    scale[np.ptp(observed, axis=0) == 0] = 1

    def design(features):
        return np.column_stack((np.ones(len(features)), (features - center) / scale))

    x = design(observed)
    out = design(np.asarray([c.features for c in test]))
    retreat = ridge_logistic(x, np.asarray([c.outcome for c in train]), weights)
    cue = ridge_logistic(x, np.asarray([c.cue.mark for c in train]), weights)
    return out @ retreat, sigmoid(out @ cue)


def summarize(cases, logit, q):
    y = np.asarray([c.outcome for c in cases])
    mark = np.asarray([c.cue.mark for c in cases])
    residual = mark - q
    baseline = loss(y, logit)
    scores = loss(y, logit + CUE_WEIGHT * residual)
    indices = group_indices(cases)

    def equal_group(values):
        return float(np.mean([np.mean(values[rows]) for rows in indices.values()]))

    gains = baseline - scores
    group_gains = []
    supported = 0
    for group, rows in indices.items():
        yy, flags = y[rows], mark[rows].astype(bool)
        n, retreats = len(rows), int(yy.sum())
        n_marked = int(flags.sum())
        supported += min(n_marked, n - n_marked) >= 5 and min(retreats, n - retreats) >= 3
        group_gains.append(gains[rows].mean())
        print(f"score {group} n={n}: retreat with start {yy[flags].sum()}/{n_marked}, "
              f"without {yy[~flags].sum()}/{n - n_marked}, "
              f"loss {baseline[rows].mean():.9f} -> {scores[rows].mean():.9f}, "
              f"saved {group_gains[-1]:+.9f}")
    overall = equal_group(gains)
    relative = overall / equal_group(baseline)
    draws = [np.mean(draw) for draw in itertools.product(group_gains, repeat=len(group_gains))]
    low, high = np.quantile(draws, (0.025, 0.975))
    largest = max(indices, key=lambda group: len(indices[group]))
    omitted = [gain for group, gain in zip(indices, group_gains) if group != largest]
    omit_score = float(np.mean(omitted)) if omitted else float("nan")
    print(f"test total {len(y)}, retreats {y.sum()}, marked {int(mark.sum())}")
    print(f"equal-deployment loss {equal_group(baseline):.9f} -> {equal_group(scores):.9f}, "
          f"saved {overall:+.9f} ({relative:+.4%})")
    print(f"deployment resamples 95% {low:+.9f} to {high:+.9f}, "
          f"without {largest} {omit_score:+.9f}")
    print(f"per minute loss {baseline.mean():.9f} -> {scores.mean():.9f}")

    strata = defaultdict(list)
    for i, c in enumerate(cases):
        hour = c.decision.tick // (60 * MINUTE)
        strata[c.group, c.caller, c.recipient, hour, c.side].append(i)
    strata = [np.asarray(rows) for rows in strata.values() if len(rows) > 1]
    movable = sum(len(rows) for rows in strata if np.ptp(mark[rows]) > 0)
    rng = np.random.default_rng(20261221)
    as_good = marks_as_good = 0
    for _ in range(999):
        rotated = residual.copy()
        rotated_marks = mark.copy()
        for rows in strata:
            offset = rng.integers(len(rows))
            rotated[rows] = np.roll(residual[rows], offset)
            rotated_marks[rows] = np.roll(mark[rows], offset)
        placebo = equal_group(baseline - loss(y, logit + CUE_WEIGHT * rotated))
        as_good += placebo >= overall - 1e-14
        # Post hoc sensitivity: keep each case's expected q in place.
        marks_placebo = equal_group(baseline - loss(y, logit + CUE_WEIGHT * (rotated_marks - q)))
        marks_as_good += marks_placebo >= overall - 1e-14
    tail = (1 + as_good) / 1000
    print(f"rotation {as_good}/999 as good, tail {tail:.3f}, mixed-stratum minutes {movable}")
    print(f"post hoc mark-only rotation {marks_as_good}/999 as good, "
          f"tail {(1 + marks_as_good) / 1000:.3f}")

    # The log-loss saving is concave in the common weight. A nonpositive
    # initial slope rules out gains for every positive weight in this family.
    slope = equal_group((y - sigmoid(logit)) * residual)
    print(f"initial slope of equal-deployment saving {slope:+.9f}")
    if overall < 0:
        # By concavity, all weights above CUE_WEIGHT lose. The tangent at
        # zero bounds the saving on the remaining interval.
        bound = CUE_WEIGHT * max(0, slope)
        print(f"post hoc bound over nonnegative weights {bound:.9f} "
              f"({bound / equal_group(baseline):.4%})")
    if len(cases) < 120 or min(y.sum(), len(y) - y.sum()) < 20 or supported < 3:
        print(f"verdict insufficient support ({supported} qualifying deployments)")
    elif relative < 0.01 or sum(gain > 0 for gain in group_gains) < 3 or omit_score <= 0:
        print("verdict retire the frozen update")
    elif tail > 0.05 or not movable:
        print("verdict timing inconclusive")
    else:
        print("verdict supported in this archive")
    return scores, baseline


def write_cases(path, cases, logit, q, changed, baseline):
    with path.open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("group", "caller", "recipient", "cue_row", "decision_row", "followup_row",
                         "tick", "lag_s", "side", "gap_m", "a_approach_m", "b_prior_m",
                         "b_retreat_m", "retreat", "mark", "p", "q", "updated_p", "saved"))
        for c, base_logit, expected, saving in zip(cases, logit, q, baseline - changed):
            updated = sigmoid(base_logit + CUE_WEIGHT * (c.cue.mark - expected))
            writer.writerow((c.group, c.caller, c.recipient, c.cue.row, c.decision.row, c.followup.row,
                             c.decision.tick, c.lag, c.side, c.gap, c.approach, c.prior, c.retreat,
                             c.outcome, int(c.cue.mark), sigmoid(base_logit), expected, updated,
                             saving))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", type=Path, help="write test forecasts and row locators to local CSV")
    parser.add_argument("--train-only", action="store_true", help="inspect only training coverage")
    args = parser.parse_args()
    train = select(load_tags(args.inputs, False), EARLY)
    print(f"training {len(train)}, retreats {sum(c.outcome for c in train)}, "
          f"marked {sum(c.cue.mark for c in train):.0f}")
    if args.train_only:
        return
    test = select(load_tags(args.inputs, True), LATE)
    if not test:
        print("verdict insufficient support (no eligible test minutes)")
        return
    logit, q = fit(train, test)
    changed, baseline = summarize(test, logit, q)
    if args.cases:
        write_cases(args.cases, test, logit, q, changed, baseline)


if __name__ == "__main__":
    main()
