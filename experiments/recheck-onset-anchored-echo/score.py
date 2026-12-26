"""Audit timing compatibility of one moving reflection on the 116 spent pairs."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

D = Decimal
TAGS = "061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b 119a 133a 134a".split()
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MODES = {
    "constant": (2, "0", 0, False),
    "constant_skip": (2, "0", 1, False),
    "moving_no_skip": (2, ".03", 0, False),
    "moving": (2, ".03", 1, False),
    "error0": (0, ".03", 1, False),
    "error1": (1, ".03", 1, False),
    "error4": (4, ".03", 1, False),
    "slope015": (2, ".015", 1, False),
    "slope06": (2, ".06", 1, False),
    "unbounded": (2, None, 1, False),
    "missing_origin": (2, ".03", 1, True),
}


@dataclass(frozen=True)
class Call:
    tag: str
    rec: str
    day: str
    line: int
    wearer: bool
    count: int
    old: tuple
    marks: tuple


def read_calls(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S19A checksum differs from the plan")
    calls = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"][2:]
            focal = row["Focal"].strip()
            if tag not in TAGS or not focal:
                continue
            start = D(row["TsTo"])
            count = int(D(row["nClicks"]))
            date_text = row["Date"].replace("\u05de\u05e8\u05e5", "03").replace("/", "-")
            day = datetime.strptime(date_text, "%d-%m-%Y").date().isoformat()
            marks = [start]
            old = [float(start)]
            for i in range(1, min(count, 41)):
                gap = D(row[f"ICI{i}"] or "0")
                if gap <= 0:
                    break
                marks.append(marks[-1] + gap)
                old.append(old[-1] + float(gap))
            calls[tag].append(Call(tag, row["REC"], day, line,
                                   bool(int(D(focal))), count,
                                   tuple(old), tuple(marks)))
    return calls


def close_copy(a, b):
    return (a.count == b.count and len(a.old) == len(b.old)
            and all(abs((v - u) - (z - y)) <= 0.010
                    for u, v, y, z in zip(a.old, a.old[1:], b.old, b.old[1:])))


def clusters(calls):
    wearers = sorted((c for c in calls if c.wearer), key=lambda c: c.old[0])
    starts = [c.old[0] for c in wearers]
    tags_clicks = sorted(x for c in wearers for x in c.old)
    groups = []
    for c in sorted(calls, key=lambda c: (c.old[0], c.line)):
        start = c.old[0]
        if not c.wearer:
            near_marks = (bisect_left(tags_clicks, x - .00100001) for x in c.old)
            if any(abs(x - y) <= .001 for x, i in zip(c.old, near_marks)
                   for y in tags_clicks[i:bisect_right(tags_clicks, x + .00100001)]):
                continue
            near_calls = wearers[bisect_left(starts, start - 2.00000001):
                                 bisect_right(starts, start + 2.00000001)]
            if any(abs(start - w.old[0]) <= 2 and close_copy(c, w)
                   for w in near_calls):
                continue
        if not groups or start > groups[-1][1] + 30:
            groups.append(([c], c.old[-1]))
        else:
            seq, end = groups[-1]
            seq.append(c)
            groups[-1] = (seq, max(end, c.old[-1]))
    return [seq for seq, end in groups
            if end - seq[0].old[0] >= 25
            and 2 <= sum(c.wearer for c in seq) <= len(seq) - 2]


def fixed_pairs(calls):
    groups = [group for tag in TAGS for group in clusters(calls[tag])]
    rows = []
    for group in groups:
        wearers = [c for c in group if c.wearer]
        for other in (c for c in group if not c.wearer):
            for wearer in wearers:
                if abs(wearer.old[0] - other.old[0]) >= .150:
                    continue
                a, b = sorted((wearer, other), key=lambda c: (c.old[0], c.line))
                short = any(.001 <= min(abs(x - y) for x in a.old) < .020
                            for y in b.old)
                rows.append((group[0].line, a, b, short))
    assert (len(groups), sum(map(len, groups)), len(rows),
            sum(row[3] for row in rows)) == (65, 2559, 116, 46)
    return rows


def window(x, y, allowance, slope):
    if x > y + 2 * allowance:
        return D(1), D(0)
    error = (2 + (slope or 0)) * allowance
    return max(D(0), y - x - error), y - x + error


def verdict(a, b, allowance, slope, omits, missing):
    """Return earliest failing ordinal, one surviving map otherwise."""
    slope = D(slope) if slope is not None else None
    lo, hi = window(a[0], b[0], allowance, slope)
    if lo > hi:
        return 1, ()
    # An origin is zero-based; None records a permitted unmatched B mark.
    states = [(0, 0, False, lo, hi, (0,))]
    for ordinal, y in enumerate(b[1:5], 2):
        extended = []
        for last, used, lost, lo, hi, lineage in states:
            if missing and not lost:
                extended.append((last, used, True, lo, hi, lineage + (None,)))
            for skip in range(omits - used + 1):
                index = last + 1 + skip
                if index >= len(a):
                    continue
                x = a[index]
                low, high = window(x, y, allowance, slope)
                if slope is not None:
                    shift = slope * (x - a[last])
                    low, high = max(low, lo - shift), min(high, hi + shift)
                if low <= high:
                    extended.append((index, used + skip, lost, low, high,
                                     lineage + (index,)))
        if not extended:
            return ordinal, ()
        states = extended
    return None, states[0][5]


def prefix_times(a, b):
    origin = a.marks[0]
    return (tuple((t - origin) * 1000 for t in a.marks),
            tuple((t - origin) * 1000 for t in b.marks))


def unscored(a, b):
    if a.rec != b.rec:
        return "cross_rec"
    if a.marks[0] == b.marks[0]:
        return "tied_start"
    if len(a.marks) != a.count:
        return "incomplete_a"
    if len(b.marks) < 2:
        return "too_short_b"
    return ""


def classified(failure, b):
    if failure:
        return "contradiction"
    if len(b.marks) < min(5, b.count):
        return "incomplete_b"
    return "compatible"


def calibrate(rows, calls):
    plants = Counter()
    for _, a, b, _ in rows:
        if unscored(a, b) or len(a.marks) < 5:
            continue
        aa, bb = prefix_times(a, b)
        for slope in (D("0"), D(".015"), D(".03")):
            planted = tuple(bb[0] + (1 + slope) * t for t in aa[:5])
            for removed in (None, 1, 2):
                sequence = tuple(y for j, y in enumerate(planted) if j != removed)
                failure, _ = verdict(aa, sequence, *MODES["moving"])
                plants[f"{slope},{removed}"] += 1
                if failure:
                    raise AssertionError(("plant missed", a.line, b.line, slope, removed))
    control = {c.line: c for c in calls["061b"]}
    contexts = []
    for first, second in ((901, 902), (903, 904)):
        if first not in control or second not in control:
            contexts.append({"lines": (first, second), "status": "missing"})
            continue
        a, b = sorted((control[first], control[second]), key=lambda c: c.marks[0])
        issue = unscored(a, b)
        contexts.append({"lines": (first, second), "status": issue or
                         classified(verdict(*prefix_times(a, b), *MODES["moving"])[0], b)})
    return dict(plants), contexts


def contrasts(rows):
    groups = defaultdict(list)
    for cluster, a, b, _ in rows:
        if not unscored(a, b):
            groups[(a.tag, cluster)].append((a, b))
    counts = Counter()
    for group in groups.values():
        group.sort(key=lambda pair: (pair[1].marks[0], pair[1].line, pair[0].line))
        for k, (a, b) in enumerate(group):
            next_b = next((other for _, other in group[k + 1:] + group[:k]
                           if other.line != b.line), None)
            if next_b is None:
                continue
            aa, bb = prefix_times(a, b)
            length = min(5, len(bb), len(next_b.marks))
            rotated = [(y - next_b.marks[0]) * 1000 + bb[0]
                       for y in next_b.marks[:length]]
            real = verdict(aa, bb[:length], *MODES["moving"])[0]
            swap = verdict(aa, rotated, *MODES["moving"])[0]
            counts["pairs"] += 1
            counts["real_failures"] += bool(real)
            counts["rotated_failures"] += bool(swap)
    return dict(counts)


def evaluate(rows):
    cases = []
    for cluster, a, b, short in rows:
        info = {"tag": a.tag, "day": a.day, "cluster": cluster, "a": a.line,
                "b": b.line, "a_wearer": a.wearer, "short": short}
        issue = unscored(a, b)
        if issue:
            info["coverage"] = issue
            cases.append(info)
            continue
        aa, bb = prefix_times(a, b)
        failures = {}
        for name, mode in MODES.items():
            failure, lineage = verdict(aa, bb, *mode)
            failures[name] = failure
            if name == "moving":
                info["prefix_map"] = lineage
                info["coverage"] = classified(failure, b)
                if failure:
                    info["failure_at_ms"] = str(bb[failure - 1] + 2 * mode[0])
        info["failures"] = failures
        info["b_horizon"] = min(len(b.marks), 5)
        finite_slopes = (("constant_skip", 0), ("slope015", .015),
                         ("moving", .03), ("slope06", .06))
        info["first_grid_slope_compatible"] = next((s for key, s in finite_slopes
                                                     if failures[key] is None), None)
        cases.append(info)
    return cases


def summary(cases, plants, contexts, control, calls):
    assessed = [row for row in cases if "failures" in row]
    totals = Counter(row["coverage"] for row in cases)
    counts = {mode: sum(x["failures"][mode] is not None for x in assessed)
              for mode in MODES}
    by_tag = {}
    for tag in TAGS:
        rows = [c for c in cases if c["tag"] == tag]
        dates = {call.day for call in calls[tag]}
        if len(dates) != 1:
            raise ValueError(f"Expected one date for {tag}, found {sorted(dates)}")
        by_tag[tag] = {"date": dates.pop(),
                       "coverage": dict(Counter(r["coverage"] for r in rows)),
                       "short": sum(r["short"] for r in rows)}
    leave_date = {}
    for day in sorted({tag["date"] for tag in by_tag.values()}):
        rest = [c for c in cases if c["day"] != day]
        leave_date[day] = dict(Counter(c["coverage"] for c in rest))
    by_ordinal = {}
    for ordinal in range(2, 6):
        by_ordinal[ordinal] = {
            "reached": sum(c["b_horizon"] >= ordinal
                           and (c["failures"]["moving"] or 6) >= ordinal for c in assessed),
            "failed": sum(c["failures"]["moving"] == ordinal for c in assessed),
        }
    return {"pairs": len(cases), "coverage": dict(totals),
            "contradictions_by_mode": counts, "by_tag": by_tag,
            "leave_date": leave_date, "ordinals": by_ordinal,
            "short_pair_coverage": dict(Counter(c["coverage"] for c in cases if c["short"])),
            "wearer_first_coverage": dict(Counter(c["coverage"] for c in cases if c["a_wearer"])),
            "other_first_coverage": dict(Counter(c["coverage"] for c in cases if not c["a_wearer"])),
            "clusters_with_pairs": len({(c["tag"], c["cluster"]) for c in cases}),
            "clusters_with_contradictions": len({(c["tag"], c["cluster"]) for c in cases
                                                if c["coverage"] == "contradiction"}),
            "short_missing_origin_contradictions": sum(c["short"] and
                c["failures"]["missing_origin"] is not None for c in assessed),
            "grid_compatibility": dict(Counter(str(c["first_grid_slope_compatible"])
                                               for c in assessed)),
            "controls": {"synthetic_passes": plants, "known_copies": contexts,
                         "local_shapes": control}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag_csv", type=Path)
    parser.add_argument("--cases", type=Path, help="write private detailed decisions")
    args = parser.parse_args()
    calls = read_calls(args.retag_csv)
    rows = fixed_pairs(calls)
    plants, contexts = calibrate(rows, calls)
    cases = evaluate(rows)
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary(cases, plants, contexts, contrasts(rows), calls), indent=2))


if __name__ == "__main__":
    main()
