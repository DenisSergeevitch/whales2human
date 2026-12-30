"""Variance-equivalent counts for specified covariance models. No correlations are estimated."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from io import StringIO
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REV = "3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9"
PINS = {
    "experiments/dive-events.csv": "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429",
    "discoveries/dive.md": "7bf9b2d74933eba548fa1de771dcd0c9164a2ae364afddfcaafd329f2047ee68",
    "theories/current/blind-view.md": "6207a867c114c7a89072190830a06ebfec1e014176960a9a140b19073e236a30",
    "theories/current/may-boundaries.md": "a2d89583911dd2d53109f28bf2395193e381438ebcd1f84a3e261ce512a05041",
    "discoveries/closing.md": "db6f68ef38bd7cb73af2e324c9fb0d8f561673c47a4498ff0ba898fc14df1279",
    "experiments/second-view/README.md": "3a105ede8a0c1fc402d0b103b01cf5fd13ef3f87844a0b9d384e837cef057649",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def snapshot(root=None):
    """Read a fixed set of public summaries. Do not use a moving checkout."""
    files = {}
    for name, digest in PINS.items():
        if root is None:
            data = subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                            "cat-file", "blob", f"{REV}:{name}"])
        else:
            data = (root / name).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Expected {name} from {REV}")
        files[name] = data.decode("utf-8")
    return files


def w02(files):
    rows = list(csv.DictReader(StringIO(files["experiments/dive-events.csv"])))
    report = files["discoveries/dive.md"]
    require("FORK wore three of them (sw078a, sw085a, sw090b" in report and
            "12 tags were worn by **10 whales**" in report, "Check wearer mapping")
    repeat = {"sw078a", "sw085a", "sw090b"}
    linked = {r["date"] for r in rows if r["tag"] in repeat}
    # All other tags in this specific seven-day list have distinct wearers.
    return [(r["date"], "FORK" if r["tag"] in repeat else r["tag"],
             "linked" if r["date"] in linked else r["date"]) for r in rows]


def caribbean(files):
    # Each date with forecasts contributes one entry. The last two sources
    # are the two May dates in 2018 and the single birth encounter in 2023.
    dom = []
    for line in files["theories/current/blind-view.md"].splitlines():
        if line.startswith(("| 2014-", "| 2015-")):
            value = line.split("|")[4].strip()
            if value != "–":
                dom.append(int(value.split("/")[1]))
    may = files["theories/current/may-boundaries.md"].split("## Can we trust")[0]
    counts = [sum(line.startswith(f"| {day} |") for line in may.splitlines()) for day in (20, 23)]
    closing = files["discoveries/closing.md"]
    require("79 / 84" in closing and "74/79" in closing and "69/72" in closing and
            "31 March 2015" in files["experiments/second-view/README.md"], "Check screens")
    require(dom == [8, 40, 5, 10, 11] and counts == [2, 2], "Check dates")
    return {"original": [dom, counts, [84]],
            "screened": [dom[:-1] + [dom[-1] - 2], counts, [79]]}


def squares(labels, weights):
    require(len(labels) == len(weights) and sum(weights) == 1 and min(weights) >= 0,
            "Expected one nonnegative weight per row summing to one")
    mass = Counter()
    for label, weight in zip(labels, weights):
        mass[label] += weight
    return sum(w * w for w in mass.values())


def coefficients(rows, equal_date=False):
    """Residual, date, wearer, connected group. All inputs are exact fractions."""
    days = Counter(d for d, _, _ in rows)
    weights = [F(1, len(days) * days[d] if equal_date else len(rows)) for d, _, _ in rows]
    return (squares(range(len(rows)), weights), *(squares(col, weights) for col in zip(*rows)))


def equivalent(coeff, shares):
    require(len(coeff) == len(shares) + 1 and min(shares) >= 0 and sum(shares) <= 1,
            "Invalid variance shares")
    variance = (1 - sum(shares)) * coeff[0] + sum(x * y for x, y in zip(coeff[1:], shares))
    return 1 / variance


def crossing(a, b):
    """Solve V_a(d) = V_b(d) with only a date effect and residual."""
    gap0, gap1 = a[0] - b[0], a[1] - b[1]
    if gap0 == gap1:
        return None
    d = gap0 / (gap0 - gap1)
    return d if 0 <= d <= 1 else None


def run(files):
    rows = w02(files)
    trip, day = coefficients(rows), coefficients(rows, True)
    grid = [F(0), F(1, 10), F(1, 4), F(1, 2), F(1)]
    cases = [(0, 0, 0)] + [tuple(v if i == j else 0 for j in range(3))
                             for i in range(3) for v in grid[1:]]
    cases.extend([(F(1, 4), F(1, 10), 0), (F(3, 20), 0, F(1, 10))])
    w02_grid = [dict(date=str(d), wearer=str(w), group=str(b),
                     per_trip=float(equivalent(trip, (d, w, b))),
                     per_date=float(equivalent(day, (d, w, b)))) for d, w, b in cases]
    w01_grid = {}
    for key, groups in caribbean(files).items():
        dates = [n for group in groups for n in group]
        n = sum(dates)
        w01_grid[key] = {}
        for kind, sizes in (("source", list(map(sum, groups))), ("date", dates)):
            coeff = (F(1, n), F(sum(m*m for m in sizes), n*n))
            w01_grid[key][kind] = dict(counts=sizes, equivalent={
                str(q): float(equivalent(coeff, (q,))) for q in grid})
    return dict(w02=w02_grid, day_only_crossing=str(crossing(trip, day)),
                w02_coefficients=dict(trip=list(map(str, trip)), date=list(map(str, day))),
                w01=w01_grid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory of pinned inputs instead of Git")
    args = parser.parse_args()
    try:
        result = run(snapshot(args.snapshot))
        print(json.dumps(dict(revision=REV, **result), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
