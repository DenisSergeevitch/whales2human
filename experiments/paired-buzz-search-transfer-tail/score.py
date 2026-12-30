"""Score the frozen T-2582 influence audit without reconstructing click events."""

import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys


INPUT = Path("experiments/buzz-search/cases.csv")
BLOB = "31cada600acc2dfb33a0ee170ddeb39fe3980ef8"
HEADER = "pair,tag,run,real,sham,base,cue,gain,sham_gain,stable,clean".split(",")
SCOPES = {
    "sw18_140": ("ab", 185, 126),
    "sw19_241": ("ab", 230, 112),
    "sw03_253": ("ab ac bc", 100, 56),
    "sw19_255": ("bc", 112, 19),
    "sw19_259": ("ab", 86, 35),
    "pm13_061": ("ab", 7, 3),
}
UNIT = 100_000


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def load(path):
    content = path.read_bytes()
    git_header = f"blob {len(content)}\0".encode("ascii")
    require(hashlib.sha1(git_header + content).hexdigest() == BLOB, "Unexpected input blob")
    reader = csv.DictReader(io.StringIO(content.decode("ascii")))
    require(reader.fieldnames == HEADER, "Unexpected input header")
    groups = {date: [] for date in SCOPES}
    seen = set()
    for row in reader:
        tag, pair, run = row["tag"], row["pair"], int(row["run"])
        date = tag[:-1]
        require(date in SCOPES and pair in SCOPES[date][0].split(), "Unexpected pair")
        require(tag[-1] in pair and run > 0, "Unexpected case identifier")
        key = tag, pair, run
        require(key not in seen, f"Duplicate case {key}")
        seen.add(key)
        if row["real"] == "ok":
            base, cue, gain = (int(row[field]) for field in ("base", "cue", "gain"))
            require(base >= 0 and cue >= 0 and base - cue == gain, f"Invalid gain for {key}")
        if row["sham"] == "ok":
            require(row["real"] == "ok", f"Invalid sham status for {key}")
            row["earlier"] = int(row["sham_gain"])
            row["contrast"] = gain - row["earlier"]
        else:
            require(not row["sham_gain"], f"Unexpected sham gain for {key}")
        row["run"] = run
        groups[date].append(row)
    require(len(seen) == 3670, "Unexpected input size")
    return groups


def sign_counts(values):
    return [sum(value > 0 for value in values), values.count(0), sum(value < 0 for value in values)]


def case(row):
    return [row["tag"], row["pair"], row["run"], row["contrast"]]


def deletion_summary(ordered):
    n = len(ordered)
    complements = []
    remaining_sum = sum(row["contrast"] for row in ordered)
    for row in ordered:
        complements.append(remaining_sum)
        remaining_sum -= row["contrast"]
    below_one = next(
        (k for k, total in enumerate(complements) if total < UNIT * (n - k)), None
    )
    nonpositive = next((k for k, total in enumerate(complements) if total <= 0), None)
    points = {0, n // 5}
    if n > 1:
        points.add(1)
    for k in (below_one, nonpositive):
        if k is not None:
            points.update((max(0, k - 1), k))
    return {
        "below_one": below_one,
        "nonpositive": nonpositive,
        "retained": {str(k): [n - k, complements[k]] for k in sorted(points)},
    }


def summarize(date, rows):
    real = [row for row in rows if row["real"] == "ok"]
    matched = [row for row in real if row["sham"] == "ok"]
    require((len(real), len(matched)) == SCOPES[date][1:], f"Changed coverage for {date}")
    ordered = sorted(
        matched, key=lambda row: (-row["contrast"], row["tag"], row["pair"], row["run"])
    )
    terms = [row["contrast"] for row in ordered]
    n = len(terms)
    directions = defaultdict(list)
    for row in ordered:
        source = row["tag"][-1]
        target = row["pair"].replace(source, "")
        directions[source + ">" + target].append(row["contrast"])
    stats = {
        "rows": len(rows),
        "real": len(real),
        "matched": n,
        "real_exclusions": dict(Counter(row["real"] for row in rows if row["real"] != "ok")),
        "sham_exclusions": dict(Counter(row["sham"] for row in real if row["sham"] != "ok")),
        "base_sum": sum(int(row["base"]) for row in matched),
        "cue_sum": sum(int(row["cue"]) for row in matched),
        "gain_sum": sum(int(row["gain"]) for row in matched),
        "earlier_gain_sum": sum(row["earlier"] for row in matched),
        "contrast_sum": sum(terms),
        "contrast_median_twice": terms[(n - 1) // 2] + terms[n // 2],
        "signs": sign_counts(terms),
        "at_least_one": sum(value >= UNIT for value in terms),
        "directions": {
            label: [len(values), sum(values), sign_counts(values)]
            for label, values in sorted(directions.items())
        },
        "max_case": case(ordered[0]),
        "min_case": next(case(row) for row in ordered if row["contrast"] == terms[-1]),
    }
    stats.update(deletion_summary(ordered))
    if date in {"sw19_255", "sw19_259"}:
        limits = (stats["below_one"], stats["nonpositive"])
        count = n - 1 if None in limits else max(limits)
        stats["top_deleted"] = [case(row) for row in ordered[:count]]
    return stats


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else INPUT
    output = {date: summarize(date, rows) for date, rows in load(path).items()}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
