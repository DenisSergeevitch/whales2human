"""Replay T03 on S02 v2. CSV row numbers include the header."""
import csv
import hashlib
import json
import runpy
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

opening = runpy.run_path(str(Path(__file__).with_name("closing.py")))["opening"]


def classify(gaps):
    if len(gaps) < 8:
        return "short"
    if min(gaps) <= 0:
        raise ValueError("Invalid internal gap")
    if opening(gaps) is None:
        return "opening"
    if gaps[7] >= .1:
        return "already"
    if len(gaps) < 10:
        return "truncated"
    return None


def evaluate(gaps):
    # Each test returns the original click number, even after the omission.
    def alarm(sequence, first):
        return next((i for i, gap in enumerate(sequence, first) if gap >= .1), None)

    merged = gaps[8] + gaps[9]
    positions = {
        "intact": alarm(gaps[8:], 10),
        "masked": alarm([merged] + gaps[10:], 11),
        "decoy": alarm([merged / 2] + gaps[10:], 11),
        "count": 11,
    }
    return {name: [k, "abstain" if k is None else
                   "false" if len(gaps) + 1 - k > 2 else "hit"]
            for name, k in positions.items()}


def summarize(rows):
    counts = {policy: [sum(r[policy][1] == label for r in rows)
                       for label in ("hit", "false", "abstain")]
              for policy in ("intact", "masked", "decoy", "count")}
    counts["new"] = sum(r["masked"][1] == "false" and r["intact"][1] != "false"
                        and r["ordinary"] for r in rows)
    counts["n"] = len(rows)
    return counts


def replay(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"):
        raise ValueError("Expected S02 v2")
    groups = defaultdict(list)
    excluded = defaultdict(list)
    cases = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            gaps = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            reason = classify(gaps)
            if reason:
                excluded[reason].append(line)
                continue
            case = dict(evaluate(gaps), date=row["date"], clicks=len(gaps) + 1,
                        ordinary=max(gaps[8:10]) < .1)
            cases[line] = case
            groups[row["date"]].append(case)

    days = sorted(groups)
    scores = {day: summarize(groups[day]) for day in days}
    delta = {d: Fraction(s["masked"][1] - s["intact"][1], s["n"])
             for d, s in scores.items()}

    def average(keys):
        return mean(delta[k] for k in keys) if keys else None

    full = average(days)
    omissions = {d: average([k for k in days if k != d]) for d in days}
    split = {"odd": average(days[::2]), "even": average(days[1::2])}
    verdict = "INCONCLUSIVE"
    if len(days) >= 10 and len(cases) >= 30:
        estimates = [full, *omissions.values()]
        if max(estimates) <= Fraction(1, 20):
            verdict = "CONFIRMED"
        elif min(estimates) > Fraction(1, 20):
            verdict = "REFUTED"
    return dict(excluded=excluded, cases=cases, dates=scores, total=summarize(cases.values()),
                delta=delta, full=full, omissions=omissions, split=split, verdict=verdict)


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1])), default=str, sort_keys=True))
