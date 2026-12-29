"""Post hoc shrinkage of the frozen S03 date corrections."""

import argparse
from collections import Counter
import json
from pathlib import Path
import random

import numpy as np

from score import Comparison, load, mean_interval


SHARES = np.arange(21) / 20
SHUFFLES = 499


class Panel:
    """Fixed donor and target rows with a specified set of rate-training dates."""

    def __init__(self, model, row_class, date_sizes, date_index, held_out=None):
        pairs = [(day, other, same, foreign, targets)
                 for day in model.used_days if day != held_out
                 for other, same, foreign, targets in model.pairs[day] if other != held_out]
        self.target_days = [day for day in model.used_days if day != held_out]
        self.exclude_target = np.array([date_index[day] for day, *_ in pairs])
        self.exclude_foreign = np.array([date_index[other] for _, other, *_ in pairs])
        self.exclude_outer = date_index[held_out] if held_out is not None else None
        self.targets = np.array([i for *_, targets in pairs for i in targets])
        self.donors = np.array([[same, foreign] for _, _, same, foreign, _ in pairs])
        self.target_pair = np.repeat(np.arange(len(pairs)), [len(pair[-1]) for pair in pairs])
        self.target_class = row_class[self.targets]
        self.donor_class = row_class[self.donors]
        self.sizes = self.training_counts(date_sizes)
        pair_counts = Counter(day for day, *_ in pairs)
        self.weights = np.repeat(
            [1 / (pair_counts[day] * len(targets)) for day, _, _, _, targets in pairs],
            [len(pair[-1]) for pair in pairs],
        )
        date_breaks = np.cumsum([sum(len(targets) for other, _, _, targets in model.pairs[day]
                                    if other != held_out) for day in self.target_days])
        self.date_starts = np.r_[0, date_breaks[:-1]]

    def training_counts(self, counts):
        included = counts.sum(axis=0) - counts[self.exclude_target] - counts[self.exclude_foreign]
        if self.exclude_outer is not None:
            included -= counts[self.exclude_outer]
        return included

    def features(self, labels, date_positives):
        positives = self.training_counts(date_positives)
        pooled = (positives.sum(axis=1) + 1) / (self.sizes.sum(axis=1) + 2)
        rates = np.where(self.sizes >= 10, (positives + 1) / (self.sizes + 2), pooled[:, None])
        donor_rates = rates[np.arange(len(rates))[:, None, None], self.donor_class]
        shift = (labels[self.donors] - donor_rates).mean(axis=2)[self.target_pair]
        q = rates[self.target_pair, self.target_class]
        return q, shift, labels[self.targets]

    def candidate_losses(self, labels, date_positives):
        q, shift, y = self.features(labels, date_positives)
        for donor in range(2):
            predictions = np.clip(q[:, None] + shift[:, donor, None] * SHARES, 0, 1)
            errors = (predictions - y[:, None]) ** 2
            yield np.einsum("ij,i->j", errors, self.weights) / len(self.target_days)

    def date_losses(self, labels, date_positives, shares):
        q, shift, y = self.features(labels, date_positives)
        ends = np.r_[self.date_starts[1:], len(q)]
        per_target_share = np.repeat(shares, ends - self.date_starts, axis=0)
        adjusted = np.clip(q[:, None] + shift * per_target_share, 0, 1)
        errors = (np.column_stack([q, adjusted]) - y[:, None]) ** 2
        return np.add.reduceat(errors * self.weights[:, None], self.date_starts, axis=0)


def evaluate(panel, tuning, labels, row_index, dimensions):
    positives = np.bincount(row_index, weights=labels, minlength=np.prod(dimensions))
    counts = positives.reshape(dimensions).astype(int)
    choices = np.array([
        [SHARES[np.argmin(loss)] for loss in fold.candidate_losses(labels, counts)]
        for fold in tuning
    ])
    return choices, panel.date_losses(labels, counts, choices)


def run(source):
    _, rows, _ = load(source)
    model = Comparison(rows)
    date_index = {day: i for i, day in enumerate(model.days)}
    class_index = {category: i for i, category in enumerate(model.classes)}
    dimensions = (len(date_index), len(class_index))
    row_class = np.array([class_index[category] for _, _, category, _ in rows])
    row_index = np.ravel_multi_index(([date_index[day] for day, *_ in rows], row_class), dimensions)
    date_sizes = np.bincount(row_index, minlength=np.prod(dimensions)).reshape(dimensions)
    panel = Panel(model, row_class, date_sizes, date_index)
    tuning = [Panel(model, row_class, date_sizes, date_index, day) for day in panel.target_days]
    labels = np.array([label for *_, label in rows])
    choices, losses = evaluate(panel, tuning, labels, row_index, dimensions)
    gains = losses[:, :1] - losses[:, 1:]
    observed = gains.mean(axis=0)
    rng = random.Random(74601)
    tail = 0
    for _ in range(SHUFFLES):
        shuffled = labels.copy()
        for _, indices in sorted(model.classes.items()):
            group = list(labels[indices])
            rng.shuffle(group)
            shuffled[indices] = group
        _, null_losses = evaluate(panel, tuning, shuffled, row_index, dimensions)
        tail += (null_losses[:, 0] - null_losses[:, 1]).mean() >= observed[0]
    return {
        "analysis": "post hoc: shrinkage shares learned without the target date",
        "dates": len(panel.target_days),
        "unique_targets": len(set(panel.targets)),
        "appearances": len(panel.targets),
        "timing_loss": float(losses[:, 0].mean()),
        "same_date": {
            "loss": float(losses[:, 1].mean()), "gain": float(observed[0]),
            "interval": mean_interval(gains[:, 0].tolist(), 74602),
            "dates_improved": int((gains[:, 0] > 0).sum()),
            "shares": dict(sorted(Counter(choices[:, 0]).items())),
            "permutation_draws": SHUFFLES, "permutation_tail": int(tail),
            "permutation_p_value": (int(tail) + 1) / (SHUFFLES + 1),
        },
        "foreign_date": {
            "loss": float(losses[:, 2].mean()), "gain": float(observed[1]),
            "dates_improved": int((gains[:, 1] > 0).sum()),
            "shares": dict(sorted(Counter(choices[:, 1]).items())),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.source), indent=2))
