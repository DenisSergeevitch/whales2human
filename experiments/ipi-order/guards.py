"""Audit duplicate links and adjacency without measuring IPI changes."""
from collections import defaultdict
import csv
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1] / "tools"
sys.path.insert(0, str(HERE))
from roster import S19A, build, candidates, read

LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
EXCLUDE = {"sw103a", "sw106a", "sw119a"}


def audit(s19a, s01):
    source = dict(enumerate(read(s19a, S19A), 2))
    role = {k: {"1.0": "1", "0.0": "0", "": "missing"}[r["Focal"]]
            for k, r in source.items()}
    with (TOOLS / "encounters.csv").open(newline="") as src:
        dates = {"sw" + v.split(":")[1]: r["date"] for r in csv.DictReader(src)
                 for v in r["views"].split() if v.startswith("S19A:")}
    links = defaultdict(list)
    for link in read(TOOLS / "coda-pairs.csv", LINKS):
        if link["table"] != "S19A":
            continue
        a, b = int(link["line"]), int(link["other_line"])
        x, y = source[a]["Tag"], source[b]["Tag"]
        assert (x, y) == (link["tag"], link["other_tag"])
        assert x != y and dates[x] == dates[y]
        kind = tuple(sorted((role[a], role[b])))
        links[kind].append((a, b))

    # Check tag dates independently and retain the ordering before P1 removals.
    before = defaultdict(list)
    onset, end, intervals = {}, {}, {}
    for day, tag, row, gaps in candidates(s19a, s01):
        assert dates[tag] == day and role[row.line] == "1"
        before[day, tag].append(row.line)
        onset[row.line] = row.time
        end[row.line] = row.time + sum(gaps)
        intervals[row.line] = gaps
    roster = build(s19a, s01)
    kept = {key: [r.line for r in rows] for key, (rows, _) in roster.items()}
    retained = {k for group in kept.values() for k in group}
    assert (len(kept), len({d for d, t in kept})) == (19, 13)

    print("#3074 S19A links by raw Focal fields")
    print("Both = two endpoints in the indicated pool. Touch = at least one.")
    print("roles links candidate_touch candidate_both retained_touch retained_both")
    for kind, pairs in sorted(links.items()):
        counts = [sum((a in pool) + (b in pool) >= n for a, b in pairs)
                  for pool in (onset, retained) for n in (1, 2)]
        print("/".join(kind), len(pairs), *counts)
    all_links = {k for pairs in links.values() for pair in pairs for k in pair}
    conflicts = {k for pair in links["1", "1"] for k in pair}
    matched = sum(len(intervals[a]) == len(intervals[b]) and
                  max(abs(x-y) for x, y in zip(intervals[a], intervals[b])) <= .002
                  for a, b in links["1", "1"] if a in onset and b in onset)
    print("Both-focal links directly matching the P1 duplicate screen", matched)
    print("Distinct rows among all links, both-focal links")
    for label, pool in [("candidates", onset.keys()), ("retained", retained)]:
        print(label, len(pool), len(pool & all_links), len(pool & conflicts))

    def adjacent(lines):
        return {(a, b) for a, b in pairwise(lines) if 0 < onset[b] - end[a] <= 60}

    def same_minute(edges):
        return sum(onset[a] // 60 == onset[b] // 60 for a, b in edges)

    frozen, initial_bridges = set(), set()
    for key, lines in kept.items():
        original = sorted(before[key], key=onset.get)
        assert lines == [k for k in original if k in retained]
        pairs = adjacent(lines)
        assert pairs == {(lines[i], lines[j]) for i, j in roster[key][1]}
        frozen.update(pairs)
        initial_bridges.update(pairs - adjacent(original))
    assert len(frozen) == 1180
    print("P1 edges spanning removed candidate rows, including same-minute subset")
    print(len(initial_bridges), same_minute(initial_bridges))
    print("Sensitivity masks keep only frozen edges with both endpoints left.")
    print("Extra edges would appear only if the remaining rows were rejoined.")
    print("mask removed_rows kept_edges same_minute extra_edges extra_same_minute")
    for name, mask in [("all_links", all_links), ("both_focal", conflicts)]:
        kept_pairs = {(a, b) for a, b in frozen if a not in mask and b not in mask}
        rejoined = set()
        for lines in kept.values():
            rejoined.update(adjacent(k for k in lines if k not in mask))
        assert kept_pairs <= rejoined
        extra = rejoined - kept_pairs
        print(name, len(retained & mask), len(kept_pairs), same_minute(kept_pairs),
              len(extra), same_minute(extra))

    print("Separate tag exclusion, dates verified against tools/encounters.csv")
    print("date tag removed_rows removed_edges remaining_tags_on_date")
    left = {(d, t) for d, t in kept if t not in EXCLUDE}
    assert {t for d, t in kept.keys() - left} == EXCLUDE
    for d, t in sorted(kept.keys() - left):
        print(d, t, len(kept[d, t]), len(roster[d, t][1]),
              ",".join(sorted(tag for day, tag in left if day == d)) or "none")
    print("Remaining tag-days and dates", len(left), len({d for d, t in left}))


if __name__ == "__main__":
    audit(*sys.argv[1:])
