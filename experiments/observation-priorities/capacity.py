"""What can new observations add? Offline support calculations, Python 3.11+."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
import io
import json
from math import comb
from pathlib import Path
import re
import subprocess

REV = "ce236fe4c1e452fd3934dddae167800487ef63b4"
PINS = {
    "experiments/companion-coda-depth/plan.md": "513c3bdd164415389ab0b8ea4a11b57f5bb13985fdc4465487f169fa10915c28",
    "experiments/companion-coda-depth/output.txt": "50e8c094c9b0ee92f6c95a5b8781f8e2dc72bec5318bfa636f322ddbe8f14333",
    "theories/current/quiet-support.md": "41dc743cd63a62bfe1f0e7132d871fb38d489c9cbeab44602780273bad5d7593",
    "experiments/dive-events.csv": "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429",
    "experiments/recheck-closing-disjoint/score.txt": "ef5f312cc4e40ca90de49de39fb33fdbf9e49173fb9f38cff3d75bccf7b37d22",
    "experiments/recheck-closing-disjoint/followup.txt": "1092c6bdf80830197ee9bc3e1724335d14d3a7e9e48a9e20ea8ed38e973251b7",
}
# In order: contributing dates, scoreable cues, scoreable cues at gap >= 20 m.
FLOOR = (3, 20, 10)
MATCHES = 8


def require(condition, message):
    if not condition:
        raise ValueError(message)


def snapshot(root):
    files = {}
    for key, digest in PINS.items():
        if root is None:
            data = subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                            "cat-file", "blob", f"{REV}:{key}"])
        else:
            data = (root / key).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Expected {key} from {REV}")
        files[key] = data.decode("utf-8")
    return files


def context(files):
    plan = files["experiments/companion-coda-depth/plan.md"]
    require("At least 8 matched controls" in plan and "at least 20 scored cues, at least 3 dates"
            in plan and "at least 10 scored cues with absolute gap ≥ 20.0 m" in plan, "support rules")
    out = files["experiments/companion-coda-depth/output.txt"]
    missed = Counter()
    for day, n, scored in re.findall(r"([0-9-]+) sw.*? controls=(\d+) scored=(\d+)", out):
        require(int(scored) == 0, "primary panel")
        if int(n):
            missed[day] += int(n)
    require(missed == {"2015-03-31": 1, "2015-04-01": 11}, "unmatched depth cues")
    quiet = files["theories/current/quiet-support.md"]
    require("five cues one match each and 52 none" in quiet and "at most nine" in quiet
            and "Any placement with at least ten seconds between controls | 3" in quiet, "other panel")

    trips = list(csv.DictReader(io.StringIO(files["experiments/dive-events.csv"])))
    by_date = Counter()
    differences = Counter()
    for r in trips:
        day = r["date"]
        by_date[day] += (r["fast"] == r["away"]) - (r["descending"] == r["away"])
        differences[day] += r["fast"] != r["descending"]
    require(len(trips) == 45 and len(by_date) == 7 and sum(differences.values()) == 5, "W02")

    s = files["experiments/recheck-closing-disjoint/score.txt"]
    f = files["experiments/recheck-closing-disjoint/followup.txt"]
    require("forecasts 285, hits 268, forecast dates 47" in s and
            "the 64 that B1 keeps, W01 peers: 62/64 vs 57.33, advantage +4.67, 19 dates, pairs 46" in f,
            "W01 denominators")
    section = s.split("B1 All:")[1].split("B1 Without")[0]
    rows = re.findall(r"(\d{4}-\d\d-\d\d): forecasts (\d+), pairs \d+, max set (\d+), "
                      r"([+-]\d+) to ([+-]\d+)", section)
    require(len(rows) == 19 and sum(int(r[1]) for r in rows) == 64
            and sum(int(r[2]) for r in rows) == 41, "W01 tempo comparison")
    signs = Counter("positive" if int(a) > 0 else "negative" if int(b) < 0
                    else "tie" if int(a) == int(b) == 0 else "variable" for *_, a, b in rows)
    return dict(unmatched_4057=missed, w02_disagreements=differences,
                w02_sound_minus_descent_hits=by_date, w01_recent_gap_dates=signs)


def audit(groups):
    """Rows contain disjoint date counts, scoreable cues and large-gap cues."""
    for d, n, h in groups:
        require(0 <= d <= n and 0 <= h <= n and bool(d) == bool(n), "inconsistent support")
    total = [sum(v) for v in zip(*groups)] if groups else [0, 0, 0]
    worst = [s - max((a[i] for a in groups), default=0) for i, s in enumerate(total)]

    def deficit(values):
        return [max(0, floor - x) for floor, x in zip(FLOOR, values)]

    return dict(order=["dates", "scored", "large"], total=total, needed=deficit(total),
                worst_remaining=worst, needed_after_any_deletion=deficit(worst),
                anchors_if_eight_shared_per_date=MATCHES * total[0],
                anchors_needed_if_single_use=MATCHES * total[1])


def read_groups(text):
    raw = csv.reader(io.StringIO(text))
    require(next(raw, None) == ["group", "dates", "scored", "large"], "expected group,dates,scored,large")
    rows = {}
    for label, dates, scored, large in raw:
        label = label.strip()
        require(label and label not in rows, "missing or duplicate group")
        rows[label] = (int(dates), int(scored), int(large))
    require(rows, "empty group file")
    return list(rows.values())


def balanced(groups):
    """Tight count minima if each group contributes exactly one date."""
    require(groups > FLOOR[0], "insufficient dates")

    def loads(floor, at_least):
        # Require every group nonempty for the scored cue count.
        minimum = floor + (floor + groups - 2) // (groups - 1)
        total = max(at_least, minimum)
        m, r = divmod(total, groups)
        return [m + (i < r) for i in range(groups)]

    rows = list(zip([1] * groups, loads(FLOOR[1], groups), loads(FLOOR[2], 0)))
    require(not any(audit(rows)["needed_after_any_deletion"]), "balanced construction")
    return rows


@cache
def binomial(n, p):
    require(n >= 0 and 0 <= p <= 1, "invalid binomial parameters")
    return tuple(comb(n, i) * p**i * (1-p)**(n-i) for i in range(n + 1))


@cache
def critical(n):
    """Smallest positive-tail success count. n+1 if unattainable."""
    mass = 0
    for k in range(n, -1, -1):
        mass += comb(n, k)
        if 40 * mass > 2**n:
            return k + 1


@cache
def positive_tail(n, p):
    return sum(binomial(n, p)[critical(n):], F(0))


def joint(groups, high_groups, high_per_group, q, p):
    """Each retained group supplies four matched cues and one sign."""
    require(0 < high_groups <= groups and 1 <= high_per_group <= 4, "group layout")
    support, positive, signs_only = F(0), F(0), F(0)
    for h, wh in enumerate(binomial(high_groups, q)):
        for ordinary, wo in enumerate(binomial(groups - high_groups, q)):
            n = h + ordinary
            mass = wh * wo
            yes = mass * positive_tail(n, p)
            signs_only += yes
            if (n-1 >= FLOOR[0] and 4*(n-1) >= FLOOR[1]
                    and high_per_group*(h-1) >= FLOOR[2]):
                support += mass
                positive += yes
    return support, positive, signs_only


def scenarios():
    out = []
    for q in (F(1, 2), F(3, 4), F(1)):
        for high_groups in (4, 8, 16):
            record = dict(retention=float(q), groups_offering_large_gaps=high_groups)
            for p in (F(1, 2), F(3, 5), F(7, 10), F(4, 5)):
                support, positive, alone = joint(60, high_groups, 16 // high_groups, q, p)
                record["support_probability"] = float(support)
                if p == F(1, 2):
                    record["joint_null_either_direction"] = float(2 * positive)
                else:
                    record[f"joint_positive_p{float(p)}"] = float(positive)
                    record[f"sign_only_positive_p{float(p)}"] = float(alone)
            out.append(record)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Exact input directory instead of Git")
    parser.add_argument("--groups", type=Path, help="Check blinded counts only, without repository inputs")
    args = parser.parse_args()
    if args.groups:
        result = audit(read_groups(args.groups.read_text(encoding="utf-8-sig")))
    else:
        result = dict(revision=REV, published=context(snapshot(args.snapshot)), scenarios=scenarios(),
                      minima={g: dict(rows=balanced(g), **audit(balanced(g))) for g in (4, 5, 6)})
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
