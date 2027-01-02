"""Rebuild the frozen ADEON sample and compare angular and motion predictions."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import hashlib
import io
import math
import os
from pathlib import Path
import re
import subprocess

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
HASHES = {
    "corrected/season-windows.csv": "3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44",
    "corrected/heading-windows.csv": "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",
    "corrected/echo-tracks.csv": "b0cff817e1028bb2ba504386e93e1adad5fc7a368b7c3ad1af2d8f151830877a",
    "season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "season-files.csv": "45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda",
    "test-files.csv": "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
}
ID_PATTERN = re.compile(r"AMAR(\d+)(?:\.(\d+))?\.(\d{8}T\d{6}Z)(?:\.flac)?\Z")


def read(name):
    path = f"{BASE}:experiments/adeon/{name}"
    raw = subprocess.check_output(["git", "show", path])
    if hashlib.sha256(raw).hexdigest() != HASHES[name]:
        raise ValueError(f"Checksum mismatch: {path}")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


def ident(value):
    match = ID_PATTERN.fullmatch(value.rsplit("/", 1)[-1])
    if match is None:
        raise ValueError(f"Malformed recording name: {value}")
    serial, channel, stamp = match.groups()
    return serial, channel, stamp


def unique_put(table, key, value):
    if key in table and table[key] != value:
        raise ValueError(f"Conflicting rows for {key}")
    table[key] = value


def inventory():
    echo = defaultdict(dict)
    for row in read("corrected/echo-tracks.csv"):
        if row["deployment"] not in {"ble501", "ble508", "ble705"}:
            continue
        serial, _, stamp = ident(row["recording"])
        if row["deployment"] != f"ble{serial}":
            raise ValueError(f"Echo deployment mismatch: {row['recording']}")
        unique_put(echo[serial, stamp], int(row["track"]), int(row["fitting"]))

    allowed = set()
    movement, pairs = defaultdict(dict), defaultdict(set)
    for table, manifest, serials in (
        ("season", "season-files.csv", {"501", "508"}),
        ("heading", "test-files.csv", {"705"}),
    ):
        evidence = defaultdict(dict)
        for row in read(manifest):
            if not row["file"].startswith("ble/"):
                continue
            serial, channel, stamp = ident(row["file"])
            if serial in serials:
                unique_put(evidence[serial, stamp], channel, (row["bytes"], row["sha256"]))
        for key, channels in evidence.items():
            if set(channels) == ({None} if key[0] == "705" else set("1234")):
                allowed.add(key)
        for row in read(f"corrected/{table}-windows.csv"):
            if not row["station_day"].startswith("ble"):
                continue
            serial, _, stamp = ident(row["recording"])
            if serial not in serials or row["station_day"] != f"ble{stamp[:8]}":
                raise ValueError(f"Unexpected BLE movement row: {row['recording']}")
            unique_put(movement[serial, stamp], (int(row["whale"]), int(row["window"])),
                       (int(row["windows"]), float(row["speed"]),
                        float(row["bearing"]), float(row["range"])))
        measures = {}
        for row in read(f"{table}-pairs.csv"):
            serial, _, stamp = ident(row["recording"])
            if serial not in serials:
                continue
            first, second = sorted([int(row["whale_a"]), int(row["whale_b"])])
            if first == second:
                raise ValueError("Self pair in published pairs")
            unique_put(measures, (serial, stamp, first, second), float(row["degrees_apart"]))
            pairs[serial, stamp].add((first, second))
    return movement, pairs, allowed, echo


def select(mode="primary"):
    movement, pairs, allowed, echo = inventory()
    records = sorted(movement.keys() & pairs.keys() & allowed)
    spans, covered = {}, set()
    missed = []
    for key in sorted((movement.keys() | pairs.keys()) - set(records)):
        missing = [label for label, table in (
            ("movement", movement), ("pairs", pairs), ("manifest", allowed),
        ) if key not in table]
        missed.append(("record", *key, "", "", "", "missing_" + "+".join(missing)))
    for key in records:
        serial, stamp = key
        start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        window_totals = {row[0] for row in movement[key].values()}
        if len(window_totals) != 1:
            raise ValueError(f"Conflicting recorded windows: {key}")
        duration = window_totals.pop() * (30 if serial == "705" else 60)
        end = start + timedelta(seconds=duration)
        spans[key] = start.date()
        covered.update((start.date(), end.date()))
    day_blocks = {}
    prior = None
    for day in sorted(covered):
        if prior is None or (day - prior).days > 2:
            block = day.isoformat()
        day_blocks[day] = block
        prior = day

    counts = defaultdict(Counter)
    windows = {}
    rows = []
    for serial, stamp in records:
        key = serial, stamp
        block = day_blocks[spans[key]]
        counter = counts[serial]
        counter["candidate_recordings"] += 1
        notes = echo.get(key, {})
        max_whale = max(whale for whale, _ in movement[key])
        if not notes:
            reason = "echo_missing"
        elif sorted(notes) != list(range(len(notes))) or len(notes) <= max_whale:
            reason = "echo_indices"
        elif min(notes.values()) < 15:
            reason = "echo_fitting"
        else:
            reason = "echo_pass"
        counter[reason] += 1
        if reason != "echo_pass" and mode != "no_echo":
            missed.append(("record", serial, stamp, "", "", "", reason))
            continue
        by_whale = defaultdict(set)
        for whale, window in movement[key]:
            by_whale[whale].add(window)
        for first, second in sorted(pairs[key]):
            common = by_whale[first] & by_whale[second]
            if not common:
                counter["no_common_window"] += 1
                missed.append(("pair", serial, stamp, first, second, "", "no_common_window"))
            for window in sorted(common):
                counter["common_windows"] += 1
                a, b = movement[key][first, window], movement[key][second, window]
                _, s1, a1, r1 = a
                _, s2, a2, r2 = b
                gap = math.degrees(abs(math.remainder(a1 - a2, math.tau)))
                if not (all(map(math.isfinite, (*a, *b))) and
                        250 < r1 < 3500 and 250 < r2 < 3500):
                    reason = "invalid_geometry"
                elif gap < 15 or (gap > 60 and mode != "wide"):
                    reason = "angle"
                elif mode != "no_ratio" and max(r1, r2) / min(r1, r2) < 1.5:
                    reason = "range_ratio"
                else:
                    reason = "eligible"
                counter[reason] += 1
                if reason != "eligible":
                    missed.append(("window", serial, stamp, first, second, window, reason))
                    continue
                for whale, (_, speed, bearing, distance) in ((first, a), (second, b)):
                    track_window = serial, stamp, window, whale
                    windows[track_window] = (1000 * speed / distance, bearing, distance)
                rows.append((block, serial, stamp, first, second, window))
    return rows, windows, counts, missed


def hier_weights(keys):
    remaining = Counter()
    for key in keys:
        for size in range(len(key) + 1):
            remaining[key[:size]] += 1
    # Count children rather than rows at each branch.
    children = Counter(key[:-1] for key in remaining if key)
    return np.array([
        1 / math.prod(children[key[:size]] for size in range(len(key)))
        / remaining[key]
        for key in keys
    ])


def pair_key(row):
    return tuple(sorted(row[3:5]))


def pair_training_weights(rows):
    return hier_weights([(row[0], row[1:3], pair_key(row)) for row in rows])


def check_pair_weights(rows):
    recording = [row for row in rows if row[1:3] == ("705", "20200317T151956Z")]
    counts = Counter(pair_key(row) for row in recording)
    assert counts == {(0, 2): 3, (1, 2): 3, (1, 3): 2}, counts
    swapped = [(*row[:3], row[4], row[3], row[5]) if i % 2 else row
               for i, row in enumerate(recording)]
    expected = [1 / (3 * counts[pair_key(row)]) for row in recording]
    for sample in (recording, swapped):
        np.testing.assert_allclose(pair_training_weights(sample), expected, rtol=0, atol=1e-12)
    print("Pair weights: AMAR705.20200317T151956Z has three equal totals (3, 3, 2 windows)")


def full_rank(design, w, rank):
    weighted = np.sqrt(w[:, None]) * design
    norms = np.linalg.norm(weighted, axis=0)
    if len(design) < rank or np.any(norms == 0):
        return False
    singular = np.linalg.svd(weighted / norms, compute_uv=False)
    return len(singular) == rank and singular[-1] >= 0.02 * singular[0]


def geometry(rows, windows, perturbation=0):
    index = {key: k for k, key in enumerate(sorted(windows))}
    bearings = np.array([windows[key][1] for key in index])
    scales = np.array([1000 / windows[key][2] for key in index])
    if perturbation:
        for key, k in index.items():
            serial, stamp, _, whale = key
            token = f"AMAR{serial}.{stamp}:{whale}".encode("ascii")
            low_bit = hashlib.sha256(token).digest()[-1] & 1
            scales[k] /= 1.2 if low_bit == (perturbation == 1) else 0.8
    x = np.column_stack((-np.sin(bearings), np.cos(bearings))) * scales[:, None]
    links = np.array([
        (index[serial, stamp, window, first], index[serial, stamp, window, second])
        for _, serial, stamp, first, second, window in rows
    ], dtype=int).reshape(-1, 2)
    return index, x, links


def as_product_features(left, right):
    return np.column_stack((
        left[:, 0] * right[:, 0],
        left[:, 0] * right[:, 1] + left[:, 1] * right[:, 0],
        left[:, 1] * right[:, 1],
    ))


def folds(rows, windows, perturbation=0):
    index, x, links = geometry(rows, windows, perturbation)
    mean_design = np.column_stack((np.ones(len(x)), x))
    features = as_product_features(x[links[:, 0]], x[links[:, 1]])
    by_block = defaultdict(list)
    for i, (block, serial, *_rest) in enumerate(rows):
        by_block[block, serial].append(i)

    ready, failed = {}, {}
    for held_block, serial in sorted(by_block):
        test = by_block[held_block, serial]
        training = [i for (block, dev), indices in by_block.items()
                    if dev == serial and block != held_block for i in indices]
        if len({rows[i][0] for i in training}) < 2 or len(training) < 24:
            failed[held_block, serial] = ("training_support", test)
            continue
        group_by_track = {}
        for i in training:
            for j in links[i]:
                group_by_track[j] = rows[i][:3]
        mean_indices = np.array(sorted(group_by_track))
        mean_w = hier_weights([group_by_track[j] for j in mean_indices])
        product_w = pair_training_weights(rows[i] for i in training)
        if not full_rank(mean_design[mean_indices], mean_w, 3):
            failed[held_block, serial] = ("mean_rank", test)
        elif not full_rank(np.column_stack((np.ones(len(training)), features[training])),
                           product_w, 4):
            failed[held_block, serial] = ("product_rank", test)
        else:
            ready[held_block, serial] = (training, test, mean_indices, mean_w, product_w)
    return ready, failed, index, mean_design, features, links


def describe(rows, counts, ready, failed):
    for serial, tally in sorted(counts.items()):
        chosen = [row for row in rows if row[1] == serial]
        print(f"AMAR{serial} {dict(sorted(tally.items()))}")
        print("  selected:", len(chosen), "pair-windows,",
              len({row[:5] for row in chosen}), "pairs,",
              len({row[2] for row in chosen}), "recordings,",
              len({row[2][:8] for row in chosen}), "days,",
              len({row[0] for row in chosen}), "blocks")
    for (block, serial), (reason, indices) in sorted(failed.items()):
        print("withheld", block, serial, len(indices), reason)
    print("Supported blocks:", len({block for block, _ in ready}), "of",
          len({row[0] for row in rows}))
    print("Supported block-deployment folds:", len(ready), "of", len(ready) + len(failed))


class FitError(RuntimeError):
    """A constrained fit did not return a usable solution."""


def product_prediction(x, y, weights, target, combined):
    """Minimize weighted least squares over a 2D covariance cone."""
    from scipy.optimize import minimize

    # C = [[t+a, b], [b, t-a]] is PSD iff t >= length((a, b)).
    design = np.column_stack((x[:, 0] + x[:, 2], x[:, 0] - x[:, 2], x[:, 1]))
    dest = np.column_stack((target[:, 0] + target[:, 2],
                            target[:, 0] - target[:, 2], target[:, 1]))
    bounds = [(0, None), (None, None), (None, None)]
    if combined:
        design = np.column_stack((design, np.ones(len(design))))
        dest = np.column_stack((dest, np.ones(len(dest))))
        bounds.append((0, None))
    gram = design.T @ (weights[:, None] * design)
    rhs = design.T @ (weights * y)
    # The cone's polar certifies an exact zero solution. Keep exact ties exact.
    if rhs[0] <= -np.linalg.norm(rhs[1:3]) and (not combined or rhs[-1] <= 0):
        return np.zeros(len(target))
    scale = max(1e-12, np.linalg.norm(gram), np.linalg.norm(rhs))
    gram, rhs = gram / scale, rhs / scale

    def objective(beta):
        return beta @ (gram @ beta / 2 - rhs)

    def gradient(beta):
        return gram @ beta - rhs

    def cone(beta):
        return beta[0] - np.linalg.norm(beta[1:3])

    def jacobian(beta):
        deriv = np.zeros(len(beta))
        deriv[0] = 1
        length = np.linalg.norm(beta[1:3])
        if length:
            deriv[1:3] = -beta[1:3] / length
        return deriv

    def project(beta):
        """Euclidean projection onto the Lorentz cone times the nonnegative line."""
        beta = beta.copy()
        length = np.linalg.norm(beta[1:3])
        if length <= -beta[0]:
            beta[:3] = 0.0
        elif length > beta[0]:
            beta[0] = (beta[0] + length) / 2
            beta[1:3] *= beta[0] / length
        if combined:
            beta[-1] = max(0.0, beta[-1])
        return beta

    start = project(np.linalg.lstsq(gram, rhs, rcond=None)[0])
    result = minimize(objective, start, jac=gradient, method="SLSQP", bounds=bounds,
                      constraints={"type": "ineq", "fun": cone, "jac": jacobian},
                      options={"ftol": 1e-12, "maxiter": 300})
    if not np.all(np.isfinite(result.x)):
        raise FitError(f"Nonfinite covariance fit: {result.message}")
    value = project(result.x)
    if not result.success or cone(result.x) < -1e-9:
        # Refine a boundary fit and certify it with the projected gradient.
        # The scaling above bounds the gradient's Lipschitz constant by one.
        accelerated = value.copy()
        step = 1.0
        for _ in range(10000):
            candidate = project(accelerated - gradient(accelerated))
            new_step = (1 + math.sqrt(1 + 4 * step * step)) / 2
            accelerated = candidate + ((step - 1) / new_step) * (candidate - value)
            step = new_step
            value = candidate
            if np.linalg.norm(project(value - gradient(value)) - value) <= 1e-9:
                break
        else:
            raise FitError(f"Boundary fit failed certification: {result.message}")
    return dest @ value


def evaluate(rows, fit, outcomes, combined=True, moment_detail=False):
    ready, _, _, mean_design, features, links = fit
    losses, timing = {}, {}
    for (block, serial), (train, test, mi, mw, pw) in ready.items():
        mean_coef = np.linalg.lstsq(
            mean_design[mi] * np.sqrt(mw)[:, None], outcomes[mi] * np.sqrt(mw), rcond=None,
        )[0]
        residuals = outcomes - mean_design @ mean_coef
        products = residuals[links[:, 0]] * residuals[links[:, 1]]
        angular = np.full(len(test), max(0.0, pw @ products[train]))
        translation = product_prediction(features[train], products[train], pw,
                                         features[test], combined=False)
        predictions = [angular, translation]
        if combined:
            predictions.extend((
                product_prediction(features[train], products[train], pw,
                                   features[test], combined=True),
                np.zeros(len(test)),
            ))
        for i, values in zip(test, (products[test, None] - np.array(predictions).T) ** 2):
            losses[i] = values
        if moment_detail:
            lookup = {rows[i][1:]: i for i in test}
            lag = 4 if serial == "705" else 2
            for i in test:
                dev, stamp, first, second, window = rows[i][1:]
                j = lookup.get((dev, stamp, first, second, window + lag))
                if j is not None:
                    a, b = links[i]
                    c, d = links[j]
                    timing[i] = np.array((
                        (products[i] + products[j]) / 2,
                        (residuals[a] * residuals[d] + residuals[b] * residuals[c]) / 2,
                    ))
    return losses, timing


def summarize(rows, losses, by_day=False):
    by_unit = defaultdict(list)
    for i in sorted(losses):
        block, serial, stamp, first, second, _ = rows[i]
        by_unit[stamp[:8] if by_day else block].append(i)
    result = {}
    for unit, indices in sorted(by_unit.items()):
        keys = [(rows[i][1:3], pair_key(rows[i])) for i in indices]
        average = hier_weights(keys) @ np.array([losses[i] for i in indices])
        result[unit] = average
    return result


def improvement(loss, reverse=False):
    base, challenger = loss[:2] if not reverse else loss[1::-1]
    if not (math.isfinite(base) and math.isfinite(challenger) and base > 0.0):
        raise FitError("A relative reduction requires positive finite comparator loss")
    return (base - challenger) / base


def planted(rows, fit):
    ready, _, index, mean_design, _, _ = fit
    block_of = {(serial, stamp): block for block, serial, stamp, *_ in rows}
    keys = tuple(index)
    all_blocks = sorted(set(block_of.values()))
    records = sorted({key[:2] for key in keys})
    track = sorted({key[:2] + key[3:] for key in keys})
    intervals = sorted({key[:3] for key in keys})
    rng = np.random.default_rng(26122608)
    wins = {}
    print("Synthetic recovery on", len(ready), "held block-deployment folds")
    for name, sigma in (
        ("translation", np.array([0.6, 0.45])),
        ("angular", np.array([0.6])),
    ):
        passes = 0
        for repetition in range(200):
            block_terms = dict(zip(all_blocks, rng.normal(size=(len(all_blocks), len(sigma))) * sigma * 0.5))
            record_terms = dict(zip(records, rng.normal(size=(len(records), len(sigma))) * sigma * math.sqrt(0.5)))
            window_terms = dict(zip(intervals, rng.normal(size=(len(intervals), len(sigma))) * sigma * 0.5))
            own = dict(zip(track, rng.normal(scale=0.7, size=(len(track), 2))))
            y = rng.normal(scale=0.6, size=len(keys))
            for i, key in enumerate(keys):
                record = key[:2]
                term = block_terms[block_of[record]] + record_terms[record] + window_terms[key[:3]]
                axis = mean_design[i, 1:]
                y[i] += axis @ own[record + key[3:]]
                y[i] += (axis @ term) if name == "translation" else term[0]
            try:
                losses, _ = evaluate(rows, fit, y, combined=False)
                score = np.mean(list(summarize(rows, losses).values()), axis=0)
                passes += int(improvement(score, reverse=name == "angular") > 0)
            except FitError as error:
                print("plant failed", name, repetition, str(error))
        print(f"  {name}: {passes}/200")
        wins[name] = passes
    return wins


def real_score(rows, windows, fit, label):
    if len({block for block, _ in fit[0]}) < 8:
        print(label, "has fewer than eight supported blocks")
        return None, {}, {}
    y = np.array([windows[key][0] for key in fit[2]])
    losses, timing = evaluate(rows, fit, y, moment_detail=label == "primary")
    blocks = summarize(rows, losses)
    mean = np.mean(list(blocks.values()), axis=0)
    print(label, "losses angular/translation/combined/zero:", *[f"{x:.8f}" for x in mean],
          "translation gain", f"{100 * improvement(mean):+.3f}%")
    return mean, losses, timing


def score_models(rows, windows, fit, missed):
    plants = planted(rows, fit)
    primary, loss_cases, timing = real_score(rows, windows, fit, "primary")
    blocks = summarize(rows, loss_cases)
    for block, values in blocks.items():
        print(block, " ".join(f"{v:.8f}" for v in values))
    for i, loss in sorted(loss_cases.items()):
        if loss[0] < loss[1]:
            _, serial, stamp, first, second, window = rows[i]
            missed.append(("score", serial, stamp, first, second, window, "angular_lower_loss"))
    days = summarize(rows, loss_cases, by_day=True)
    print("Equal-day losses:", *[f"{x:.8f}" for x in np.mean(list(days.values()), axis=0)])
    for season, serials in (("2017-2018", {"501", "508"}), ("2019-2020", {"705"})):
        subset = {i: loss for i, loss in loss_cases.items() if rows[i][1] in serials}
        print(season, len(subset), "scored pair-windows")
    if timing:
        print("Aligned/120 s product on common support:", len(timing), "cases,",
              *[f"{x:.8f}" for x in np.mean(list(summarize(rows, timing).values()), axis=0)])
    else:
        print("Aligned/120 s product: no common support")

    main_counts = Counter(rows[i][0] for i in loss_cases)
    dominant = min(main_counts, key=lambda block: (-main_counts[block], block))
    reduced = [row for row in rows if row[0] != dominant]
    reduced_windows = {}
    for _, serial, stamp, first, second, window in reduced:
        for whale in (first, second):
            key = serial, stamp, window, whale
            reduced_windows[key] = windows[key]
    sensitivities = [real_score(reduced, reduced_windows, folds(reduced, reduced_windows),
                                f"drop {dominant}")[0]]
    for perturbation in (1, 2):
        sensitivities.append(real_score(rows, windows, folds(rows, windows, perturbation),
                                        f"range perturbation {perturbation}")[0])
    for mode in ("no_ratio", "wide", "no_echo"):
        extra_rows, extra_windows, extra_counts, _ = select(mode)
        extra_fit = folds(extra_rows, extra_windows)
        describe(extra_rows, extra_counts, *extra_fit[:2])
        real_score(extra_rows, extra_windows, extra_fit, mode)

    all_losses = np.array(list(blocks.values()))
    rng = np.random.default_rng(26122609)
    selection = rng.integers(len(blocks), size=(10000, len(blocks)))
    resampled = np.mean(all_losses[selection], axis=1)
    if np.any(resampled[:, :2] <= 0):
        raise FitError("Bootstrap has a nonpositive comparator loss")
    favorable = []
    for name, reverse in (("translation", False), ("angular", True)):
        base, test = (1, 0) if reverse else (0, 1)
        gain = (resampled[:, base] - resampled[:, test]) / resampled[:, base]
        lo, hi = np.percentile(gain, (2.5, 97.5))
        print(f"{name} improvement interval: {100 * lo:+.3f}% to {100 * hi:+.3f}%")
        if (min(plants.values()) >= 160 and improvement(primary, reverse) >= 0.05 and lo > 0
                and all(x is not None and improvement(x, reverse) > 0 for x in sensitivities)):
            favorable.append(name)
    print("Verdict:", " and ".join(favorable) if favorable else "unresolved")
    for dates, label in (
        ({"20200317"}, "17 March 2020"),
        ({"20200317", "20200503"}, "17 March and 3 May 2020"),
    ):
        retained = [row for row in rows if row[1] != "705" or row[2][:8] not in dates]
        reduced_fit = folds(retained, windows)
        _, reduced_losses, _ = real_score(retained, windows, reduced_fit, f"Post hoc: drop {label}")
        n_removed = sum(rows[i][1] == "705" and rows[i][2][:8] in dates for i in loss_cases)
        n_supported = sum(len(test) for _, test, *_ in reduced_fit[0].values())
        n_blocks = len({block for block, _ in reduced_fit[0]})
        print(n_removed, "originally scored pair-windows removed.",
              n_supported, "supported pair-windows in", n_blocks, "blocks.",
              len(reduced_losses), "pair-windows scored after deletion.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("misses", nargs="?", type=Path)
    args = parser.parse_args()
    rows, windows, counts, missed = select()
    check_pair_weights(rows)
    fit = folds(rows, windows)
    ready, failed = fit[:2]
    describe(rows, counts, ready, failed)
    for reason, indices in failed.values():
        for i in indices:
            _, serial, stamp, first, second, window = rows[i]
            missed.append(("fold", serial, stamp, first, second, window, reason))
    if len({block for block, _ in ready}) >= 8:
        score_models(rows, windows, fit, missed)
    else:
        print("Coverage gate failed; no product comparison on this panel.")
    if args.misses:
        with args.misses.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("unit", "serial", "recording", "whale_a", "whale_b", "window", "reason"))
            writer.writerows(missed)
if __name__ == "__main__":
    main()
