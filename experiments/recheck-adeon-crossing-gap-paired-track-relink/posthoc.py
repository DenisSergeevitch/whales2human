"""Post hoc group uncertainty for the registered ICI-only diagnostic."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from random import Random
from statistics import mean


def summarize(cases):
    groups = defaultdict(list)
    counts = Counter()
    for case in cases:
        for truth, scene in case["planted"].items():
            value = scene["ici_only"]
            counts["tie" if value is None else "correct" if value == int(truth) else "wrong"] += 1
            groups[tuple(case["group"])].append(0.5 if value is None else float(value == int(truth)))
    values = [mean(groups[key]) for key in sorted(groups)]
    rng = Random(841227)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10_000))
    largest = min(groups, key=lambda key: (-len(groups[key]), key))
    overturned = [c for c in cases if abs(c["planted"]["1"]["ici_margin"]) > math.log(1.10)]
    return {"post_hoc": True, "spacing_can_overturn": len(overturned),
            "both_correct_when_overturned": sum(all(v["ici"] == int(t) for t, v in c["planted"].items()) for c in overturned),
            "groups": len(values), "counts": dict(counts),
            "equal_group_accuracy": mean(values), "bootstrap_95": [draws[249], draws[9749]],
            "without_largest": mean(mean(v) for k, v in groups.items() if k != largest)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8"))["5"]
    print(json.dumps(summarize(cases), indent=2))


if __name__ == "__main__":
    main()
