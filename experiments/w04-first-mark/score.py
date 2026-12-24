"""Replay W04 after deleting one marked endpoint of a Pacific coda."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from math import log
from pathlib import Path

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CONDITIONS = ("intact", "left", "right", "hybrid")


def load(path, minimum_gaps=4):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the pinned S02 v2 CSV")
    excluded = Counter()
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for index, row in enumerate(csv.DictReader(stream), 2):
            day = row["date"]
            if len(day) != 10 or date.fromisoformat(day).year != int(row["year"]):
                excluded["uncertain_date"] += 1
                continue
            gaps = [Decimal(row[f"ICI{k}"] or "0") for k in range(1, 31)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            if len(gaps) < minimum_gaps:
                excluded["short"] += 1
                continue
            if any(not gap.is_finite() or gap <= 0 for gap in gaps):
                excluded["invalid"] += 1
                continue
            groups[day].append((index, gaps))
    return excluded, groups


def opening(gaps):
    first, second, third = gaps[:3]
    if min(first, second) < Decimal(".220") or not Decimal(".015") <= third < Decimal(".160"):
        return "out"
    return "sharp" if 6 * third < first + second else "mild"


def reading(rows, condition):
    observations = {}
    for index, gaps in rows:
        visible = {"intact": gaps, "left": gaps[1:], "right": gaps[:-1]}[condition]
        observations[index] = (opening(visible), visible[:2], int(len(visible) >= 6))
    return observations


def match(case_id, opening_gaps, pool):
    options = []
    for peer, (label, peer_gaps, hit) in pool.items():
        pairs = list(zip(opening_gaps, peer_gaps))
        if peer == case_id or label != "mild":
            continue
        if any(100 * max(a, b) > 115 * min(a, b) for a, b in pairs):
            continue
        distance = sum((log(a) - log(b)) ** 2 for a, b in pairs)
        options.append((distance, peer, hit))
    return [(peer, hit) for _, peer, hit in sorted(options)[:3]]


def scores(cases):
    matched = [case for case in cases.values() if case["peers"]]
    observed = sum(case["hit"] for case in matched)
    expected = sum((Fraction(sum(yes for _, yes in case["peers"]), len(case["peers"]))
                    for case in matched), Fraction())
    return len(matched), observed, expected, observed - expected


def summarize(date_scores):
    total = [sum(day[i] for day in date_scores) for i in range(4)]
    by_date = [day[3] / day[0] for day in date_scores if day[0]]
    equal_date = sum(by_date) / len(by_date) if by_date else None
    return dict(matched=total[0], hits=total[1], expected=str(total[2]),
                excess=str(total[3]), equal_date=None if equal_date is None else str(equal_date))


def analyze(groups, excluded):
    breakdown = {}
    cases_by_date = {}
    transitions = Counter()
    bound_by_date = {}
    stats = {name: {} for name in CONDITIONS}
    for day, rows in sorted(groups.items()):
        intact, left, right = (reading(rows, name) for name in CONDITIONS[:3])
        bound_by_date[day] = sum(label == "sharp" and intact[index][0] != "sharp" and hit
                                 for index, (label, _, hit) in left.items())
        for index in intact:
            transitions[f"{intact[index][0]}->{left[index][0]}"] += 1
        views = {"intact": intact, "left": left, "right": right, "hybrid": left}
        pools = {**views, "hybrid": right}
        breakdown[day] = {}
        cases_by_date[day] = {}
        for name, view in views.items():
            labels = Counter(entry[0] for entry in view.values())
            cases = {
                index: {"hit": hit, "peers": match(index, gaps, pools[name])}
                for index, (label, gaps, hit) in view.items() if label == "sharp"
            }
            stats[name][day] = scores(cases)
            result = summarize([stats[name][day]])
            result.update(labels={label: labels[label] for label in ("sharp", "mild", "out")},
                          unmatched=labels["sharp"] - result["matched"])
            breakdown[day][name] = result
            cases_by_date[day][name] = cases

    results = {name: summarize(list(by_date.values())) for name, by_date in stats.items()}
    bound = sum(bound_by_date.values())
    lodo_bound = [bound - value - (Fraction(results["intact"]["excess"]) - stats["intact"][day][3])
                  for day, value in bound_by_date.items()]
    for name, days in stats.items():
        omitted = [summarize([value for date, value in days.items() if day != date]) for day in days]
        date_means = [Fraction(result["equal_date"]) for result in omitted if result["equal_date"] is not None]
        results[name]["leave_one_date_equal"] = list(map(str, (min(date_means), max(date_means)))) if date_means else []
    changed = Counter()
    for day in cases_by_date.values():
        for index, case in day["left"].items():
            actual = [peer for peer, _ in case["peers"]]
            hybrid = [peer for peer, _ in day["hybrid"][index]["peers"]]
            category = "same" if set(actual) == set(hybrid) else (
                "changed" if actual and hybrid else "gained_match" if actual else "lost_match")
            changed[category] += 1
    return dict(excluded=excluded, dates=len(groups), donors=sum(map(len, groups.values())),
                donor_clicks=sum(len(gaps) + 1 for rows in groups.values() for _, gaps in rows),
                transitions=transitions, bound=bound, bound_by_date=bound_by_date,
                leave_one_date_bound_minus_intact=list(map(str, (min(lodo_bound), max(lodo_bound)))),
                changed_peers=changed, summary=results, date_detail=breakdown,
                case_detail={day: cases for day, cases in cases_by_date.items() if any(cases.values())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    excluded, groups = load(args.input)
    result = analyze(groups, excluded)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n",
                               encoding="utf-8", newline="\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in {"date_detail", "case_detail", "bound_by_date"}},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
