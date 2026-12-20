"""After prefix analysis, join the two masked tables to the old decisions and compare common coverage."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def key(row):
    return row["file"], row["b"], row["a"]


def counts(rows):
    strong = [r for r in rows if int(r["strong"] or 0)]
    tested = [r for r in rows if r["reason"] == "tested"]
    early = [r for r in tested if float(r["phase"]) < 0.5]
    half = [r for r in early if float(r["all_50"]) > 0.5]
    late = [r for r in tested if float(r["all_50"]) > 0.75]
    return [len(g) for g in [rows, strong, tested, early, half, late]]


def both_detectors(row):
    # The auxiliary detector takes its noise floor from the previous 100 ms.
    if not row["gate_ms"]:
        return False
    lo, _, _, hi = map(int, row["b"].split())
    radius = 100 * int(row["gate_ms"])
    return lo - radius >= 10000 and hi + radius + 3800 < int(row["block_end"])


def compare(folder, view):
    name = "buoy" if view == "B" else "second"
    original = records(folder / f"test-{name}-40-cases.csv")
    active = {
        key(r): r["status"] for r in original if r["status"] != "before_cut" and float(r["issue_s"]) <= 180
    }
    numbers = {}
    if view == "B":
        scored = [r for r in original if r["status"] == "scored"]
        order = map(int, (HERE / "case-order.txt").read_text().split())
        numbers = {key(scored[k]): i for i, k in enumerate(order, 1)}
    print(view, "active", len(active), dict(Counter(active.values())))
    groups = defaultdict(dict)
    for r in records(folder / f"prior-{view}.csv"):
        group = groups[int(r["n"]), int(r["shift"])]
        assert key(r) not in group
        group[key(r)] = r
    assert len(groups) == 8 and all(set(g) == set(active) for g in groups.values())
    for n in (4, 3):
        primary = groups[n, 0]
        real = list(primary.values())
        print(view, n, "early among active", sum(float(r["phase"]) < 0.5 for r in real))
        if n == 4:
            print(view, "both detectors", counts([r for r in real if both_detectors(r)]))
        for day in sorted({r["day"] for r in real}):
            print(view, n, day, counts([r for r in real if r["day"] == day]))
        shared, displaced = [], []
        for (length, shift), sample in groups.items():
            if length == n and shift:
                for k, r in sample.items():
                    # Zero paths still counts as a fully searched band.
                    if r["broad"] != "" and primary[k]["broad"] != "":
                        shared.append(primary[k])
                        displaced.append(r)
        print(view, n, "paired coverage/strong/tested/early/half/late", counts(shared), counts(displaced))
        flags = [r for r in real if r["all_50"] and float(r["phase"]) < 0.5 < float(r["all_50"])]
        used = set()
        disjoint = 0
        for r in sorted(flags, key=lambda x: (x["file"], int(x["b"].split()[-1]))):
            marks = {(r["file"], m) for m in (r["b"] + " " + r["a"]).split()}
            if not marks & used:
                used.update(marks)
                disjoint += 1
        print(
            view, n, "flags", len(flags), "greedy nonoverlap", disjoint, Counter(active[key(r)] for r in flags)
        )
        print(view, n, "previously unscored flags", [r["day"] for r in flags if active[key(r)] != "scored"])
        if numbers:
            for k, i in numbers.items():
                if i in (55, 211, 241, 354):
                    r = primary[k]
                    print(n, "case", i, r["reason"], r["all_50"], r["two_50"], r["one_50"])


if __name__ == "__main__":
    for letter in "BC":
        compare(Path(sys.argv[1]), letter)
