"""Audit coincident marks in five-click prefixes on one recorder."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import fmean


DEV = dict(zip(
    "106a 114b 119b 061b 078a 085a 090a".split(),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
     "2015-03-19", "2015-03-26", "2015-03-31"),
))
TRANSFER = {"103a": "2016-04-12"}
SHIFTS = (-50, -40, -30, -20, -10, 10, 20, 30, 40, 50)
WIDTHS = (1, 2, 5)
HERE = Path(__file__).parent
INPUTS = ("S01/sperm-whale-dialogues.csv",
          "S19A/dswp-2014-2016-retagged-maor-2025.csv")


def check_input(path, name):
    entries = [line.split() for line in (HERE / "inputs.sha256").read_text().splitlines()]
    if [hashlib.sha256(path.read_bytes()).hexdigest(), name] not in entries:
        raise ValueError(f"Unexpected version of {name}")


def read(path, tags):
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as infile:
        for line, row in enumerate(csv.DictReader(infile), 2):
            rec = row["REC"]
            if rec[2:6] not in tags:
                continue
            start = Decimal(row["TsTo"]) * 1000
            role = int(row["Whale"])
            count = int(row["nClicks"])
            gaps = [Decimal(row[f"ICI{i}"]) * 1000 for i in range(1, min(count, 5))]
            prefix = tuple(accumulate([start, *gaps])) if len(gaps) == 4 and min(gaps) > 0 else ()
            recs[rec].append((start, line, role, prefix))
    return recs


def match(a, b, width, shift):
    """Match by finding an augmenting path for each mark on the left."""
    edges = [[j for j, u in enumerate(b) if (i or j) and abs(t - u - shift) <= width]
             for i, t in enumerate(a)]
    assigned = {}

    def augment(i, visited):
        for j in edges[i]:
            if j in visited:
                continue
            visited.add(j)
            if j not in assigned or augment(assigned[j], visited):
                assigned[j] = i
                return True
        return False

    return sum(augment(i, set()) for i in range(5))


def pair_counts(a, b):
    return [[match(a, b, width, shift) for shift in (0, *SHIFTS)] for width in WIDTHS]


def build(path, tags, published_rows):
    data = read(path, tags)
    raw = {}
    pairs = []
    gates = Counter()
    for rec, rows in sorted(data.items()):
        rows.sort()
        ties = Counter(row[0] for row in rows)
        raw.update((row[1], (rec, row)) for row in rows)
        for a, b in pairwise(rows):
            lag = b[0] - a[0]
            if a[2] <= 0 or b[2] <= 0 or a[2] == b[2]:
                gates["role"] += 1
            elif lag > 250:
                gates["lag"] += 1
            elif ties[a[0]] >= 3 or ties[b[0]] >= 3:
                gates["three_way_tie"] += 1
            elif not a[3] or not b[3]:
                gates["prefix"] += 1
            else:
                gates["eligible"] += 1
                pairs.append([tags[rec[2:6]], rec, a[1], b[1], float(lag), pair_counts(a[3], b[3])])
    w03 = []
    for rec, first, second, lag, joint in published_rows:
        first_rec, a = raw[first]
        second_rec, b = raw[second]
        if rec != first_rec or rec != second_rec or abs((b[0] - a[0]) - Decimal(lag)) > Decimal("0.001"):
            raise ValueError(f"Published row alignment failed for {first}/{second}")
        counts = pair_counts(a[3], b[3]) if a[3] and b[3] else None
        w03.append([rec, first, second, float(lag), joint, counts])
    return {"gates": dict(gates), "recs": len(data), "rows": len(raw),
            "pairs": pairs, "w03": w03}


def summarize(panel, tags):
    summaries = {}
    for width_index, width in enumerate(WIDTHS):
        dates = {}
        for date in tags.values():
            obs = [p[-1][width_index] for p in panel["pairs"] if p[0] == date]
            n = len(obs)
            actual = [sum(c[0] == 0 for c in obs), sum(c[0] == 1 for c in obs),
                      sum(c[0] >= 2 for c in obs)]
            shifted = [sum(c[i] >= 2 for c in obs) for i in range(1, len(SHIFTS) + 1)]
            dates[date] = {"n": n, "actual": actual, "shifted": shifted,
                           "difference": (actual[2] - fmean(shifted)) / n if n else None}
        represented = {date: v["difference"] for date, v in dates.items() if v["n"]}
        deletion = {date: fmean(x for d, x in represented.items() if date != d)
                    for date in represented} if len(represented) > 1 else {}
        summaries[str(width)] = {"dates": dates, "difference": fmean(represented.values())
                                 if represented else None, "omit_date": deletion}
    panel["summary"] = summaries
    primary = summaries["2"]
    n_dates = sum(v["n"] > 0 for v in primary["dates"].values())
    flagged_dates = sum(v["actual"][2] > 0 for v in primary["dates"].values())
    if tags == DEV:
        if len(panel["pairs"]) < 40 or n_dates < 4:
            panel["verdict"] = "inadequate support"
        elif (primary["difference"] >= 0.05 and flagged_dates >= 2 and
              min(primary["omit_date"].values()) > 0):
            panel["verdict"] = "material excess"
        else:
            panel["verdict"] = "miss"
    w03 = panel["w03"]
    panel["w03_summary"] = {
        group: {
            "all": [sum(bool(p[4]) for p in rows), len(rows)],
            "unassessable": [[p[1], p[2]] for p in rows if p[-1] is None],
            "assessable": [sum(bool(p[4]) for p in rows if p[-1] is not None),
                           sum(p[-1] is not None for p in rows)],
            "after": [sum(bool(p[4]) for p in rows if p[-1] is not None and p[-1][1][0] < 2),
                      sum(p[-1] is not None and p[-1][1][0] < 2 for p in rows)],
        }
        for group, rows in (("near", [p for p in w03 if p[3] <= 250]),
                            ("far", [p for p in w03 if p[3] > 250]))
    }
    return panel


def run(build_panel=build, verify=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with (HERE / "paired-starts.csv").open(newline="", encoding="utf-8") as file:
        published = [(row["recording"], int(row["earlier"]), int(row["later"]),
                      row["lag_ms"], int(row["both_split"]))
                     for row in csv.DictReader(file) if row["earlier"].isdigit()]
    result = {}
    for index, (path, tags) in enumerate(((args.dialogues, DEV), (args.retagged, TRANSFER))):
        check_input(path, INPUTS[index])
        name = INPUTS[index].split("/")[0]
        panel = summarize(build_panel(path, tags, published if index == 0 else []), tags)
        if verify is not None:
            verify(panel, tags)
        result[name] = panel
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8", newline="\n")
    else:
        print(output, end="")


if __name__ == "__main__":
    run()
