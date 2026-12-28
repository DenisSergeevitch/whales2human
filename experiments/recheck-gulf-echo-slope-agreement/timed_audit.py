"""Post-score audit of T-3117 bout-pair evidence from the published timed table."""

from collections import Counter
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import runpy


TIMED_SHA = "03b088b1253a004555c9731cb1e46210dc125baa7e084f205b877af3bce68f50"


def key(encounter, call, low, high):
    return encounter, call, round(float(low), 4), round(float(high), 4)


def load_timed(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != TIMED_SHA:
        raise ValueError("Unexpected timed pair table digest")
    timed = {}
    with path.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            tag = key(row["encounter"], row["call"], row["low"], row["high"])
            if tag in timed:
                raise ValueError("Duplicate timed pair key")
            timed[tag] = int(row["clicks"]), float(row["likeness"])
    return timed


def evidence(effective_clicks, likeness):
    if effective_clicks <= 3 or not math.isfinite(likeness):
        return "unresolved"
    if not -1 <= likeness <= 1:
        raise ValueError("Invalid echo likeness")
    cutoff = math.tanh(2 / math.sqrt(effective_clicks - 3))
    if likeness <= -cutoff:
        return "different_clicks"
    if likeness >= cutoff:
        return "same_clicks"
    return "unresolved"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("timed_pairs", type=Path)
    args = parser.parse_args()

    frozen = runpy.run_path(str(Path(__file__).with_name("score.py")))
    pairs, _ = frozen["load_pairs"](args.input_dir)
    records, _, _, _ = frozen["design"](pairs)
    timed = load_timed(args.timed_pairs)
    labels = {}
    rounded_border = 0
    for i, pair in enumerate(pairs):
        if (pair.training, pair.window) != ("0", "bout"):
            continue
        lookup = key(pair.encounter, pair.call, pair.predictors[0], pair.predictors[5])
        if lookup not in timed:
            raise ValueError("Frozen preeligible bout pair is absent from timed table")
        n, likeness = timed[lookup]
        labels[i] = evidence(n, likeness)
        rounded_border += evidence(n, max(-1, likeness - 0.00005)) != evidence(
            n, min(1, likeness + 0.00005)
        )
    supported = [r for r in records if labels[r[0]] == "different_clicks"]
    counts = {
        "preeligible_bouts": Counter(labels.values()),
        "scored_bouts": Counter(labels[i] for i, _, _ in records),
        "scored_bouts_with_lead": Counter(labels[i] for i, _, lead in records if lead is not None),
    }

    print(json.dumps({
        "timed_sha256": TIMED_SHA,
        "timed_table_rows": len(timed),
        "counts": {name: dict.fromkeys(("different_clicks", "same_clicks", "unresolved"), 0) | counter
                   for name, counter in counts.items()},
        "labels_sensitive_to_reported_precision": rounded_border,
        "supported_primary": frozen["summarize"](frozen["panel_rows"](pairs, supported, False)),
        "supported_paired": frozen["summarize"](frozen["panel_rows"](pairs, supported, True)),
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
