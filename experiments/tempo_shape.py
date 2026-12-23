"""Frozen shape-control sensitivity of T02. See tempo-shape-plan.md."""
import argparse
import csv
import itertools
import math
import runpy
from collections import Counter
from dataclasses import replace
from pathlib import Path
from statistics import mean

# Resolve sibling explicitly so the documented isolated-mode command works.
BASE = runpy.run_path(str(Path(__file__).with_name("tempo_forecast.py")))
grouped, fit, rmse = (BASE[k] for k in ("grouped", "fit", "rmse"))


def regular(call):
    return int(max(call.gaps[:4]) <= 1.5 * min(call.gaps[:4]))


def score(events):
    rows, slopes = [], {}
    by_day = grouped(events, lambda e: e.day)
    for day, held in sorted(by_day.items()):
        train = [e for e in events if e.day != day]
        p0, _ = fit(train, 11)
        p1, coef = fit(train, 12)
        slopes[day] = coef[-1]
        decoy = {}
        for group in grouped(held, lambda e: (e.rec, e.features[10])).values():
            group.sort(key=lambda e: e.cue.start)
            if len(group) > 1:
                for a, b in zip(group, group[1:] + group[:1]):
                    decoy[a.target.row] = (
                        b.cue.row, p1(a.features[:11] + (b.features[-1],)))
        for e in held:
            source, shifted = decoy.get(e.target.row, ("", ""))
            rows.append(dict(date=day, rec=e.rec, cue=e.cue.row,
                             target=e.target.row, prior0=e.history[0].row,
                             prior1=e.history[1].row, prior_other=e.history[2].row,
                             old_own_regular=e.features[7],
                             last_own_regular=e.features[8],
                             old_other_regular=e.features[9],
                             cue_regular=e.features[10], margin=e.margin, y=e.y,
                             persistence=e.features[0], baseline=p0(e.features),
                             enhanced=p1(e.features), decoy_cue=source,
                             decoy=shifted))
    return rows, slopes


def results(label, rows, first="baseline", second="enhanced"):
    if not rows:
        print(label, "empty")
        return None
    a, b = rmse(rows, first), rmse(rows, second)
    n = len({r["date"] for r in rows})
    print(f"{label}: n={len(rows)}, dates={n}, {first}={a:.6f}, "
          f"{second}={b:.6f}, persistence={rmse(rows, 'persistence'):.6f}")
    return a, b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--events", type=Path)
    parser.add_argument("--legacy-unscreened", action="store_true",
                        help="Historical replay only: do not exclude disputed focal claims")
    args = parser.parse_args()
    groups, _, pairs = BASE["load"](args.dialogues)
    disputed = set() if args.legacy_unscreened else BASE["disputed_rows"](pairs)
    initial, _, _, excluded = BASE["select"](groups, disputed)
    print("Mode:", "HISTORICAL UNSCREENED (known attribution flaw)" if args.legacy_unscreened
          else "REVIEW-CORRECTED")
    print("Abstentions on disputed focal identity:", len(excluded))
    if len({e.day for e in initial}) < 2:
        print("INCONCLUSIVE: fewer than two evaluable dates")
        return
    original, _ = BASE["evaluate"](initial)
    results("History-only comparison on same sample", original)
    shaped = [replace(e, features=e.features[:7] +
                tuple(regular(c) for c in (*e.history, e.cue)) +
                (e.features[-1],)) for e in initial]
    rows, slopes = score(shaped)
    all_scores = results("Shape-controlled", rows)
    by_day = grouped(rows, lambda r: r["date"])
    print("date n history+shape enhanced persistence coefficient both_regular")
    gains = []
    for day, held in sorted(by_day.items()):
        a, b = rmse(held, "baseline"), rmse(held, "enhanced")
        gains.append(a*a-b*b)
        print(day, len(held), f"{a:.6f} {b:.6f} "
              f"{rmse(held, 'persistence'):.6f} {slopes[day]:+.6f}",
              sum(r["last_own_regular"] and r["cue_regular"] for r in held))
    flips = [mean(s*g for s, g in zip(signs, gains))
             for signs in itertools.product((-1, 1), repeat=len(gains))]
    p = sum(x >= mean(gains)-1e-12 for x in flips)/len(flips)
    pos = sum(v > 0 for v in slopes.values())
    improved = sum(g > 0 for g in gains)
    a, b = all_scores
    print(f"Relative improvement={1-b/a:.2%}; positive coefficients "
          f"{pos}/{len(gains)}, improving dates {improved}/{len(gains)}, p={p:.6f}")
    print("Regular flag counts:", {k: sum(r[k] for r in rows)
          for k in ("old_own_regular", "last_own_regular",
                    "old_other_regular", "cue_regular")})
    largest = max(sorted(by_day), key=lambda d: len(by_day[d]))
    omit = results("Without largest date " + largest,
                   [r for r in rows if r["date"] != largest])
    strict = results("Margin >=1 s", [r for r in rows if r["margin"] >= 1])
    decoy_rows = [r for r in rows if r["decoy_cue"] != ""]
    rot = results("Shape-preserving rotation", decoy_rows, "enhanced", "decoy")
    matched = [r for r in rows if r["last_own_regular"] and r["cue_regular"]]
    results("Both openings regular (descriptive subset)", matched)
    print("Both-regular dates:", dict(sorted(Counter(r["date"] for r in matched).items())))
    if len({r["date"] for r in matched}) < 4:
        print("Both-regular subset underpowered")
    for r in sorted(rows, key=lambda r: (r["enhanced"]-r["y"])**2 -
                    (r["baseline"]-r["y"])**2, reverse=True)[:5]:
        print("Worst incremental miss:", r["date"], r["cue"], r["target"],
              f"y={r['y']:.6f} baseline={r['baseline']:.6f} "
              f"enhanced={r['enhanced']:.6f}")
    if len(gains) < 4 or not all((omit, strict, rot)):
        verdict = "INCONCLUSIVE sensitivity"
    elif (1-b/a < .05 or b >= rmse(rows, "persistence")
          or pos <= len(gains)/2 or improved <= len(gains)/2 or p > .05
          or omit[1] >= omit[0] or strict[1] >= strict[0] or rot[1] <= rot[0]):
        verdict = "FAILED shape-controlled operational forecast"
    else:
        verdict = "EXPLORATORY CANDIDATE only; independent encounters required"
    print("Verdict:", verdict)
    if args.events:
        with args.events.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
