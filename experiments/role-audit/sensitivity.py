"""Post-review sensitivity. No insertions, quotas or forced questions here."""

import argparse
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graph import minimal

SCREEN = Path(__file__).with_name("screen.json")


def conflict(rows, flips):
    """Test only new W pairs, after making every edit in this clip."""
    from score import T

    for a in rows:
        if a.wearer or a.index not in flips:
            continue
        for b in rows:
            if a.index == b.index or b.wearer == (b.index in flips):
                continue
            if abs(a.start - b.start) <= T or max(a.start, b.start) < min(
                a.clicks[-1], b.clicks[-1]
            ):
                return True
    return False


def cover(pairs):
    """Exact free cover of a small residual graph, after mandatory singles."""
    if not pairs:
        return 0
    neighbors = defaultdict(set)
    for i, j in pairs:
        neighbors[i].add(j)
        neighbors[j].add(i)

    def take(vertices):
        return len(vertices) + cover([e for e in pairs if vertices.isdisjoint(e)])

    for adjacent in neighbors.values():
        if len(adjacent) == 1:  # A leaf can always be replaced by its neighbor.
            return take(adjacent)
    v = max(neighbors, key=lambda i: len(neighbors[i]))
    return min(take({v}), take(neighbors[v]))


def compare_priority(path, clips, listed):
    """Optional exact join by clip and worksheet row. Never emit the key."""
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    calls = {(k, r.sheet_row): r.index for k, seq in clips.items() for r in seq}
    flags = {(r["clip"], int(r["sheet_row"])): r["crosses_below"] for r in rows}
    if (
        len(rows) != len(flags)
        or flags.keys() != calls.keys()
        or set(flags.values()) - {"0", "1"}
    ):
        raise ValueError("inconsistent T-3814 worksheet roster")
    matched = {i for k, i in calls.items() if flags[k] == "1"}
    if matched != minimal(listed)[0]:
        raise ValueError("T-3814 and T-4097 targets differ")
    print("T-3814 targets matched:", len(matched), "among", len(rows), "rows")


def anonymous(failures):
    """Drop all clip and worksheet identifiers. Only graph incidence matters."""
    singles, pairs = minimal(failures)
    degree = Counter(i for edge in pairs for i in edge)
    ids = {v: i for i, v in enumerate(sorted(degree, key=lambda v: (-degree[v], v)))}
    edges = sorted(sorted(ids[v] for v in e) for e in pairs)
    return {"singles": len(singles), "pairs": edges}


def verify_screen(graph):
    pairs = graph["pairs"]
    assert type(graph["singles"]) is int and graph["singles"] == 10 and len(pairs) == 341
    assert sorted(set(map(tuple, pairs))) == list(map(tuple, pairs))
    assert all(type(i) is int and type(j) is int and 0 <= i < j < 91 for i, j in pairs)
    assert {v for edge in pairs for v in edge} == set(range(91))
    remaining = cover(pairs)
    assert remaining == 25
    print(
        "Screened graph:",
        graph["singles"],
        "mandatory +",
        remaining,
        "more to cover pairs = 35",
    )


def run(data, priority):
    from score import day, models, read, training
    from stream import classify, edits, face, total

    train, clips, ends = read(data)
    x, all_days = training(train)
    _, kept = training(train, "sw061b")
    print(
        "2 March, windows and returns",
        *(all_days[k] - kept[k] for k in ("covered", "positive")),
    )
    scores, *_ = classify(clips, ends, models(x))
    groups, families = face(clips, scores)
    if priority:
        compare_priority(priority, clips, families[0])
    print("Clip 7 on 23 May, last mark", scores["sw143a_Coda_7", ()][0].report())
    one = "sw143a_Coda_1"
    for j, name in enumerate(("listed", "file")):
        gains = []
        for row in clips[one]:
            if (row.index,) in families[j]:
                change = total(
                    scores[rec, (row.index,) if rec == one else ()][j]
                    for rec in clips
                    if day(rec) == day(one)
                )
                gains.append(change.report()["gain"])
        print("Clip 1", name, "single-edit gains below threshold", sorted(gains))

    # Precompute local failures of the timing screen. A second edit can
    # remove an apparent conflict, so never filter individual vertices first.
    location = {r.index: name for name, rows in clips.items() for r in rows}
    rejected = {
        (name, e)
        for name, rows in clips.items()
        for e in edits(r.index for r in rows)
        if conflict(rows, e)
    }
    valid = set()
    for e in edits(groups):
        local = defaultdict(list)
        for i in e:
            local[location[i]].append(i)
        if all((k, tuple(v)) not in rejected for k, v in local.items()):
            valid.add(e)
    assert len(valid) == 47367 and len(valid & families[2]) == 3075
    print("Allowed assignments", len(valid))
    graph = anonymous(valid & families[2])
    assert graph == json.loads(SCREEN.read_text()), "screened graph changed"
    for label, failures in zip(("listed", "file", "both"), families, strict=True):
        bad = failures & valid
        singles, pairs = minimal(bad)
        print(
            label,
            len(bad),
            "failures",
            len(singles),
            "singles",
            len(pairs),
            "pairs",
            len(singles) + cover(pairs),
            "checks at zero risk",
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("keep assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, help="also reconstruct from the 35 originals")
    cli.add_argument("--priority", type=Path, help="T-3814 private priority CSV, optional")
    args = cli.parse_args()
    if args.priority and not args.data:
        cli.error("--priority requires --data")
    verify_screen(json.loads(SCREEN.read_text()))
    if args.data:
        run(args.data, args.priority)
