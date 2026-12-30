"""Independent doubled-integer recount with a different transcript parser."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"
NAME = "experiments/clicks-without-direction/overlap.txt"
HASH = "bba31eaf056fae315a6cc64b3cc4d534511585b777da0023da3812ac269675fb"


def parse_text():
    location = ROOT / NAME
    if location.exists():
        raw = location.read_bytes()
    else:
        raw = subprocess.check_output(["git", "show", f"{REVISION}:{NAME}"], cwd=ROOT)
    normalized = raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(normalized).hexdigest() != HASH:
        raise ValueError("Unexpected transcript revision")
    return normalized.decode("ascii")


def unique(pattern, text):
    results = re.findall(pattern, text, re.M)
    if len(results) != 1:
        raise ValueError(f"Expected one match for {pattern}")
    return results[0]


def twice(number):
    numerator = 2 * Fraction(number)
    if numerator.denominator != 1:
        raise ValueError("Only whole and half credits are supported")
    return numerator.numerator


def score(day, text):
    # Slice around the day heading, then use line anchors to read the two methods.
    block = text.split(f"\n{day} matched |", 1)[1].split("\n" + day + " first", 1)[0]
    aw, al, at = map(int, unique(r"^A (\d+) (\d+) (\d+)$", block))
    pw, pl, pt = map(int, unique(r"^pace (\d+) (\d+) (\d+)$", block))
    n = aw + al + at
    p = 2 * pw + pt
    j = 2 * aw + at
    right, swap, same, ties, first, joint_same, pace_on = unique(
        rf"^{day} A (\d+) (\d+) (\d+) (\d+) (\d+|-) ([\d.]+) ([\d.]+)$", text
    )
    cr, cs, ca, cp = unique(
        rf"^{day} A-either-origin right swap abstain pace-credit (\d+) (\d+) (\d+) ([\d.]+)$", text
    )
    right, swap, same, ties, cr, cs, ca = map(int, (right, swap, same, ties, cr, cs, ca))
    assert n == pw + pl + pt == right + swap + same + ties == cr + cs + ca
    assert 0 <= twice(joint_same) <= 2 * same
    assert 0 <= j - 2 * right - twice(joint_same) <= 2 * ties
    methods = []
    for proper, swapped, pace_subset in ((right, swap, pace_on), (cr, cs, cp)):
        divided = proper + swapped
        complement = p - twice(pace_subset)
        assert 0 <= complement <= 2 * (n - divided)
        assert 0 <= twice(pace_subset) <= 2 * divided
        methods.append({
            "divided": divided, "right": proper, "pace_divided": Fraction(twice(pace_subset), 2),
            "fallback_credit": Fraction(complement, 2),
            "credit": Fraction(2 * proper + complement, 2),
        })
    return {
        "n": n, "pace": Fraction(p, 2), "joint": Fraction(j, 2),
        "same": same, "ties": ties, "first_same": int(first) if first != "-" else None,
        "nominal": methods[0], "clock": methods[1],
    }


def audit():
    text = parse_text()
    reference = ["119", "061", "090", "091"]
    extra = ["106", "114"]
    rows = {day: score(day, text) for day in reference + extra}
    assert [rows[d]["n"] for d in reference + extra] == [131, 159, 171, 133, 52, 121]
    assert "100 no scoreable matched pairs" in text
    primary = subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py")), "--json"], cwd=ROOT
    )
    actual = json.loads(primary)
    assert json.loads(json.dumps(rows, default=str)) == actual["dates"]
    for name, panel in (("reference", reference), ("additional", extra)):
        assert sum(rows[d]["n"] for d in panel) == actual[name]["n"]
        for method in ("nominal", "clock", "pace", "joint"):
            values = [rows[d][method] for d in panel]
            if method in ("nominal", "clock"):
                values = [value["credit"] for value in values]
            total = sum(values)
            average = sum(value / rows[d]["n"] for d, value in zip(panel, values)) / len(panel)
            assert total == Fraction(actual[name][method]["total"])
            assert average == Fraction(actual[name][method]["mean"])
    verdict = True
    for baseline, threshold in (("pace", Fraction(1, 20)), ("joint", Fraction(1, 50))):
        differences = [(rows[d]["nominal"]["credit"] - rows[d][baseline]) / rows[d]["n"]
                       for d in reference]
        mean = sum(differences) / 4
        result = actual["contrasts"][baseline]
        assert all(gain == Fraction(result["by_date"][d])
                   for d, gain in zip(reference, differences))
        assert mean == Fraction(result["mean"])
        linked = (sum(differences) + 2 * differences[1]) / 6
        assert linked == Fraction(result["linked"])
        for day, difference in zip(reference, differences):
            assert (sum(differences) - difference) / 3 == Fraction(result["omit"][day])
        verdict &= mean >= threshold and min(differences) > 0
    assert verdict == actual["passes"]
    print("Independent recount agrees on six dates, two panels, all contrasts and the gate.")


if __name__ == "__main__":
    audit()
