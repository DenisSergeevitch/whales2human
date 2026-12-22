"""T-555. Swap only the count, never the context, for a later-buzz control."""
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buzz_peaks as bp


def bracket(records, day, details):
    stop = bp.seconds(bp.OFF[day])
    counts = Counter()
    pairs = []
    for c in bp.select(records, day, details=details):
        b = c.b
        after = min((a for a in records[day] if a.tag != b.tag and
                     30 <= round(a.start - b.end, 6) <= 600),
                    key=lambda a: (a.start, a.key), default=None)
        if round(b.start - c.p.end, 6) < 30:
            reason = "history_buffer"
        elif b.end > stop:
            reason = "target_cutoff"
        elif after is None:
            reason = "no_later"
        elif after.end > stop:
            reason = "later_cutoff"
        elif not after.included or not after.valid():
            reason = "later_quality"
        else:
            pairs.append((c, after))
            reason = "paired"
        counts[reason] += 1
        if details and reason != "paired":
            print("exclude", b.key, reason)
    print(day, dict(counts))
    return pairs


def similar(c, a):
    def close(x, y):
        return max(x, y) <= 2 * min(x, y)
    return (close(round(c.b.start - c.a.end, 6), round(a.start - c.b.end, 6))
            and close(c.a.duration, a.duration))


def evaluate(pairs, models, details):
    if not pairs:
        print("no bracketed cases")
        return
    cases = [c for c, a in pairs]
    controls = [replace(c, a=replace(c.a, peaks=a.peaks)) for c, a in pairs]
    loss = np.column_stack((bp.predict(cases, models), bp.predict(controls, models)[:, -1]))
    if details:
        print("B P earlier later counts repeat history context earlier later (squared errors)")
        for (c, a), row in zip(pairs, loss):
            print("row", c.b.key, c.p.key, c.a.key, a.key, c.a.peaks, a.peaks, *row)

    def score(label, keep):
        idx = [i for i, pair in enumerate(pairs) if keep(*pair)]
        if not idx:
            print(label, "empty")
            return
        subset = [cases[i] for i in idx]
        mse = bp.weights(subset) @ loss[idx]
        benefit = (mse[[2, 4]] - mse[3]) / mse[2] * 100
        if label:
            delta = loss[idx, 4] - loss[idx, 3]
            print(label, len(idx), len({c.a.key for c in subset}),
                  len({pairs[i][1].key for i in idx}),
                  *(f"{v:.9f}" for v in mse), *(f"{v:.4f}%" for v in benefit),
                  sum(delta > 0), sum(delta == 0), sum(delta < 0))
        return benefit

    print("group N earlier_ids later_ids repeat history context earlier later",
          "gain_over_context gain_over_later wins ties losses")
    score("all", lambda c, a: True)
    score("similar", similar)
    score("identical", lambda c, a: c.a.peaks == a.peaks)
    score("different", lambda c, a: c.a.peaks != a.peaks)
    for tag in sorted({c.b.tag for c in cases}):
        score(tag, lambda c, a: c.b.tag == tag)
    keys = sorted({b.key for c, a in pairs for b in (c.a, a)})
    drops = [score(None, lambda c, a: k not in (c.a.key, a.key)) for k in keys]
    if all(v is not None for v in drops):
        print("delete one A", len(keys), np.min(drops, axis=0), np.max(drops, axis=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    records = bp.read(args.archive, True)
    training = bp.select(records, bp.TRAIN, details=args.rows)
    models = [bp.fit(training, n) for n in (10, 20, 21)]
    both = []
    for day in (bp.JUL1, bp.JUL5):
        pairs = bracket(records, day, args.rows)
        evaluate(pairs, models, args.rows)
        both.extend(pairs)
    if both:
        print("pooled")
        evaluate(both, models, False)


if __name__ == "__main__":
    main()
