"""Compare the final second with the preceding two seconds on fixed matched pairs."""

import csv
import hashlib
import io
import json
import subprocess
from collections import defaultdict
from fractions import Fraction
from itertools import product

COMMIT = "5be377c45d0599daf8bc54cd611a02b191f9782a"
INPUT_PATH = "experiments/turn-window/anchors.csv"
SHA256 = "1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"
GROUPS = ("D", "M")
SPACINGS = ("25", "80")


def load_anchors():
    raw = subprocess.check_output(["git", "show", f"{COMMIT}:{INPUT_PATH}"])
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected anchor table digest")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Repeated anchor ID")
    eligible = []
    for row in rows:
        if row["id"][:1] not in GROUPS or any(
            row[key] not in ("0", "1") for key in ("A", "B", "overlap")
        ):
            continue
        for spacing in SPACINGS:
            total, final = int(row[f"n{spacing}"]), int(row[f"last{spacing}"])
            if not 0 <= final <= total:
                raise ValueError(f"Invalid peak counts at {row['id']}")
        eligible.append(row)
    return len(rows), eligible


def match(rows):
    strata = defaultdict(lambda: {"0": [], "1": []})
    for row in rows:
        strata[row["id"][0], row["A"], row["B"]][row["overlap"]].append(row)

    matches = {group: [] for group in GROUPS}
    for (group, _, _), labels in strata.items():
        matches[group].extend(product(labels["1"], labels["0"]))
    return matches


def summarize_pairs(pairs, spacing):
    if not pairs:
        return None

    final_differences = [
        int(overlap[f"last{spacing}"]) - int(control[f"last{spacing}"])
        for overlap, control in pairs
    ]
    total_differences = [
        int(overlap[f"n{spacing}"]) - int(control[f"n{spacing}"])
        for overlap, control in pairs
    ]
    contrast_numerators = [
        3 * final - total
        for final, total in zip(final_differences, total_differences)
    ]
    denominator = len(pairs)
    return {
        "pairs": denominator,
        "matched_overlap": len({overlap["id"] for overlap, _ in pairs}),
        "matched_nonoverlap": len({control["id"] for _, control in pairs}),
        "final_rate_difference": float(Fraction(sum(final_differences), denominator)),
        "earlier_rate_difference": float(
            Fraction(sum(total_differences) - sum(final_differences), 2 * denominator)
        ),
        "rate_contrast": float(Fraction(sum(contrast_numerators), 2 * denominator)),
        "contrast_positive": sum(value > 0 for value in contrast_numerators),
        "contrast_zero": contrast_numerators.count(0),
        "contrast_negative": sum(value < 0 for value in contrast_numerators),
    }


def summarize(matches):
    cameras = {
        spacing: {group: summarize_pairs(matches[group], spacing) for group in GROUPS}
        for spacing in SPACINGS
    }
    equal_group_contrast = {}
    for spacing, per_camera in cameras.items():
        supported = [stats["rate_contrast"] for stats in per_camera.values() if stats]
        equal_group_contrast[spacing] = sum(supported) / len(supported) if supported else None
    if any(stats is None for stats in cameras["25"].values()):
        criterion = None
    else:
        criterion = all(
            stats["final_rate_difference"] > 0 and stats["rate_contrast"] > 0
            for per_camera in cameras.values()
            for stats in per_camera.values()
        )
    return {
        "cameras": cameras,
        "equal_group_rate_contrast": equal_group_contrast,
        "criterion_met": criterion,
    }


def evaluate(raw_count, rows):
    matches = match(rows)
    observed = summarize(matches)
    deletions = []
    lost_support = 0
    for group, pairs in matches.items():
        for control_id in sorted({control["id"] for _, control in pairs}):
            retained = dict(matches)
            retained[group] = [
                (overlap, control) for overlap, control in pairs if control["id"] != control_id
            ]
            deleted = summarize(retained)
            if deleted["criterion_met"] is None:
                lost_support += 1
            else:
                deletions.append(deleted)

    observed["leave_one_control_out"] = {
        "with_both_groups": len(deletions),
        "lost_group_support": lost_support,
        "passing_deletions": sum(deleted["criterion_met"] for deleted in deletions),
        "supported_contrast_range": {
            spacing: [min(values), max(values)] if values else None
            for spacing in SPACINGS
            for values in [
                [deleted["equal_group_rate_contrast"][spacing] for deleted in deletions]
            ]
        },
    }
    observed["raw_anchors"] = raw_count
    observed["eligible_anchors"] = len(rows)
    observed["eligible_by_label"] = {
        label: sum(row["overlap"] == label for row in rows) for label in ("0", "1")
    }
    observed["unmatched_anchors"] = len(rows) - len(
        {row["id"] for pairs in matches.values() for pair in pairs for row in pair}
    )
    return observed


if __name__ == "__main__":
    print(json.dumps(evaluate(*load_anchors()), indent=2, sort_keys=True))
