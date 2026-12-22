"""Independent check of the primary parts of the S19A sequence-heldout plan.

Reads the external S19A CSV, verifies its SHA-256, reconstructs the forward
pairs and primary non-overlapping sample, audits the published focal chains
and CI values, builds the M1 and M2 feature matrices for the target ICI1, fits
leave-one-date-out ridge predictions by augmented least squares
(numpy.linalg.lstsq), and prints the date-equal comparison and exact sign-flip
p value.  The frozen design is experiments/sequence-heldout-plan.md.

Run with:
    python -I experiments/sequence_heldout_check.py path/to/roles.csv
"""
import argparse
import ast
import csv
import hashlib
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import product
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WINDOW_SECONDS = 7.0
ACTIVITY_SECONDS = 10.0
MAX_LAG = 9
MAX_PUBLISHED_CHAIN = 10
RIDGE_PENALTY = 1.0
CI_TOLERANCE = 1e-4

M1_COLUMNS = (
    ["focal_duration", "focal_nclicks", "focal_ici1", "focal_ici2",
     "focal_prev_gap", "focal_past_count"]
    + [f"recipient_{field}_lag{lag}"
       for lag in range(1, MAX_LAG + 1)
       for field in ("duration", "ici1", "ici2")]
    + ["recipient_chain_count", "recipient_last_pause",
       "recipient_prev_response_delay", "recipient_activity10",
       "focal_activity10"]
)
M2_ADDED = [
    f"past_focal_{field}_lag{lag}"
    for lag in range(1, MAX_LAG + 1)
    for field in ("duration", "ici1", "ici2", "gap")
]
M2_COLUMNS = M1_COLUMNS + M2_ADDED


def as_float(value):
    if value is None:
        return math.nan
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return math.nan
    try:
        return float(text)
    except ValueError:
        return math.nan


def as_int(value):
    number = as_float(value)
    if math.isnan(number):
        return None
    return int(round(number))


def as_indices(value):
    if value is None:
        return []
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return []
    parsed = ast.literal_eval(text)
    if not isinstance(parsed, list):
        raise ValueError(f"past_codas is not a list: {value!r}")
    return [int(item) for item in parsed]


def recording_date(tag, date_text):
    """Year from Date, day of year from the numeric part of Tag."""
    year_match = re.search(r"(\d{4})\s*$", str(date_text))
    day_match = re.search(r"\d+", str(tag))
    if year_match is None or day_match is None:
        raise ValueError(f"Cannot derive date from tag={tag!r}, Date={date_text!r}")
    year = int(year_match.group(1))
    day_of_year = int(day_match.group(0))
    return date(year, 1, 1) + timedelta(days=day_of_year - 1)


class CodaRow:
    __slots__ = (
        "index", "tag", "start", "duration", "end", "nclicks", "ici1",
        "ici2", "ci", "focal", "whale", "date", "date_text",
        "pair_category", "pair_indices", "past_codas",
    )

    def __init__(self, index, raw):
        self.index = index
        self.tag = (raw.get("Tag") or "").strip()
        self.start = as_float(raw.get("TsTo"))
        self.duration = as_float(raw.get("Duration"))
        self.end = self.start + self.duration
        self.nclicks = as_int(raw.get("nClicks"))
        self.ici1 = as_float(raw.get("ICI1"))
        self.ici2 = as_float(raw.get("ICI2"))
        self.ci = as_float(raw.get("CI"))
        self.focal = as_float(raw.get("Focal"))
        self.whale = as_int(raw.get("Whale"))
        self.date_text = raw.get("Date") or ""
        self.date = recording_date(self.tag, self.date_text)
        self.pair_category = (raw.get("pair_category") or "").strip() or None
        self.pair_indices = {}
        for category in ("overlap_pair", "non_overlap_pair"):
            target_index = as_int(raw.get(category))
            if target_index is not None:
                self.pair_indices[category] = target_index
        self.past_codas = as_indices(raw.get("past_codas"))


def load_rows(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            f"unexpected SHA-256 for {path}: {digest} "
            f"(expected {EXPECTED_SHA256})"
        )
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        rows = [CodaRow(index, raw) for index, raw in enumerate(reader)]
    return rows


def check_english_dates(rows):
    checked = 0
    mismatched = 0
    for row in rows:
        match = re.fullmatch(
            r"(\d{1,2})-(\d{1,2})-(\d{4})", row.date_text.strip()
        )
        if match is None:
            continue
        checked += 1
        stated = date(
            int(match.group(3)), int(match.group(2)), int(match.group(1))
        )
        if stated != row.date:
            mismatched += 1
    return checked, mismatched


def make_groups(rows):
    focal_by_tag = defaultdict(list)
    whale_by_tag = defaultdict(list)
    for row in rows:
        if row.focal == 1.0:
            focal_by_tag[row.tag].append(row)
        if row.whale is not None:
            whale_by_tag[(row.tag, row.whale)].append(row)
    for group in focal_by_tag.values():
        group.sort(key=lambda item: (item.start, item.index))
    for group in whale_by_tag.values():
        group.sort(key=lambda item: (item.start, item.index))
    return focal_by_tag, whale_by_tag


def forward_pairs(rows):
    pairs = []
    raw_count = 0
    invalid_indices = 0
    for row in rows:
        if row.focal != 1.0:
            continue
        if row.pair_category not in ("overlap_pair", "non_overlap_pair"):
            continue
        raw_count += 1
        target_index = row.pair_indices.get(row.pair_category)
        if target_index is None or not 0 <= target_index < len(rows):
            invalid_indices += 1
            continue
        pairs.append((row, rows[target_index], target_index))
    return pairs, raw_count, invalid_indices


def pair_problems(row, target, target_index):
    """Eligibility problems for a forward pair, using the plan's criteria."""
    problems = []
    if target_index != row.index + 1:
        problems.append("target_not_next_row")
    if target.tag != row.tag:
        problems.append("target_tag_mismatch")
    if target.focal != 0.0:
        problems.append("target_not_nonfocal")
    if target.date != row.date:
        problems.append("target_date_mismatch")
    if row.nclicks is None or target.nclicks is None:
        problems.append("nClicks_missing")
    elif row.nclicks < 3 or target.nclicks < 3:
        problems.append("fewer_than_3_clicks")
    for label, value in (
        ("focal_Duration", row.duration),
        ("focal_ICI1", row.ici1),
        ("focal_ICI2", row.ici2),
        ("target_Duration", target.duration),
        ("target_ICI1", target.ici1),
        ("target_ICI2", target.ici2),
    ):
        if not math.isfinite(value) or value <= 0:
            problems.append(label)
    return problems


def audit_focal_chains(rows, focal_by_tag):
    """Compare published focal past_codas with the 7 s same-focal chain."""
    checked = 0
    mismatched = 0
    for group in focal_by_tag.values():
        for position, row in enumerate(group):
            if row.focal != 1.0:
                continue
            checked += 1
            chain = []
            anchor_start = row.start
            k = position - 1
            while k >= 0:
                previous = group[k]
                if anchor_start - previous.start > WINDOW_SECONDS:
                    break
                chain.append(previous.index)
                anchor_start = previous.start
                if len(chain) == MAX_PUBLISHED_CHAIN:
                    break
                k -= 1
            if chain != row.past_codas:
                mismatched += 1
    return checked, mismatched


def audit_focal_ci(focal_by_tag):
    """Compare published focal CI with the gap to the next focal coda."""
    checked = 0
    mismatched = 0
    maximum_difference = 0.0
    for group in focal_by_tag.values():
        for position, row in enumerate(group):
            if row.focal != 1.0 or not math.isfinite(row.ci):
                continue
            checked += 1
            if position + 1 >= len(group):
                mismatched += 1
                continue
            following = group[position + 1]
            gap = following.start - row.end
            if not math.isfinite(gap):
                mismatched += 1
                continue
            difference = abs(row.ci - gap)
            if difference > maximum_difference:
                maximum_difference = difference
            if difference > CI_TOLERANCE:
                mismatched += 1
    return checked, mismatched, maximum_difference


def previous_response_delays(pairs):
    by_recipient = defaultdict(list)
    for focal, target, target_index in pairs:
        if target.whale is None:
            continue
        delay = target.start - focal.end
        by_recipient[(focal.tag, target.whale)].append((target_index, delay))
    for entries in by_recipient.values():
        entries.sort(key=lambda item: item[0])
    return by_recipient


def build_exchange(pair, rows, focal_by_tag, whale_by_tag, prior_responses):
    focal, target, target_index = pair
    prediction_time = focal.end
    features = {}

    features["focal_duration"] = focal.duration
    features["focal_nclicks"] = focal.nclicks
    features["focal_ici1"] = focal.ici1
    features["focal_ici2"] = focal.ici2

    focal_group = focal_by_tag[focal.tag]
    earlier_focal = [row for row in focal_group if row.start < focal.start]
    if earlier_focal:
        previous = max(earlier_focal, key=lambda row: (row.start, row.index))
        features["focal_prev_gap"] = focal.start - previous.end
    else:
        features["focal_prev_gap"] = math.nan
    features["focal_past_count"] = float(len(focal.past_codas))

    recipient_rows = whale_by_tag.get((focal.tag, target.whale), [])
    completed_recipient = [
        row for row in recipient_rows if row.end <= prediction_time
    ]
    recipient_chain = []
    anchor_start = None
    for row in reversed(completed_recipient):
        if anchor_start is not None and anchor_start - row.start > WINDOW_SECONDS:
            break
        recipient_chain.append(row)
        anchor_start = row.start
        if len(recipient_chain) == MAX_LAG:
            break

    for lag in range(1, MAX_LAG + 1):
        source = recipient_chain[lag - 1] if lag <= len(recipient_chain) else None
        features[f"recipient_duration_lag{lag}"] = (
            source.duration if source is not None else math.nan
        )
        features[f"recipient_ici1_lag{lag}"] = (
            source.ici1 if source is not None else math.nan
        )
        features[f"recipient_ici2_lag{lag}"] = (
            source.ici2 if source is not None else math.nan
        )
    features["recipient_chain_count"] = float(len(recipient_chain))
    if len(completed_recipient) >= 2:
        features["recipient_last_pause"] = (
            completed_recipient[-1].start - completed_recipient[-2].end
        )
    else:
        features["recipient_last_pause"] = math.nan

    earlier_responses = [
        delay for previous_target_index, delay in prior_responses.get(
            (focal.tag, target.whale), []
        )
        if previous_target_index < focal.index
    ]
    features["recipient_prev_response_delay"] = (
        earlier_responses[-1] if earlier_responses else math.nan
    )
    features["recipient_activity10"] = float(sum(
        1 for row in recipient_rows
        if prediction_time - ACTIVITY_SECONDS < row.start <= prediction_time
    ))
    features["focal_activity10"] = float(sum(
        1 for row in focal_group
        if prediction_time - ACTIVITY_SECONDS < row.start <= prediction_time
    ))

    for lag in range(1, MAX_LAG + 1):
        source = None
        if lag <= len(focal.past_codas):
            source_index = focal.past_codas[lag - 1]
            if 0 <= source_index < len(rows):
                source = rows[source_index]
        features[f"past_focal_duration_lag{lag}"] = (
            source.duration if source is not None else math.nan
        )
        features[f"past_focal_ici1_lag{lag}"] = (
            source.ici1 if source is not None else math.nan
        )
        features[f"past_focal_ici2_lag{lag}"] = (
            source.ici2 if source is not None else math.nan
        )
        features[f"past_focal_gap_lag{lag}"] = (
            source.ci if source is not None else math.nan
        )

    return {
        "date": focal.date,
        "target": target.ici1,
        "M1": np.array([features[name] for name in M1_COLUMNS], dtype=float),
        "M2": np.array(
            [features[name] for name in M1_COLUMNS]
            + [features[name] for name in M2_ADDED],
            dtype=float,
        ),
    }


def ridge_predict_augmented(train_x, train_y, test_x, penalty=RIDGE_PENALTY):
    """Ridge with an unpenalised intercept, solved by augmented lstsq."""
    train_x = np.asarray(train_x, dtype=float)
    test_x = np.asarray(test_x, dtype=float)
    train_y = np.asarray(train_y, dtype=float)

    kept_columns = []
    filled_columns = []
    for column_index in range(train_x.shape[1]):
        column = train_x[:, column_index]
        if np.all(np.isnan(column)):
            continue
        training_mean = float(np.nanmean(column))
        filled = np.where(np.isnan(column), training_mean, column)
        if float(np.std(filled)) == 0.0:
            continue
        kept_columns.append(column_index)
        filled_columns.append(filled)

    if not kept_columns:
        return np.full(test_x.shape[0], float(train_y.mean()))

    train_filled = np.column_stack(filled_columns)
    means = train_filled.mean(axis=0)
    scales = train_filled.std(axis=0)
    train_standardized = (train_filled - means) / scales
    test_selected = test_x[:, kept_columns]
    test_filled = np.where(np.isnan(test_selected), means, test_selected)
    test_standardized = (test_filled - means) / scales

    n_train = train_standardized.shape[0]
    n_features = train_standardized.shape[1]
    design_train = np.column_stack(
        (np.ones(n_train), train_standardized)
    )
    penalty_block = np.zeros((n_features, n_features + 1))
    penalty_block[:, 1:] = math.sqrt(penalty) * np.eye(n_features)
    augmented_design = np.vstack((design_train, penalty_block))
    augmented_response = np.concatenate((train_y, np.zeros(n_features)))
    coefficients, *_ = np.linalg.lstsq(
        augmented_design, augmented_response, rcond=None
    )
    design_test = np.column_stack(
        (np.ones(test_standardized.shape[0]), test_standardized)
    )
    return design_test @ coefficients


def leave_one_date_out(exchanges, model_name):
    dates = np.array([item["date"] for item in exchanges], dtype=object)
    outcomes = np.array([item["target"] for item in exchanges], dtype=float)
    matrix = np.vstack([item[model_name] for item in exchanges])
    predictions = np.empty(len(exchanges), dtype=float)
    for held_out_date in sorted(set(dates)):
        test_mask = dates == held_out_date
        train_mask = ~test_mask
        predictions[test_mask] = ridge_predict_augmented(
            matrix[train_mask], outcomes[train_mask], matrix[test_mask]
        )
    return outcomes, predictions, dates


def date_errors(outcomes, predictions, dates):
    mae = {}
    mse = {}
    for day in sorted(set(dates)):
        mask = dates == day
        residuals = outcomes[mask] - predictions[mask]
        mae[day] = float(np.mean(np.abs(residuals)))
        mse[day] = float(np.mean(residuals * residuals))
    return mae, mse


def exact_sign_flip_p(differences):
    differences = np.asarray(differences, dtype=float)
    observed = abs(float(differences.mean()))
    extreme = 0
    total = 0
    for signs in product((1.0, -1.0), repeat=len(differences)):
        total += 1
        flipped_mean = float(np.mean(np.asarray(signs) * differences))
        if abs(flipped_mean) >= observed - 1e-15:
            extreme += 1
    return extreme, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="S19A retagged CSV")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    rows = load_rows(args.source)
    focal_by_tag, whale_by_tag = make_groups(rows)

    date_checked, date_mismatched = check_english_dates(rows)
    pairs, raw_forward_count, invalid_pair_indices = forward_pairs(rows)
    non_overlap_count = sum(
        1 for focal, target, target_index in pairs
        if focal.pair_category == "non_overlap_pair"
    )
    adjacent_mismatches = sum(
        1 for focal, target, target_index in pairs
        if target_index != focal.index + 1
    )
    target_identity_mismatches = sum(
        1 for focal, target, target_index in pairs
        if (target.tag != focal.tag or target.focal != 0.0
            or target.date != focal.date)
    )

    eligible_all = []
    primary_pairs = []
    primary_reasons = Counter()
    for pair in pairs:
        focal, target, target_index = pair
        problems = pair_problems(focal, target, target_index)
        if not problems:
            eligible_all.append(pair)
        if focal.pair_category == "non_overlap_pair":
            if problems:
                primary_reasons.update(problems)
            else:
                primary_pairs.append(pair)

    primary_counts = Counter(
        focal.date for focal, target, target_index in primary_pairs
    )
    primary_tags = Counter(
        focal.tag for focal, target, target_index in primary_pairs
    )

    chain_checked, chain_mismatched = audit_focal_chains(rows, focal_by_tag)
    ci_checked, ci_mismatched, ci_max_difference = audit_focal_ci(focal_by_tag)

    prior_responses = previous_response_delays(pairs)
    exchanges = [
        build_exchange(
            pair, rows, focal_by_tag, whale_by_tag, prior_responses
        )
        for pair in primary_pairs
    ]

    outcomes_m1, predictions_m1, dates = leave_one_date_out(exchanges, "M1")
    outcomes_m2, predictions_m2, _ = leave_one_date_out(exchanges, "M2")
    mae_m1, mse_m1 = date_errors(outcomes_m1, predictions_m1, dates)
    mae_m2, mse_m2 = date_errors(outcomes_m2, predictions_m2, dates)
    ordered_dates = sorted(mae_m1)
    date_equal_mae_m1 = float(np.mean([mae_m1[day] for day in ordered_dates]))
    date_equal_mse_m1 = float(np.mean([mse_m1[day] for day in ordered_dates]))
    date_equal_mae_m2 = float(np.mean([mae_m2[day] for day in ordered_dates]))
    date_equal_mse_m2 = float(np.mean([mse_m2[day] for day in ordered_dates]))
    differences = np.array(
        [mae_m2[day] - mae_m1[day] for day in ordered_dates], dtype=float
    )
    mean_difference = float(differences.mean())
    improved_dates = int(np.sum(differences < 0.0))
    extreme, total = exact_sign_flip_p(differences)

    reason_text = ",".join(
        f"{name}:{count}" for name, count in sorted(primary_reasons.items())
    ) or "none"
    counts_text = ",".join(
        f"{day.isoformat()}:{primary_counts[day]}"
        for day in sorted(primary_counts)
    )
    tags_text = ",".join(
        f"{tag}:{primary_tags[tag]}" for tag in sorted(primary_tags)
    )

    print("SHA-256 OK")
    print(
        f"rows={len(rows)} tags={len(set(row.tag for row in rows))} "
        f"dates={len(set(row.date for row in rows))}"
    )
    print(
        f"english_date_checks={date_checked} mismatches={date_mismatched} "
        f"derived_dates={len(set(row.date for row in rows))}"
    )
    print(
        f"forward_pairs={len(pairs)} non_overlap={non_overlap_count} "
        f"raw_forward={raw_forward_count} "
        f"invalid_pair_indices={invalid_pair_indices}"
    )
    print(
        f"pair_adjacency_mismatches={adjacent_mismatches} "
        f"target_identity_mismatches={target_identity_mismatches}"
    )
    print(
        f"eligible_forward={len(eligible_all)} "
        f"eligible_primary={len(primary_pairs)}"
    )
    print(f"primary_exclusion_reasons={reason_text}")
    print(
        f"focal_rows={sum(1 for row in rows if row.focal == 1.0)} "
        f"past_chain_checked={chain_checked} "
        f"past_chain_mismatches={chain_mismatched}"
    )
    print(
        f"ci_checked={ci_checked} ci_mismatches={ci_mismatched} "
        f"ci_max_abs_diff={ci_max_difference:.8g}"
    )
    print(f"primary_dates={len(primary_counts)}")
    print(f"primary_counts_by_date={counts_text}")
    print(f"primary_tags={tags_text}")
    print(
        f"M1 date_MAE={date_equal_mae_m1:.8f} "
        f"date_MSE={date_equal_mse_m1:.8f}"
    )
    print(
        f"M2 date_MAE={date_equal_mae_m2:.8f} "
        f"date_MSE={date_equal_mse_m2:.8f}"
    )
    print(
        f"M2-M1 date_MAE={mean_difference:+.8f} "
        f"wins={improved_dates}/{len(ordered_dates)} "
        f"signflip_p={extreme / total:.8f} ({extreme}/{total})"
    )


if __name__ == "__main__":
    main()
