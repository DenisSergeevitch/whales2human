"""Independent exact-rational recount of the spectral annotation audit."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

VIEWS = dict(zip(
    "sw106a sw114b sw119b sw061b sw078a sw085a sw090a".split(),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"),
))
APRIL = {"apr", "אפריל", "4", "04"}
MARCH = {"mar", "מרץ", "3", "03"}
TOL = Fraction(1, 500)
WIDTH = 2 * TOL


def q(string):
    try:
        return Fraction(string)
    except (ValueError, ZeroDivisionError):
        return None


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Release differs for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as source:
        data = csv.reader(source)
        names = next(data)
        return {i: dict(zip(names, row)) for i, row in enumerate(data, 2)}


def vector(table, i):
    row = table[i]
    size = q(row["nClicks"])
    first = q(row["TsTo"])
    if first is None or first < 0 or size is None or size < 1 or size.denominator != 1:
        return ()
    result = [first]
    for k in range(1, int(size)):
        gap = q(row.get(f"ICI{k}", ""))
        if gap is None or gap <= 0:
            return ()
        result.append(result[-1] + gap)
    return tuple(result)


def credit(row, side):
    tag_role = q(row["Whale"])
    if tag_role == 1 and (side or q(row["Focal"]) == 1):
        return 1
    if tag_role and tag_role > 1 and tag_role.denominator == 1 and (side or q(row["Focal"]) == 0):
        return 2
    return 0


def tag_rows(table, side):
    selected = defaultdict(list)
    for i, row in table.items():
        tag = row["REC"].strip()[:6] if side else row["Tag"].strip()
        if tag not in VIEWS:
            continue
        if not side:
            day, month, year = row["Date"].strip().casefold().split("-")
            month_number = "04" if month in APRIL else "03" if month in MARCH else "00"
            if f"{year}-{month_number}-{day.zfill(2)}" != VIEWS[tag]:
                continue
        selected[tag].append(i)
    return selected


def coincident(a, b):
    return (len(a) == len(b) and len(a) >= 3
            and all(-TOL <= x-y <= TOL for x, y in zip(a, b))
            and all(abs((a[k]-a[k-1]) - (b[k]-b[k-1])) <= TOL for k in (1, 2)))


def linking(left, right):
    by_time = sorted((v[0], i) for i, v in right.items() if len(v) >= 3)
    times = [t for t, _ in by_time]
    edges = {}
    for i, a in left.items():
        if len(a) >= 3:
            lo, hi = bisect_left(times, a[0]-TOL), bisect_right(times, a[0]+TOL)
            edges[i] = [j for _, j in by_time[lo:hi] if coincident(a, right[j])]
    incoming = Counter(j for found in edges.values() for j in found)
    return {i: js[0] for i, js in edges.items() if len(js) == 1 and incoming[js[0]] == 1}, edges


def linked_flanks(i, j, rec, vectors, links):
    low = min(vectors[0][i][0], vectors[1][j][0])
    high = 10 + max(vectors[0][i][-1], vectors[1][j][-1])
    pre = []
    post = False
    for a, b in links.items():
        same_left, same_right = rec[0][a] == rec[0][i], rec[1][b] == rec[1][j]
        if not same_left and not same_right:
            continue
        x, y = vectors[0][a], vectors[1][b]
        if not (same_left and same_right):
            if x[0] <= high and x[-1] >= low or y[0] <= high and y[-1] >= low:
                return None
            continue
        end = max(x[-1], y[-1])
        if end < low:
            pre.append((-end, a, b))
        if min(x[0], y[0]) > high:
            post = True
    return min(pre)[1:] if post and pre and rec[0][i] and rec[1][j] else None


def clip_status(cue, before, section, roles, starts, ends):
    stop = ends[cue]
    if stop is None or any(starts[i] is None for i in section):
        return "ambiguous", {}
    usable = [i for i in section if roles[i] != 1 and starts[i] < stop]
    found = {i: min(ends[i] - starts[cue], stop - starts[i]) for i in usable
             if roles[i] == 2 and ends[i] is not None and ends[i] > starts[cue]}
    if found:
        return "overlap", found
    uncertain = any((ends[i] is None and starts[i] >= starts[before])
                    or (roles[i] == 0 and ends[i] is not None and ends[i] > starts[cue])
                    for i in usable)
    return ("ambiguous" if uncertain else "clean"), found


def successor(end, section, roles, starts):
    deadline = end + 10
    if any(starts[i] is None for i in section):
        return "ambiguous", None
    other_starts = sorted((starts[i], i) for i in section if roles[i] == 2)
    after = [(t, i) for t, i in other_starts if t > end]
    if any(end-TOL <= t <= end+TOL for t, _ in other_starts):
        return "ambiguous", None
    cap = min(deadline, after[0][0]) if after else deadline
    if any(roles[i] == 0 and end < starts[i] <= cap for i in section):
        return "ambiguous", None
    if not after or after[0][0] > deadline + TOL:
        return "unobserved", None
    t, i = after[0]
    if t >= deadline-TOL or any(other_t <= min(t+TOL, deadline) for other_t, _ in after[1:]):
        return "ambiguous", None
    return "observed", i


def distinct_split(anchor, vectors, sections):
    def paths(joined, rows):
        cursor = len(joined)
        if cursor == len(anchor):
            if coincident(anchor, joined):
                yield None
            return
        for i in rows:
            piece = vectors[i]
            if not piece or len(piece) >= len(anchor) or (joined and piece[0] <= joined[-1]):
                continue
            remaining = anchor[cursor:cursor+len(piece)]
            if len(remaining) == len(piece) and all(abs(x-y) <= TOL for x, y in zip(remaining, piece)):
                yield from paths(joined + piece, rows)

    num = 0
    for rows in sections.values():
        candidates = [i for i in rows if vectors[i] and anchor[0]-TOL <= vectors[i][0] <= anchor[-1]+TOL]
        for _ in paths((), candidates):
            num += 1
            if num > 1:
                return False
    return num == 1


def definitely_changed(overlap, hits, starts, ends, roles, rec, cross, rev, cues):
    if sorted(overlap) != ["clean", "overlap"]:
        return False
    blocked = overlap.index("overlap")
    clear = 1 - blocked
    link = (cross, rev)[blocked]
    cue = cues[clear]
    for i, margin in hits[blocked].items():
        j = link.get(i)
        if (margin > WIDTH and j is not None and rec[clear][j] == rec[clear][cue]
                and roles[clear][j] == 2 and ends[clear][j] is not None
                and max(starts[clear][j]-ends[clear][cue], starts[clear][cue]-ends[clear][j]) > WIDTH):
            return True
    return False


def recount(paths):
    retag = read(paths[0], "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    spectral = read(paths[1], "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    s01 = read(paths[2], "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    counts = Counter(x["codaNUM2018"].strip() for x in retag.values())
    labels = defaultdict(list)
    for x in spectral.values():
        labels[x["codanum"].strip()].append(x)
    tables = (retag, s01)
    streams = [tag_rows(table, s) for s, table in enumerate(tables)]
    core = {}
    for tag, day in VIEWS.items():
        rows = [stream[tag] for stream in streams]
        sections = [defaultdict(list), defaultdict(list)]
        for side in (0, 1):
            for i in rows[side]:
                sections[side][tables[side][i]["REC"].strip()].append(i)
        vectors = [{i: vector(table, i) for i in indexes} for table, indexes in zip(tables, rows)]
        rec = [{i: table[i]["REC"].strip() for i in indexes} for table, indexes in zip(tables, rows)]
        starts = [{i: q(table[i]["TsTo"]) for i in indexes} for table, indexes in zip(tables, rows)]
        for side in (0, 1):
            starts[side] = {i: t if t is not None and t >= 0 else None for i, t in starts[side].items()}
        roles = [{i: credit(table[i], side) for i in rows[side]} for side, table in enumerate(tables)]
        dur = {i: q(retag[i]["Duration"]) for i in rows[0]}
        marked = [{i: v[-1] if v else None for i, v in side.items()} for side in vectors]
        ends = [{i: starts[0][i] + dur[i] if starts[0][i] is not None and dur[i] and dur[i] > 0
                 else None for i in rows[0]}, marked[1]]
        cross, edges = linking(*vectors)
        rev = {j: i for i, j in cross.items()}
        for i in rows[0]:
            key = retag[i]["codaNUM2018"].strip()
            entries = labels.get(key, [])
            manual = {x["handv"] for x in entries if x["focal"].strip().casefold() == "true"
                      and x["handv"] in ("a", "i")}
            if not manual:
                continue
            record = core[i] = {"date": day, "label": next(iter(manual)) if len(manual) == 1 else "?"}
            if len(entries) != 1 or counts[key] != 1 or not key:
                record["stage"] = "duplicate_key"
                continue
            if roles[0][i] != 1:
                record["stage"] = "not_wearer"
                continue
            if len(vectors[0][i]) < 3:
                record["stage"] = "incomplete_anchor"
                continue
            length = q(entries[0]["Duration"])
            if not length or length <= 0 or not dur[i] or dur[i] <= 0 or abs(length-dur[i]) > Fraction(1, 1000):
                record["stage"] = "duration_mismatch"
                continue
            record["stage"] = "eligible"
            if i not in cross:
                record["link"] = "ambiguous" if edges[i] else "unmatched"
                record["split"] = distinct_split(vectors[0][i], vectors[1], sections[1])
                continue
            j = cross[i]
            record["right"] = j
            if roles[1][j] != 1:
                record["link"] = "role_disagrees"
                continue
            flank = linked_flanks(i, j, rec, vectors, cross)
            if not flank:
                record["link"] = "unsupported"
                continue
            selection = (i, j)
            local = tuple(sections[s][rec[s][c]] for s, c in enumerate(selection))
            record["link"] = "supported"
            states = [clip_status(c, flank[s], local[s], roles[s], starts[s], ends[s])
                      for s, c in enumerate(selection)]
            overlap, identities = map(list, zip(*states))
            record["overlap"] = overlap
            record["final_click_overlap"] = clip_status(i, flank[0], local[0], roles[0], starts[0], marked[0])[0]
            record["verified_overlap_change"] = definitely_changed(overlap, identities, starts, ends, roles,
                                                                  rec, cross, rev, selection)
            outcomes = [successor(marked[s][c], local[s], roles[s], starts[s])
                        for s, c in enumerate(selection)]
            record["target"], record["target_rows"] = map(list, zip(*outcomes))
            a, b = record["target_rows"]
            record["target_agreement"] = "unresolved"
            if a is not None and b is not None:
                if cross.get(a) == b:
                    record["target_agreement"] = "same"
                    change = abs(starts[0][a] - marked[0][i] - starts[1][b] + marked[1][j])
                    assert change <= WIDTH
                    record["latency_difference_ms"] = float(1000 * change)
                elif abs(starts[0][a] - starts[1][b]) > WIDTH:
                    record["target_agreement"] = "changed"
                    x, y = rev.get(b), cross.get(a)
                    if x not in local[0] or y not in local[1]:
                        record["changed_target_link"] = "link_absent"
                    elif roles[0][x] != 2 or roles[1][y] != 2:
                        record["changed_target_link"] = "role_disagrees"
                    else:
                        record["changed_target_link"] = "both_nonwearer"
    return core


def primary_counts(core):
    total = Counter()
    dates = defaultdict(Counter)
    for case in core.values():
        cell = Counter({case["stage"]: 1})
        if case.get("link"):
            cell[case["link"]] += 1
        if case.get("link") == "supported":
            left, right = case["overlap"]
            first, second = case["target"]
            if case["verified_overlap_change"]:
                cell["verified_overlap_change"] += 1
            if case["target_agreement"] == "changed":
                cell["verified_target_change"] += 1
            if left == "clean" and first == "observed":
                cell["primary_denominator"] += 1
                if right == "clean" and second == "observed" and case["target_agreement"] == "same":
                    cell["primary_portable"] += 1
                elif case["verified_overlap_change"] or case["target_agreement"] == "changed":
                    cell["primary_verified_change"] += 1
                else:
                    cell["primary_unresolved"] += 1
        total.update(cell)
        dates[case["date"]].update(cell)
    return {"all": total, "dates": dates}


def self_test():
    cue = tuple(map(Fraction, ("10", "10.1", "10.2")))
    assert not linking({1: cue}, {2: cue, 3: cue})[0]
    assert linked_flanks(1, 2, ({1: "rec"}, {2: "rec"}), ({1: cue}, {2: cue}), {1: 2}) is None
    assert successor(cue[-1], [3, 4], {3: 2, 4: 2},
                     {3: q("11"), 4: q("11.001")}) == ("ambiguous", None)
    left = successor(cue[-1], [3], {3: 2}, {3: q("11")})
    right = successor(cue[-1], [4], {4: 2}, {4: q("12")})
    assert left == ("observed", 3) and right == ("observed", 4)
    starts = {1: cue[0], 2: q("9"), 3: q("10.15")}
    ends = {1: q("10.1"), 2: q("9.2"), 3: q("10.35")}
    assert clip_status(1, 2, [1, 2, 3], {1: 1, 2: 2, 3: 2}, starts, ends)[0] == "clean"
    ends[1] = cue[-1]
    assert clip_status(1, 2, [1, 2, 3], {1: 1, 2: 2, 3: 2}, starts, ends)[0] == "overlap"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--compare-cases", type=Path, help="compare to private score.py case JSON")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test and not args.paths:
        self_test()
        print("independent synthetic checks passed")
        return
    if len(args.paths) != 3:
        parser.error("expected retag, codamd and dialogues CSV paths")
    core = recount(args.paths)
    summary = primary_counts(core)
    if args.compare_cases:
        expected = {}
        for case in json.loads(args.compare_cases.read_text(encoding="utf-8")):
            key = case.pop("left")
            case.pop("outside", None)
            if key in expected:
                raise ValueError("Duplicate score.py case")
            expected[key] = case
        if expected != core:
            difference = sorted(i for i in expected.keys() | core.keys() if expected.get(i) != core.get(i))
            raise ValueError(f"{len(difference)} case disagreements")
        summary["compared_cases"] = len(core)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
