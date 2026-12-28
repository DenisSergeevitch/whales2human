"""Independently recount the coverage and acoustic disagreements from S19A."""

import argparse
from collections import Counter
from csv import DictReader
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from hashlib import sha256
from itertools import product
from json import dumps
from math import fsum, log
from pathlib import Path

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NS = 1_000_000_000
MS = 1_000_000
TAG_PAIRS = (("sw119a", "sw119b"), ("sw078a", "sw078c"),
             ("sw090a", "sw090b"), ("sw091a", "sw091b"))


def finite(raw):
    try:
        value = Decimal(raw)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def whole(raw):
    value = finite(raw)
    return int(value) if value is not None and value % 1 == 0 else None


def timestamp(raw):
    value = finite(raw)
    if value is None:
        return None
    return int(value.scaleb(9).to_integral_value(rounding=ROUND_HALF_EVEN))


def read_annotations(file):
    assert sha256(file.read_bytes()).hexdigest() == PIN, "CSV digest mismatch"
    annotations = {tag: [] for pair in TAG_PAIRS for tag in pair}
    with file.open(newline="", encoding="utf-8-sig") as stream:
        for line, fields in enumerate(DictReader(stream), start=2):
            tag = fields["Tag"]
            if tag not in annotations:
                continue
            start = timestamp(fields["TsTo"])
            assert start is not None, line
            count = whole(fields["nClicks"])
            clicks = [start]
            for i in range(1, min(count or 1, 41)):
                gap = timestamp(fields[f"ICI{i}"])
                if gap is None or gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
            rec, bout = fields["REC"].strip(), whole(fields["Bout"])
            annotations[tag].append(dict(
                line=line, start=start, end=clicks[-1], clicks=clicks, count=count,
                gaps=[b - a for a, b in zip(clicks, clicks[1:])],
                full=count is not None and 2 <= count <= 41 and len(clicks) == count,
                scope=(rec, bout), credit=whole(fields["Focal"])))
    assert all(annotations.values())
    for entries in annotations.values():
        entries.sort(key=lambda row: (row["start"], row["line"]))
    return annotations


class Recorder:
    def __init__(self, rows):
        self.rows = rows
        self.clicks = [(click, row["line"]) for row in rows for click in row["clicks"]]
        self.ties = Counter(row["start"] for row in rows)

    def clear(self, row, limit):
        return self.ties[row["start"]] == 1 and not any(
            line != row["line"] and time <= limit and abs(time - measured) <= 2 * MS
            for measured in row["clicks"] for time, line in self.clicks
        )

    def past(self, cue):
        return [row for row in self.rows if row["scope"] == cue["scope"]
                and cue["start"] - 60 * NS <= row["start"] < cue["start"]]


def compatible(a, b, tolerance):
    return len(a["clicks"]) == len(b["clicks"]) and max(
        abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) <= tolerance


def credits(pair):
    return tuple(row["credit"] for row in pair)


def unique_edges(edges):
    return [edge for edge in edges
            if all(sum(other[side]["line"] == edge[side]["line"] for other in edges) == 1
                   for side in range(2))]


def common_links(pools, offset, ms_gap, ms_offset):
    return unique_edges([
        (a, b) for a, b in product(*pools)
        if abs((b["start"] - a["start"]) - offset) <= ms_offset * MS
        and compatible(a, b, ms_gap * MS)
    ])


def first_mark(recorder, cue):
    later = next((row for row in recorder.rows if row["start"] > cue["start"]), None)
    if later is None:
        return "absent", None
    deadline = cue["end"] + 6100 * MS
    if not cue["end"] + 100 * MS < later["start"] <= deadline:
        return "timing", None
    if later["scope"] != cue["scope"]:
        return "scope", None
    if recorder.ties[later["start"]] > 1:
        return "tie", None
    if not later["full"] or later["end"] > deadline:
        return "incomplete or beyond horizon", None
    if not recorder.clear(later, deadline):
        return "competing click", None
    return "usable", later


def compare_profiles(cue, first, second):
    cue_gap, first_gap, second_gap = (
        [log(gap) for gap in row["gaps"]] for row in (cue, first, second)
    )
    # Squared Euclidean distance divided by four, with the mean removed
    # from the vector of pairwise differences instead of from each train.
    def rms(a, b):
        differences = [x - y for x, y in zip(a, b)]
        center = fsum(differences) / 4
        return (fsum((delta - center) ** 2 for delta in differences) / 4) ** 0.5

    ordered = rms(cue_gap, first_gap) - rms(cue_gap, second_gap)
    unordered = rms(sorted(cue_gap), sorted(first_gap)) - rms(sorted(cue_gap), sorted(second_gap))
    return tuple((score > 1e-12) - (score < -1e-12) for score in (ordered, unordered))


def count_pair(annotation, tags, gap, slack):
    recorders = tuple(Recorder(annotation[tag]) for tag in tags)
    cue_pool = [[row for row in rec.rows if row["count"] == 5 and row["full"]] for rec in recorders]
    pool = {}
    for side, rec in enumerate(recorders):
        for cue in cue_pool[side]:
            left_history = rec.past(cue)
            pool[cue["line"]] = [row for row in left_history if row["full"] and row["end"] < cue["start"]
                                and rec.clear(row, cue["end"] + 100 * MS)]
    offset_candidates = []
    for a, b in product(*cue_pool):
        if not compatible(a, b, gap * MS):
            continue
        if any(not entry["scope"][0] or entry["scope"][1] is None for entry in (a, b)):
            continue
        offset = b["start"] - a["start"]
        histories = common_links((pool[a["line"]], pool[b["line"]]), offset, gap, slack)
        if len(histories) >= 2:
            offset_candidates.append(((a, b), histories))
    unique = unique_edges([cues for cues, _ in offset_candidates])
    confirmed = []
    issued = []
    endpoints = Counter()
    last_limits = (-float("inf"), -float("inf"))
    for cues, histories in offset_candidates:
        if cues not in unique or credits(cues) not in ((1, 0), (0, 1)):
            continue
        if any(cue["start"] <= limit for cue, limit in zip(cues, last_limits)):
            continue
        pending = False
        for rec, cue in zip(recorders, cues):
            limit = cue["end"] + 100 * MS
            pending |= not rec.clear(cue, limit)
            pending |= any(cue["start"] <= row["start"] <= limit and row != cue for row in rec.rows)
            pending |= any((not row["full"] and row["count"] != 1) or row["end"] >= limit
                           for row in rec.past(cue))
        if pending:
            continue
        lists = [[pair for pair in histories if credits(pair) == expected] for expected in ((1, 0), (0, 1))]
        if any(len(entries) < 2 for entries in lists):
            continue
        references = []
        for wearer, entries in enumerate(lists):
            eligible = [pair for pair in entries if pair[0]["count"] == 5]
            if not eligible:
                break
            by_first = max(eligible, key=lambda pair: pair[0]["start"])
            by_second = max(eligible, key=lambda pair: pair[1]["start"])
            if by_first != by_second:
                break
            newest_may_be_unlinked = False
            for side, (rec, cue) in enumerate(zip(recorders, cues)):
                for row in rec.past(cue):
                    if row["count"] != 5 or row["start"] <= by_first[side]["start"]:
                        continue
                    if row["credit"] in (0, 1) and row["credit"] != int(wearer == side):
                        continue
                    if not any(pair[side] == row for entries_for_wearer in lists for pair in entries_for_wearer):
                        newest_may_be_unlinked = True
            if newest_may_be_unlinked:
                break
            references.append(by_first)
        if len(references) != 2:
            continue
        scopes_clear = True
        for side, (rec, cue) in enumerate(zip(recorders, cues)):
            pooled = [row for row in rec.rows if row["start"] < cue["start"] and row["scope"] == cue["scope"]]
            if len(pooled) < 2:
                scopes_clear = False
                break
            activity = [row["start"] for row in pooled if row["start"] >= cue["start"] - 8 * NS]
            lower = min(pooled[-2]["start"], *activity,
                        *(pair[side]["start"] for rows in lists for pair in rows))
            if any(row["scope"] != cue["scope"] and lower <= row["start"] <= cue["end"] + 100 * MS
                   for row in rec.rows):
                scopes_clear = False
        if not scopes_clear:
            continue
        last_limits = tuple(cue["end"] + 6100 * MS for cue in cues)
        wearer = credits(cues).index(1)
        votes = compare_profiles(cues[wearer], references[wearer][wearer], references[1 - wearer][wearer])
        issued.append(votes)
        candidate = tuple(first_mark(rec, cue) for rec, cue in zip(recorders, cues))
        statuses = tuple(status for status, _ in candidate)
        if statuses != ("usable", "usable"):
            endpoints[" / ".join(statuses)] += 1
            continue
        target = tuple(row for _, row in candidate)
        target_pools = [
            [row for row in rec.rows
             if row["full"] and cue["end"] + 100 * MS < row["start"] and row["end"] <= limit
             and row["scope"] == cue["scope"] and rec.clear(row, limit)]
            for rec, cue, limit in zip(recorders, cues, last_limits)
        ]
        offset = cues[1]["start"] - cues[0]["start"]
        if target not in common_links(target_pools, offset, gap, slack):
            endpoints["different or ambiguous first marks"] += 1
        elif credits(target) not in ((1, 0), (0, 1)):
            endpoints[{(0, 0): "neither focal", (1, 1): "dual focal"}.get(credits(target), "unknown credit")] += 1
        else:
            endpoints["scored"] += 1
            confirmed.append(int(credits(target).index(1) != wearer))
    return dict(issued=len(issued), scored=len(confirmed), other_wearer=sum(confirmed),
                disagreement=sum(left * right == -1 for left, right in issued),
                both_vote_cue_wearer=sum(votes == (-1, -1) for votes in issued),
                endpoint_counts=dict(endpoints))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    annotation = read_annotations(args.source)
    result = {}
    for name, gap, slack in (("registered", 2, 100), ("stricter", 1, 50)):
        pairs = [count_pair(annotation, tags, gap, slack) for tags in TAG_PAIRS]
        assert [(row["issued"], row["scored"], row["other_wearer"], row["disagreement"]) for row in pairs] == [
            (1, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (6, 4, 4, 0)
        ], pairs
        assert all(row["issued"] == row["both_vote_cue_wearer"] for row in pairs), pairs
        assert pairs[0]["endpoint_counts"] == {"different or ambiguous first marks": 1}, pairs[0]
        assert pairs[-1]["endpoint_counts"] == {"different or ambiguous first marks": 1,
                                                "absent / timing": 1, "scored": 4}, pairs[-1]
        result[name] = dict(zip(("/".join(tags) for tags in TAG_PAIRS), pairs))
    print(dumps(result, indent=2))


if __name__ == "__main__":
    main()
