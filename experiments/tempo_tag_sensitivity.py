"""Enumerate all prespecified one-tag-per-date views (tempo-tag-plan.md)."""
import argparse
import csv
import itertools
import math
import runpy
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from statistics import mean

HERE = Path(__file__).parent
BASE = runpy.run_path(str(HERE / "tempo_forecast.py"))
SHAPE = runpy.run_path(str(HERE / "tempo_shape.py"))
rmse = BASE["rmse"]


def summarize(rows, slopes, shape):
    days = BASE["grouped"](rows, lambda r: r["date"])
    if len(days) < 2:
        return {"n": len(rows), "dates": len(days), "verdict": "inconclusive"}
    base, cue, persist = (rmse(rows, k) for k in ("baseline", "enhanced", "persistence"))
    gains = [rmse(g, "baseline")**2 - rmse(g, "enhanced")**2 for g in days.values()]
    p = sum(mean(s * g for s, g in zip(signs, gains)) >= mean(gains)-1e-12
            for signs in itertools.product((-1, 1), repeat=len(days))) / (2**len(days))
    largest = max(sorted(days), key=lambda d: len(days[d]))
    omit = [r for r in rows if r["date"] != largest]
    strict = [r for r in rows if r["margin"] >= 1]
    rotated = [r for r in rows if r["decoy"] not in (None, "")]
    def comparison(group, first, second):
        return (rmse(group, first), rmse(group, second)) if group else (None, None)
    a, b = comparison(omit, "baseline", "enhanced")
    c, d = comparison(strict, "baseline", "enhanced")
    e, f = comparison(rotated, "enhanced", "decoy")
    positive = sum(v > 0 for v in slopes.values())
    improved = sum(g > 0 for g in gains)
    rel = 1-cue/base if base else 0
    verdict = "failed"
    if len(days) < 4:
        verdict = "inconclusive"
    elif rel >= .05 and positive > len(days)/2 and improved > len(days)/2 and p <= .05:
        if c is None or e is None:
            verdict = "inconclusive"
        elif d < c and e < f and (not shape or (cue < persist and b < a)):
            verdict = "candidate"
    return dict(n=len(rows), dates=len(days), baseline=base, enhanced=cue,
                persistence=persist, relative_gain=rel, positive_slopes=positive,
                improving_dates=improved, signflip_p=p, omission_n=len(omit),
                omission_baseline=a, omission_enhanced=b, strict_n=len(strict),
                strict_baseline=c, strict_enhanced=d, rotation_n=len(rotated),
                rotation_actual=e, rotation_decoy=f, verdict=verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", required=True, type=Path)
    parser.add_argument("--table", required=True, type=Path)
    parser.add_argument("--event-audit", required=True, type=Path)
    args = parser.parse_args()
    original = BASE["DATES"].copy()
    tags = BASE["ALL_DATES"].copy()
    # Use the exact submitted loader and selector with all development views.
    # The same cross-tag screen runs before selecting each configuration.
    BASE["load"].__globals__["DATES"] = tags
    BASE["select"].__globals__["DATES"] = tags
    groups, counts, pairs = BASE["load"](args.dialogues)
    disputed = BASE["disputed_rows"](pairs)
    by_tag = defaultdict(list)
    for rec, calls in groups.items():
        by_tag[rec[:6]].extend((c.start, rec) for c in calls)
    conflicts = set()
    for seq in by_tag.values():
        seq.sort()
        for i, (start, rec) in enumerate(seq):
            for t, other in seq[i+1:]:
                if t-start > .002:
                    break
                if other != rec:
                    conflicts.update((rec, other))
    groups = {r: calls for r, calls in groups.items() if r not in conflicts}
    print("Cross-REC conflict groups:", sorted(conflicts))
    events, gates, _, excluded = BASE["select"](groups, disputed)
    print("Focal pairs, rows, excluded opportunities:", len(pairs), len(disputed), len(excluded))
    print("Events by tag:", dict(sorted(Counter(e.rec[:6] for e in events).items())))
    all_by_date = defaultdict(list)
    for tag, day in sorted(tags.items()):
        all_by_date[day].append(tag)
    choices = list(itertools.product(*(all_by_date[d] for d in sorted(all_by_date))))
    assert len(choices) == 48
    output = []
    audit = []
    for e in events:
        audit.append(dict(date=e.day, rec=e.rec, cue=e.cue.row, target=e.target.row,
                          prior0=e.history[0].row, prior1=e.history[1].row,
                          prior_other=e.history[2].row))
    for ix, choice in enumerate(choices, 1):
        chosen = [e for e in events if e.rec[:6] in choice]
        native = set(choice) == set(original)
        if len({e.day for e in chosen}) < 2:
            raise RuntimeError("Plan requires at least two dates for model fits")
        rows, slopes = BASE["evaluate"](chosen)
        shaped = [replace(e, features=e.features[:7] +
                  tuple(SHAPE["regular"](c) for c in (*e.history, e.cue)) +
                  (e.features[-1],)) for e in chosen]
        srows, sslopes = SHAPE["score"](shaped)
        for label, rs, ss in (("primary", rows, slopes), ("shape", srows, sslopes)):
            output.append(dict(configuration=ix, tags=";".join(choice), original=native,
                               model=label, **summarize(rs, ss, label == "shape")))
    for path, data in ((args.table, output), (args.event_audit, audit)):
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    active_tags = {e.rec[:6] for e in events}
    effective = {tuple(sorted(set(choice) & active_tags)) for choice in choices}
    print("Distinct contributing tag sets:", len(effective))
    for model in ("primary", "shape"):
        r = [x for x in output if x["model"] == model]
        lo, hi = min(r, key=lambda x:x["relative_gain"]), max(r, key=lambda x:x["relative_gain"])
        print(model, "verdicts:", dict(Counter(x["verdict"] for x in r)))
        print("n range", min(x["n"] for x in r), max(x["n"] for x in r),
              "dates", sorted({x["dates"] for x in r}))
        print("Cue beats history:", sum(x["enhanced"] < x["baseline"] for x in r),
              "persistence:", sum(x["enhanced"] < x["persistence"] for x in r),
              "rotation:", sum(x["rotation_actual"] is not None and
                              x["rotation_actual"] < x["rotation_decoy"] for x in r))
        print("Worst gain:", lo)
        print("Best gain:", hi)
        print("Original:", next(x for x in r if x["original"]))
        distinct = {tuple(sorted(set(x["tags"].split(";")) & active_tags)): x for x in r}
        sufficient = [x for x in distinct.values() if x["dates"] >= 4]
        print("Distinct verdicts:", dict(Counter(x["verdict"] for x in distinct.values())))
        print("Distinct adequate gain range:", min(x["relative_gain"] for x in sufficient),
              max(x["relative_gain"] for x in sufficient))


if __name__ == "__main__":
    main()
