"""Independent check of nominal B rosters, arm counts and disjoint matches."""
from bisect import bisect
from collections import defaultdict
from decimal import Decimal as D
from functools import cache
from hashlib import file_digest
from itertools import combinations, groupby
from pathlib import Path
from statistics import median
import json
import sys

# Offset and group bounds are taken directly from the frozen plan.
RECORDS = (
    ("2002-09-11", "sw02_254", "abc", "40164 37731 38055", "-Infinity Infinity"),
    ("2014-04-29", "sw14_119", "ab", "0 1870.17", "-Infinity Infinity"),
    ("2015-03-02", "sw15_061", "bc", "0 3833.84", "-Infinity Infinity"),
    ("2015-03-19", "sw15_078", "abc", "0 1224.22 2466.84", "-Infinity 18782.84"),
    ("2015-03-19", "sw15_078", "cd", "2466.84 3053.39", "18842.84 Infinity"),
    ("2015-04-01", "sw15_091", "ab", "0 2011.47", "-Infinity Infinity"),
    ("2018-05-20", "sw18_140", "ab", "0 2093.46", "-Infinity Infinity"),
    ("2021-08-03", "sw21_215", "ab", "0 13570.05", "-Infinity Infinity"),
)
DELAY = D("0.2")
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def read_marks(path):
    selected = {prefix+suffix for _, prefix, suffixes, _, _ in RECORDS for suffix in suffixes}
    rows = {tag: [] for tag in selected}
    with path.open("rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != SHA:
            raise ValueError("input has wrong checksum")
    with path.open("r", encoding="ascii") as handle:
        next(handle)
        for line in handle:
            _, time, tag, depth = line.rstrip().split(" ")
            tag = tag.strip('"')
            if tag in selected:
                rows[tag].append((D(time), D(depth) if depth != "NA" else None))
    return rows


def open_runs(marks, offset):
    rows = sorted(marks, key=lambda row: row[0])
    unique = [next(group) for _, group in groupby(rows, key=lambda row: row[0])]
    distinct = [t for t, _ in unique]
    out = []
    for j, (time, depth) in enumerate(unique):
        left = time - distinct[j-1] if j else D("Infinity")
        right = distinct[j+1] - time if j+1 < len(unique) else D("Infinity")
        if min(left, right) > DELAY:
            common = time+offset
            if not out or common - out[-1][-1][0] >= 480:
                out.append([])
            out[-1].append((common, depth))
    return out


def at_depth(run, cutoff):
    medians = []
    for start, stop in ((cutoff-20, cutoff), (cutoff-80, cutoff-60)):
        depths = [z for time, z in run if start <= time <= stop and z is not None]
        if len(depths) < 3:
            return False
        medians.append(median(depths))
    recent, previous = medians
    return recent >= 200 and previous-recent <= 30


def companion_state(sets, cutoff, issue, receiver_start, bounds, gulf):
    firsts = [run[0][0] for run in sets]
    k = bisect(firsts, cutoff)-1
    if k <= 0:
        return None
    run = sets[k]
    visible = [(time, z) for time, z in run if time <= cutoff]
    start = run[0][0]
    last, z = visible[-1]
    lag = start-receiver_start
    if not 180 <= abs(lag) < 900 or start < bounds[0] or issue > bounds[1]:
        return None
    if (gulf and last < 55200) or last-start < 600 or z is None or z < 100:
        return None
    if sum(time >= last-20 for time, _ in visible) < 3:
        return None
    if 480 <= cutoff-last < 540:
        return "gap", lag > 0
    if sum(time >= cutoff-20 for time, _ in visible) >= 3:
        return "active", lag > 0
    return None


def best_pairs(comparisons, exact):
    # Build edges by comparing opposite-state records, then bound and search
    # feasible edge subsets. This handles one bout appearing in both arms.
    edges = defaultdict(set)
    for (b, a, bout1, age1, sign1, state1), (bb, aa, bout2, age2, sign2, state2) in combinations(comparisons, 2):
        if (b, a) != (bb, aa) or bout1 == bout2 or state1 == state2:
            continue
        if exact and (age1, sign1) != (age2, sign2):
            continue
        edges[b].add(tuple(sorted((bout1, bout2))))
    total = 0
    for candidates in edges.values():
        @cache
        def feasible(remaining, needed):
            if needed == 0:
                return True
            if len({node for edge in remaining for node in edge}) < 2*needed:
                return False
            first, *others = remaining
            return feasible(tuple(e for e in others if not set(e).intersection(first)), needed-1) or feasible(tuple(others), needed)

        top = len({node for edge in candidates for node in edge})//2
        total += next(k for k in range(top, -1, -1) if feasible(tuple(sorted(candidates)), k))
    return total


def replay(rows):
    landmarks = defaultdict(set)
    counts = defaultdict(int)
    comparisons = defaultdict(list)
    for date, prefix, suffixes, shifts, limits in RECORDS:
        gulf = date == "2002-09-11"
        lower, upper = map(D, limits.split())
        offsets = dict(zip(suffixes, map(D, shifts.split())))
        bouts = {tag: open_runs(rows[prefix+tag], offset) for tag, offset in offsets.items()}
        for tag, runs in bouts.items():
            for i, run in enumerate(runs[1:], start=1):
                start = run[0][0]
                next_start = runs[i+1][0][0] if i+1 < len(runs) else D("Infinity")
                for age in range(5, 61):
                    issue = start+age*60
                    cutoff = issue-DELAY
                    if start < lower or issue > upper or (gulf and issue < 55200):
                        continue
                    if cutoff >= next_start or not at_depth(run, cutoff):
                        continue
                    local_start = start-offsets[tag]
                    landmarks[date].add((tag, local_start))
                    counts[date] += 1
                    for other, companion in bouts.items():
                        if other == tag:
                            continue
                        state = companion_state(companion, cutoff, issue, start, (lower, upper), gulf)
                        if state is not None:
                            comparisons[date].append((tag, other, local_start, age, state[1], state[0]))
    return {
        date: [
            counts[date], len(landmarks[date]),
            sum(row[-1] == "gap" for row in comparisons[date]),
            sum(row[-1] == "active" for row in comparisons[date]),
            len({(row[0], row[2]) for row in comparisons[date]}),
            best_pairs(comparisons[date], False), best_pairs(comparisons[date], True),
        ]
        for date, *_ in RECORDS
    }


if __name__ == "__main__":
    found = replay(read_marks(Path(sys.argv[1])))
    print(json.dumps(found, indent=2, sort_keys=True))
    # Published nominal counts. These numbers are checked after full replay.
    expected = {
        "2002-09-11": [422, 16, 1, 334, 9, 1, 0],
        "2014-04-29": [302, 12, 0, 61, 4, 0, 0],
        "2015-03-02": [266, 11, 0, 75, 4, 0, 0],
        "2015-03-19": [880, 33, 1, 103, 6, 0, 0],
        "2015-04-01": [313, 14, 1, 73, 6, 1, 0],
        "2018-05-20": [444, 16, 0, 117, 6, 0, 0],
        "2021-08-03": [362, 16, 1, 83, 6, 1, 0],
    }
    if found != expected:
        raise RuntimeError(f"independent recount differs from published counts: {found!r}")
    print("Independent reconstruction reproduces the published nominal counts.")
    if len(sys.argv) > 2:
        reported = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))
        fields = ("gap", "active", "bouts", "broad", "exact")
        main = {
            date: [reported[date]["screens"]["B eligible"], reported[date]["roster_bouts"],
                   *[reported[date]["nominal"][name] for name in fields]]
            for date in found
        }
        if found != main:
            raise RuntimeError(f"independent recount differs: {found!r} != {main!r}")
        print("Independent B roster, labels and disjoint comparisons agree.")
