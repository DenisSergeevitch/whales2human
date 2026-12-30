"""Recombine public T-3557 vote credits without rescoring individual trains."""

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "experiments/clicks-without-direction/overlap.txt"
BLOB = "6dcdadf98e4d6816eb0d09c6f3edc0890d71969d"
DIGEST = "bba31eaf056fae315a6cc64b3cc4d534511585b777da0023da3812ac269675fb"
PRIMARY = ("119", "061", "090", "091")
EXTRA = ("106", "114")
SIZES = dict(zip(PRIMARY + EXTRA, (131, 159, 171, 133, 52, 121)))
RADII_STEPS = dict(zip(PRIMARY + EXTRA, (10, 10, 10, 10, 20, 20)))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_transcript():
    path = ROOT / SOURCE
    data = path.read_bytes() if path.exists() else subprocess.check_output(
        ["git", "cat-file", "blob", BLOB], cwd=ROOT
    )
    data = data.replace(b"\r\n", b"\n")
    require(hashlib.sha256(data).hexdigest() == DIGEST, "Transcript digest mismatch")
    return [line.split() for line in data.decode("utf-8").splitlines()]


def one(rows, predicate):
    matches = [row for row in rows if predicate(row)]
    require(len(matches) == 1, "Missing or duplicated transcript row")
    return matches[0]


def count(lines, day, option):
    header = one(lines, lambda row: row[:3] == [day, "matched", "|"])
    block = lines[lines.index(header) + 1:]
    row = one(block[:next(i for i, row in enumerate(block) if len(row) != 4)],
              lambda row: row[0] == option)
    wins, losses, ties = map(int, row[1:])
    require(wins + losses + ties == SIZES[day], f"{day} mismatched denominator")
    return wins + Fraction(ties, 2)


def policy_row(n, pace, right, swapped, pace_divided):
    chosen = right + swapped
    fallback_credit = pace - pace_divided
    require(0 <= pace_divided <= chosen, "Invalid pace credit on divisions")
    require(0 <= fallback_credit <= n - chosen, "Invalid pace credit on fallback")
    return {
        "divided": chosen,
        "right": right,
        "pace_divided": pace_divided,
        "fallback_credit": fallback_credit,
        "credit": pace + right - pace_divided,
    }


def date_row(lines, day):
    n = SIZES[day]
    joint = count(lines, day, "A")
    pace = count(lines, day, "pace")
    nominal = one(lines, lambda row: row[:2] == [day, "A"] and len(row) == 9)
    right, swapped, same, ties = map(int, nominal[2:6])
    first_same = int(nominal[6]) if nominal[6] != "-" else None
    same_joint, divided_pace = map(Fraction, nominal[7:])
    require(right + swapped + same + ties == n, f"{day} invalid nominal partition")
    require((same == 0 and first_same is None)
            or (same > 0 and first_same is not None and 1 <= first_same <= n),
            f"{day} invalid conflict locator")
    require(0 <= same_joint <= same and 0 <= joint - right - same_joint <= ties,
            f"{day} inconsistent joint credits")
    robust = one(lines, lambda row: row[:2] == [day, "A-either-origin"])
    stable_right, stable_swap, abstain = map(int, robust[6:9])
    require(stable_right + stable_swap + abstain == n, f"{day} invalid clock partition")
    grid = one(lines, lambda row: row[:5] == [day, "A", "either", "origin", "right/wrong"])
    steps = RADII_STEPS[day]
    require(len(grid[13:]) == steps + 1, f"{day} wrong number of radii")
    require(grid[-1] == f"{stable_right}/{stable_swap}", f"{day} full-radius mismatch")
    return {
        "n": n, "pace": pace, "joint": joint,
        "same": same, "ties": ties, "first_same": first_same,
        "nominal": policy_row(n, pace, right, swapped, divided_pace),
        "clock": policy_row(n, pace, stable_right, stable_swap, Fraction(robust[9])),
    }


def mean(items):
    return sum(items) / len(items)


def panel(rows, dates):
    accum = {}
    for key in ("pace", "joint", "nominal", "clock"):
        credits = [rows[d][key] if key in ("pace", "joint") else rows[d][key]["credit"]
                   for d in dates]
        n = [rows[d]["n"] for d in dates]
        accum[key] = {"total": sum(credits), "mean": mean(
            [Fraction(value, size) for value, size in zip(credits, n)]
        )}
    accum["n"] = sum(rows[d]["n"] for d in dates)
    return accum


def evaluate():
    lines = read_transcript()
    require(any(row[:2] == ["100", "no"] and row[2:] == ["scoreable", "matched", "pairs"]
                for row in lines), "Date 100 exclusion missing")
    rows = {day: date_row(lines, day) for day in SIZES}
    reference = panel(rows, PRIMARY)
    contrasts = {}
    for baseline in ("pace", "joint"):
        gains = {d: Fraction(rows[d]["nominal"]["credit"] - rows[d][baseline], SIZES[d])
                 for d in PRIMARY}
        contrasts[baseline] = {
            "by_date": gains,
            "mean": mean(list(gains.values())),
            "linked": (gains["061"] + mean([gains[d] for d in ("119", "090", "091")])) / 2,
            "omit": {d: mean([gains[e] for e in PRIMARY if e != d]) for d in PRIMARY},
        }
    passes = (
        contrasts["pace"]["mean"] >= Fraction(5, 100)
        and contrasts["joint"]["mean"] >= Fraction(2, 100)
        and all(gain > 0 for contrast in contrasts.values() for gain in contrast["by_date"].values())
    )
    return {
        "dates": rows, "reference": reference, "additional": panel(rows, EXTRA),
        "contrasts": contrasts, "passes": passes,
    }


def print_results(results):
    print("date n pace joint nominal clock divided correct pace-on-divided fallback-credit nominal-misses first-conflict")
    for day, row in results["dates"].items():
        nominal = row["nominal"]
        print(day, row["n"], row["pace"], row["joint"], nominal["credit"],
              row["clock"]["credit"], nominal["divided"], nominal["right"],
              nominal["pace_divided"], nominal["fallback_credit"],
              row["n"] - nominal["credit"], row["first_same"])
    for key in ("reference", "additional"):
        panel_row = results[key]
        scores = " ".join(
            f'{name} {panel_row[name]["total"]}/{panel_row["n"]} ({100 * float(panel_row[name]["mean"]):.4f}%)'
            for name in ("nominal", "pace", "joint", "clock")
        )
        print(key, scores)
    for key, contrast in results["contrasts"].items():
        print(f"nominal vs {key}: {100 * float(contrast['mean']):+.4f} pp, "
              f"linked {100 * float(contrast['linked']):+.4f} pp")
        print("leave out", " ".join(f"{day} {100 * float(value):+.4f}"
                                    for day, value in contrast["omit"].items()))
    print("100: 0/24 scoreable")
    print("Nominal policy gate:", "PASS" if results["passes"] else "FAIL")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    arguments = parser.parse_args()
    results = evaluate()
    if arguments.json:
        print(json.dumps(results, default=str, sort_keys=True))
    else:
        print_results(results)
