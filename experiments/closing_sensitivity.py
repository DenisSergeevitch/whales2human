"""W01 sensitivity sweep over the long-gap threshold, start click and allowance.

Exploratory: the launch settings were inspected on these files before this
sweep was defined, so this is a sensitivity analysis, not confirmation on new
encounters. Eligibility and same-date peer matching stay as in closing.py.
Standard library only; run from the repository root with Python 3.11+.
"""
import argparse
import csv
import importlib.util
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean


def load_closing():
    path = Path(__file__).with_name("closing.py")
    spec = importlib.util.spec_from_file_location("closing", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


closing = load_closing()

THRESHOLDS_MS = (60, 70, 80, 90, 100, 110, 120, 130, 150, 200)
START_CLICKS = (9, 10, 11, 12)
ALLOWANCES = (0, 1, 2, 3, 4)
LAUNCH = {"dominica": (74, 71, 54, 52), "pacific": (285, 268, 129, 123)}
COLUMNS = (
    "source", "threshold_ms", "allowance", "start_click", "issued", "hits",
    "matched", "successes", "expected", "all_dates", "matched_dates",
    "wins", "ties", "losses", "equal_weight_observed", "equal_weight_expected",
    "sign_p",
)


def settings():
    candidates = []
    for ms in THRESHOLDS_MS:
        candidates.append((ms, 2, 9))
    for click in START_CLICKS:
        candidates.append((100, 2, click))
    for allowance in ALLOWANCES:
        candidates.append((100, allowance, 9))
    return list(dict.fromkeys(candidates))


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n
    return min(1.0, 2 * tail)


def calls_by_day(source, path):
    groups = defaultdict(list)
    for day, gaps, pace in closing.calls(source, path):
        groups[day].append((gaps, pace))
    return groups


def score(groups, threshold_ms, allowance, start_click):
    tau = threshold_ms / 1000
    start = start_click - 2
    issued = hits = matched = successes = 0
    expected = 0.0
    date_scores = []
    for day, group in sorted(groups.items()):
        observed, reference = [], []
        for gaps, pace in group:
            k = next((i + 1 for i in range(start, len(gaps)) if gaps[i] >= tau), None)
            if k is None:
                continue
            issued += 1
            hit = len(gaps) - k <= allowance
            hits += hit
            elapsed = sum(gaps[:k])
            peers = []
            for other, other_pace in group:
                if len(other) < k or max(other[start:k]) >= tau:
                    continue
                dt = abs(sum(other[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= 0.100 and dp <= 0.010:
                    peers.append((dt + 4 * dp, len(other) - k))
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                observed.append(hit)
                reference.append(mean(left <= allowance for _, left in near))
        if observed:
            matched += len(observed)
            successes += sum(observed)
            expected += sum(reference)
            date_scores.append((mean(observed), mean(reference)))
    if date_scores:
        diffs = [a - b for a, b in date_scores]
        wins = sum(d > 1e-12 for d in diffs)
        ties = sum(abs(d) <= 1e-12 for d in diffs)
        losses = sum(d < -1e-12 for d in diffs)
        eq_observed = mean(a for a, _ in date_scores)
        eq_expected = mean(b for _, b in date_scores)
    else:
        wins = ties = losses = 0
        eq_observed = eq_expected = float("nan")
    return {
        "threshold_ms": threshold_ms,
        "allowance": allowance,
        "start_click": start_click,
        "issued": issued,
        "hits": hits,
        "matched": matched,
        "successes": successes,
        "expected": expected,
        "all_dates": len(groups),
        "matched_dates": len(date_scores),
        "wins": wins,
        "ties": ties,
        "losses": losses,
        "equal_weight_observed": eq_observed,
        "equal_weight_expected": eq_expected,
        "sign_p": sign_test(wins, losses),
    }


def summary_rows(source, groups):
    rows = []
    for threshold_ms, allowance, start_click in settings():
        row = score(groups, threshold_ms, allowance, start_click)
        row["source"] = source
        rows.append(row)
    return rows


def launch_row(rows):
    return next(r for r in rows if r["threshold_ms"] == 100 and r["allowance"] == 2 and r["start_click"] == 9)


def show(source, rows):
    print(f"\n{source}: launch setting 100 ms, click 9, allowance 2")
    for label, selected in (
        ("threshold", [r for r in rows if r["allowance"] == 2 and r["start_click"] == 9]),
        ("start click", [r for r in rows if r["threshold_ms"] == 100 and r["allowance"] == 2]),
        ("allowance", sorted((r for r in rows if r["threshold_ms"] == 100 and r["start_click"] == 9),
                             key=lambda r: r["allowance"])),
    ):
        print(f"  {label}:")
        for r in selected:
            key = (f"{r['threshold_ms']} ms" if label == "threshold"
                   else f"click {r['start_click']}" if label == "start click"
                   else f"at most {r['allowance']}")
            print(f"    {key:<11} issued {r['issued']:>3}, hits {r['hits']:>3}, "
                  f"matched {r['successes']:>3}/{r['matched']:<3} vs {r['expected']:.2f} expected, "
                  f"dates {r['matched_dates']:>2}, w/t/l {r['wins']}/{r['ties']}/{r['losses']}, "
                  f"equal weight {r['equal_weight_observed']:.1%} vs {r['equal_weight_expected']:.1%}, "
                  f"p {r['sign_p']:.4f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dominica", type=Path, metavar="CSV")
    parser.add_argument("--pacific", type=Path, metavar="CSV")
    parser.add_argument("--csv", type=Path, metavar="PATH", help="write the summary grid")
    args = parser.parse_args()
    if not (args.dominica or args.pacific):
        parser.error("Provide --dominica or --pacific. See experiments/README.md")
    all_rows = []
    for source, file in (("dominica", args.dominica), ("pacific", args.pacific)):
        if not file:
            continue
        rows = summary_rows(source, calls_by_day(source, file))
        primary = launch_row(rows)
        got = (primary["issued"], primary["hits"], primary["matched"], primary["successes"])
        if got != LAUNCH[source]:
            raise SystemExit(f"{source} launch setting changed: {got} != {LAUNCH[source]}")
        print(f"{source}: launch setting reproduced, {got[0]} issued, "
              f"{got[1]} hits, {got[3]}/{got[2]} matched")
        show(source, rows)
        all_rows.extend(rows)
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS)
            writer.writeheader()
            for row in all_rows:
                writer.writerow({
                    k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()
                })


if __name__ == "__main__":
    main()
