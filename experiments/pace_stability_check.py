"""Rebuild the #349 comparisons from #242's independent BFGS implementation."""
import csv
from decimal import Decimal
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mark_recount import DEV, decisions, fit

DATES = dict(zip(DEV, ("20140416", "20140424", "20140429", "20150302",
                       "20150319", "20150326", "20150331"), strict=True))
# File seconds from dive.py. That protocol flags sw090b, not sw090a.
FLAGS = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
         "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}


def closing_time(row, k):
    return Decimal(row["TsTo"]) + sum(Decimal(row[f"ICI{i}"]) for i in range(1, k))


def score(label, sample, train=None, daily=None):
    # Training pools always exclude the entire tag day under evaluation.
    if train is None:
        train = sample
    date_losses = []
    for tag, date in DATES.items():
        test = [c for t, c in sample if t == tag]
        if not test:
            print("Missing date", label, date, file=sys.stderr)
            continue
        model = fit([c for t, c in train if t != tag])
        errors = []
        for case in test:
            _, base, phase, pace, _, reverse = model(case)
            errors.append([(p - case.y)**2 for p in (base, pace, reverse, phase)])
        date_losses.append(tuple(map(fmean, zip(*errors))))
        if daily is not None:
            daily.append(("day:" + date, len(test), sum(c.y for c in test), date_losses[-1]))
    emit(label, len(sample), sum(c.y for _, c in sample), map(fmean, zip(*date_losses)))


def emit(label, n, yes, losses):
    print(label, n, yes, *(f"{value:.12f}" for value in losses))


def main(root):
    # decisions() verifies all 29 source files. Only S01 contributes below.
    full = [(tag, c) for tag, c in decisions(root) if tag in DEV]
    if len(full) != 296 or sum(c.y for _, c in full) != 141:
        raise ValueError("Unexpected #242 sample")
    with (root / "S01/sperm-whale-dialogues.csv").open(encoding="utf8", newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))

    def screen(margin):
        kept = []
        for tag, case in full:
            excerpt, line, k, _, _ = case.key
            right = closing_time(rows[line], k)
            if tag in FLAGS and right >= FLAGS[tag] - margin:
                print("Excluded", margin, excerpt, line, k, right, file=sys.stderr)
            else:
                kept.append((tag, case))
        return kept

    print("No flag", sorted(set(DEV) - FLAGS.keys()), file=sys.stderr)
    selected = screen(30)
    print("scenario n yes history pace reverse phase")
    score("original", full)
    score("fixed", selected, train=full)
    per_date = []
    score("refit", selected, daily=per_date)
    score("zero", screen(0))
    for row in per_date:
        emit(*row)
    for rec in sorted({c.key[0] for _, c in selected}):
        score("omit:" + rec, [(t, c) for t, c in selected if c.key[0] != rec])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
