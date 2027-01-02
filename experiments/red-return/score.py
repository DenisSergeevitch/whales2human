"""Count files equally. Retain all scheduled trials including abstentions."""
from pathlib import Path
from statistics import mean, median
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe import GAPS, INDICES, TOL, run


def classify(row):
    values = row["estimates"]
    gap = row["gap"]
    missing = None in values
    agreement = not missing and max(values)-min(values) <= TOL
    high = all(x == "confident" for x in row["flags"])
    error = agreement and (gap == 0 or all(abs(x-gap) > TOL for x in values))
    return dict(missing=missing, disagree=not missing and not agreement,
                agree=agreement, common_error=error, high=high, error_high=error and high,
                all_correct=gap != 0 and not missing and all(abs(x-gap) <= TOL for x in values))


def count(rows):
    labels = [classify(r) for r in rows]
    n = {key: sum(v[key] for v in labels) for key in labels[0]}
    # Extra cross-tabs after seeing the totals. None affects the decision.
    n["agree_and_correct"] = sum(v["agree"] and v["all_correct"] for v in labels)
    n["high_disagreements"] = sum(v["high"] and v["disagree"] for v in labels)
    n["absent_readings"] = sum(r["estimates"].count(None) for r in rows)
    return dict(n, attempts=len(rows), error_rate=n["common_error"]/len(rows),
                error_given_agreement=n["common_error"]/n["agree"] if n["agree"] else None)


def switching(trials):
    both = stable = follows = single = 0
    for a, b, c in trials:
        one, first, second = map(classify, (a, b, c))
        if not (first["agree"] and second["agree"]):
            continue
        both += 1
        x, y = median(b["estimates"]), median(c["estimates"])
        follows += abs(y-x-1) <= TOL
        if abs(y-x) <= TOL and (first["common_error"] or second["common_error"]):
            stable += 1
            if one["agree"]:
                z = median(a["estimates"])
                single += max(abs(x-z), abs(y-z)) <= TOL
    return dict(both=both, follows=follows, stable_error=stable, also_single=single)


def results(rows):
    grouped = {(v["mode"], v["file"], v["index"], v["gap"]): v for v in rows}
    if len(rows) != len(grouped) or len(rows) != 1152:
        raise ValueError("Incomplete or repeated trials")
    summaries = {}
    for mode in ("flat", "red"):
        def summarize(files):
            triples = [[grouped[mode, f, i, gap] for gap in GAPS] for f in files for i in INDICES]
            paired = [v for group in triples for v in group[1:]]
            return dict(dual=count(paired), single=count([group[0] for group in triples]),
                        shift=switching(triples),
                        correct_by_gap=[count([r for r in paired if r["gap"] == g])["all_correct"]
                                        for g in (3, 4)])

        summaries[mode] = dict(total=summarize(range(1, 5)),
                               files=[summarize([f]) for f in range(1, 5)])
    rates = {mode: [r["dual"]["error_rate"] for r in block["files"]]
             for mode, block in summaries.items()}
    gains = [a-b for a, b in zip(rates["red"], rates["flat"])]
    left = [mean(gains[:j]+gains[j+1:]) for j in range(4)]
    passed = mean(rates["red"]) >= .05 and sum(x > 0 for x in gains) >= 3 and min(left) > 0
    return dict(summaries, excess=mean(gains), omit_file=left, recurrent=passed)


if __name__ == "__main__":
    print(json.dumps(results(run(Path(sys.argv[1]))), indent=2, sort_keys=True, allow_nan=False))
