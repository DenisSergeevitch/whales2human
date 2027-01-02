"""Independently recount via stratum totals and enrichment frequency tables."""

import json
import runpy
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

SCORE = runpy.run_path(str(Path(__file__).with_name("score.py")))
SPACINGS = ("25", "80")
GROUPS = ("D", "M")


def counters(rows, spacing):
    strata = defaultdict(lambda: {"0": Counter(), "1": Counter()})
    for row in rows:
        key = row["id"][0], row["A"], row["B"]
        total = int(row[f"n{spacing}"])
        late = int(row[f"last{spacing}"])
        strata[key][row["overlap"]][late, total - late] += 1
    return strata


def weighted_total(counts, coordinate):
    return sum(value[coordinate] * frequency for value, frequency in counts.items())


def enrichment_counts(counts):
    enrichment = Counter()
    for (late, early), frequency in counts.items():
        enrichment[2 * late - early] += frequency
    return enrichment


def summarize(rows, spacing):
    totals = {group: Counter() for group in GROUPS}
    for (group, _, _), labels in counters(rows, spacing).items():
        yes = labels["1"]
        no = labels["0"]
        yes_count, no_count = sum(yes.values()), sum(no.values())
        if not yes_count or not no_count:
            continue

        stats = totals[group]
        stats["pairs"] += yes_count * no_count
        stats["matched_overlap"] += yes_count
        stats["matched_nonoverlap"] += no_count
        for term, coordinate in (("final", 0), ("earlier", 1)):
            stats[term] += no_count * weighted_total(yes, coordinate)
            stats[term] -= yes_count * weighted_total(no, coordinate)

        yes_enrichment, no_enrichment = enrichment_counts(yes), enrichment_counts(no)
        for value, frequency in yes_enrichment.items():
            stats["contrast_zero"] += frequency * no_enrichment[value]
            stats["contrast_positive"] += frequency * sum(
                count for threshold, count in no_enrichment.items() if threshold < value
            )

    result = {}
    for group, stats in totals.items():
        pairs = stats["pairs"]
        if not pairs:
            result[group] = None
            continue
        result[group] = {
            "pairs": pairs,
            "matched_overlap": stats["matched_overlap"],
            "matched_nonoverlap": stats["matched_nonoverlap"],
            "final_rate_difference": float(Fraction(stats["final"], pairs)),
            "earlier_rate_difference": float(Fraction(stats["earlier"], 2 * pairs)),
            "rate_contrast": float(Fraction(2 * stats["final"] - stats["earlier"], 2 * pairs)),
            "contrast_positive": stats["contrast_positive"],
            "contrast_zero": stats["contrast_zero"],
            "contrast_negative": pairs - stats["contrast_positive"] - stats["contrast_zero"],
        }
    return result


def totals(rows):
    cameras = {spacing: summarize(rows, spacing) for spacing in SPACINGS}
    contrasts = {}
    for spacing in SPACINGS:
        rates = [entry["rate_contrast"] for entry in cameras[spacing].values() if entry]
        contrasts[spacing] = sum(rates) / len(rates) if rates else None
    complete = all(cameras["25"].values())
    criterion = None
    if complete:
        criterion = min(
            stats[metric]
            for per_camera in cameras.values()
            for stats in per_camera.values()
            for metric in ("final_rate_difference", "rate_contrast")
        ) > 0
    return cameras, contrasts, criterion


def verify(raw_count, rows, published):
    cameras, contrasts, criterion = totals(rows)
    assert cameras == published["cameras"]
    assert contrasts == published["equal_group_rate_contrast"]
    assert criterion is published["criterion_met"]
    assert raw_count == published["raw_anchors"]
    assert len(rows) == published["eligible_anchors"]
    assert dict(Counter(row["overlap"] for row in rows)) == published["eligible_by_label"]

    yes_strata = {(row["id"][0], row["A"], row["B"]) for row in rows if row["overlap"] == "1"}
    no_strata = {(row["id"][0], row["A"], row["B"]) for row in rows if row["overlap"] == "0"}
    supported = yes_strata & no_strata
    assert sum(
        (row["id"][0], row["A"], row["B"]) not in supported for row in rows
    ) == published["unmatched_anchors"]

    deletion_contrasts = defaultdict(list)
    supported_count = lost_count = passing_count = 0
    for index, excluded in enumerate(rows):
        if excluded["overlap"] != "0" or (excluded["id"][0], excluded["A"], excluded["B"]) not in supported:
            continue
        _, dropped_contrasts, dropped_criterion = totals(rows[:index] + rows[index + 1:])
        if dropped_criterion is None:
            lost_count += 1
        else:
            supported_count += 1
            passing_count += dropped_criterion
            for spacing, contrast in dropped_contrasts.items():
                deletion_contrasts[spacing].append(contrast)
    expected_ranges = {
        spacing: [min(values), max(values)] if values else None
        for spacing in SPACINGS
        for values in [deletion_contrasts[spacing]]
    }
    assert published["leave_one_control_out"] == {
        "with_both_groups": supported_count,
        "lost_group_support": lost_count,
        "passing_deletions": passing_count,
        "supported_contrast_range": expected_ranges,
    }


if __name__ == "__main__":
    published = json.loads(Path(__file__).with_name("result.json").read_text(encoding="utf-8"))
    verify(*SCORE["load_anchors"](), published)
    print("Independent stratum recount matches all published contrasts and control deletions.")
