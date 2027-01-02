"""Recheck W02 after removing dates or wearers and refitting grouped forecasts."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import combinations, product
from typing import NamedTuple
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REV = "3d749ffcf755198fb6b6b0b00b461e9de643bb25"
PINS = {
    "discoveries/dive.md": "7bf9b2d74933eba548fa1de771dcd0c9164a2ae364afddfcaafd329f2047ee68",
    "experiments/dive-events.csv": "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429",
    "experiments/dive_conditional.py": "00f7d9e185cd7a9f48c7e522de7c2c900de37d9e0116fdd7b9ed03c00d0022f0",
    "experiments/w02-whale-plan.md": "bf79b97c478a722971f50d7927744d17ea0c06acfee94b22d25a641980e3615c",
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


class Trip(NamedTuple):
    row: int
    date: str
    tag: str
    wearer: str
    block: str
    fast: int
    down: int
    away: int


def inputs(files):
    rows = list(csv.DictReader(StringIO(files["experiments/dive-events.csv"])))
    require("FORK wore sw078a, sw085a and sw090b" in files["experiments/w02-whale-plan.md"]
            and "12 tags were worn by **10 whales**" in files["discoveries/dive.md"], "Roster")
    repeat = {"sw078a", "sw085a", "sw090b"}
    days = {r["date"] for r in rows if r["tag"] in repeat}
    out = []
    for r in rows:
        day, tag = r["date"], r["tag"]
        out.append(Trip(int(r["dialogue_row"]), day, tag, "FORK" if tag in repeat else tag,
                        "linked" if day in days else day, int(r["fast"]), int(r["descending"]),
                        int(r["away"])))
    require(len(out) == len({r.row for r in out}) == 45 and len(days) == 3, "Development table")
    return out


def train(rows):
    # Each observation updates one movement cell and one movement/sound cell.
    cells = Counter()
    for r in rows:
        for f in (None, r.fast):
            cells[r.down, f, r.away] += 1
    return cells


def predict(cells, d, f):
    yes, no = cells[d, f, 1], cells[d, f, 0]
    hard = d if yes == no else int(yes > no)
    support = yes+no
    if not support and f is not None:
        yes, no = cells[d, None, 1], cells[d, None, 0]
    return hard, F(yes+1, yes+no+2), support


def validate(rows, field="block"):
    groups = defaultdict(list)
    for r in rows:
        groups[getattr(r,field)].append(r)
    require(len(groups) > 1, "Need two folds")
    sizes = Counter(r.date for r in rows)
    errors = [[], []]
    brier = [F(0), F(0)]
    support = {}
    for key, test in groups.items():
        training = [r for r in rows if getattr(r, field) != key]
        if field == "block":
            for axis in ("date","wearer"):
                require({getattr(r,axis) for r in training}.isdisjoint(
                    getattr(r,axis) for r in test), "Fold overlap")
        cells = train(training)
        for r in test:
            for j, fast in enumerate((None, r.fast)):
                hit, p, n = predict(cells, r.down, fast)
                if hit != r.away:
                    errors[j].append(r.row)
                brier[j] += (p-r.away)**2 / sizes[r.date] / len(sizes)
                if j and r.fast != r.down:
                    support[r.row] = n
    return dict(misses=[sorted(e) for e in errors], brier=brier,
                gain=brier[0]-brier[1], disagreement_cell_sizes=support)


def printable(result):
    return {**result, "gain":float(result["gain"]), "brier":list(map(float,result["brier"]))}


def comparison(value):
    return "better" if value > 0 else "worse" if value < 0 else "tie"


def subsets(rows, field):
    labels = sorted({getattr(r,field) for r in rows})
    fixed, fitted, prob = Counter(), Counter(), Counter()
    first, singles = {}, {}
    for k in range(len(labels)):
        for omitted in combinations(labels,k):
            retained = [r for r in rows if getattr(r,field) not in omitted]
            fixed[comparison(sum((r.fast == r.away) - (r.down == r.away) for r in retained))] += 1
            if len({r.block for r in retained}) < 2:
                prob["unavailable"] += 1
                continue
            check = validate(retained)
            m, j = check["misses"]
            fitted[comparison(len(m)-len(j))] += 1
            sign = comparison(check["gain"])
            prob[sign] += 1
            first.setdefault(sign, dict(removed=k, example=omitted, remaining=len(retained)))
            if k == 1:
                singles[omitted[0]] = printable(check)
    return dict(fixed_sound_vs_descent=fixed, fitted_joint_vs_motion=fitted,
                joint_probability_vs_motion=prob, first=first, single_deletions=singles)


def exchange(rows):
    slots = defaultdict(list)
    for r in rows:
        slots[r.tag, r.down].append(r)
    choices = [list(combinations([r.row for r in group], sum(r.fast for r in group)))
               for group in slots.values()]
    observed = validate(rows)["gain"]
    gains = Counter()
    for assignment in product(*choices):
        fast = set().union(*assignment)
        trial = [r._replace(fast=int(r.row in fast)) for r in rows]
        gains[validate(trial)["gain"]] += 1
    return dict(at_least=sum(n for g,n in gains.items() if g >= observed),
                arrangements=gains.total(), distribution={str(g):n for g,n in gains.items()})


def later(rows, report):
    # Post hoc aggregate illustration. Use only the four published cells,
    # never infer date-level or individual records for these 18 trips.
    require(all(s in report for s in ("7 of 7", "slower ones 4 of 4", "fast 2 of 2 away",
            "slower 0 of 5", "16 of 18", "14 of 18", "0.86 and 0.82")), "Later totals")
    cells = [(1,1,1,7), (0,1,1,4), (1,0,1,2), (0,0,0,5)]
    result = {}
    for label, sample in [("all",rows), ("no_FORK",[r for r in rows if r.wearer != "FORK"]),
                          ("no_linked",[r for r in rows if r.block != "linked"]),
                          ("no_March_31",[r for r in rows if r.date != "2015-03-31"])]:
        fit = train(sample)
        hits = [sum(n for f,d,y,n in cells if predict(fit,d,f if joint else None)[0] == y)
                for joint in (False,True)]
        result[label] = dict(training=len(sample), hits=hits,
                             fast_below_cutoff_training=[fit[0,1,1],fit[0,1,0]])
    return result


def run(files):
    rows = inputs(files)
    audit = validate(rows, "date")
    require(audit["misses"] == [[232,2472],[514,2472]] and
            [round(float(x),5) for x in audit["brier"]] == [0.03190,0.01761], "Reference scores")
    keep = [r for r in rows if r.row not in {2100,2152}]
    return dict(fixed_hits=[sum(r.fast == r.away for r in rows), sum(r.down == r.away for r in rows)],
                reference=printable(audit), grouped=printable(validate(rows)), exchange=exchange(rows),
                subsets={key:subsets(rows,key) for key in ("date","wearer","block")},
                disputed_removed=printable(validate(keep)), disputed_exchange=exchange(keep),
                later_margin_replay=later(rows, files["discoveries/dive.md"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory of pinned inputs instead of Git")
    args = parser.parse_args()
    try:
        result = run(snapshot(args.snapshot))
        print(json.dumps(dict(revision=REV, **result), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
