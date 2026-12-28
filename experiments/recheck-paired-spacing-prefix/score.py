"""Replay T-2913 annotation decisions with marks completed by the issue tick."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
import json
from math import floor
from pathlib import Path


PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = (
    ("2015-03-19", "sw078a", "sw078c", "-2466.838"),
    ("2015-03-31", "sw090a", "sw090b", "-1449.715"),
    ("2015-04-01", "sw091a", "sw091b", "-2000.202"),
)
HALF = D(".5")
ICI_LIMIT = D(".002000000001")


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    role: str
    start: D
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps) if self.gaps else None

    def availability(self, start_credit):
        if self.end is None and start_credit and self.role == "A":
            return self.start
        return self.end


def read_marks(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S19A input digest differs from the plan")
    tags = {tag: [] for _, x, y, _ in PAIRS for tag in (x, y)}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            tag = row["Tag"]
            if tag not in tags:
                continue
            count = int(row["nClicks"])
            gaps = tuple(D(row[f"ICI{i}"]) for i in range(1, count)) if 3 <= count <= 41 else ()
            if any(not gap.is_finite() or gap <= 0 for gap in gaps):
                gaps = ()
            role = "?"
            if (row["Focal"], row["Whale"]) == ("1.0", "1"):
                role = "A"
            elif row["Focal"] == "0.0" and row["Whale"] not in ("1", ""):
                role = "B"
            tags[tag].append(Mark(line, tag, role, D(row["TsTo"]), gaps))
    return tags


class Pair:
    def __init__(self, left, right, offset):
        self.rows = (*left, *right)
        self.tags = (left[0].tag, right[0].tag)
        self.marks = {mark.line: mark for mark in self.rows}
        self.duration = {mark.line: mark.end for mark in self.rows}
        self.compatible = []
        self.vetoes = []
        for x in left:
            for y in right:
                if not x.gaps or len(x.gaps) != len(y.gaps):
                    continue
                if any(abs(a - b) > ICI_LIMIT for a, b in zip(x.gaps, y.gaps)):
                    continue
                if x.role == y.role == "A":
                    self.vetoes.append((x.line, y.line))
                residual = max(abs(y.start - x.start - offset),
                               abs(self.duration[y.line] - self.duration[x.line] - offset))
                if residual <= HALF:
                    self.compatible.append((x.line, y.line, residual))

    def snapshot(self, visible, limit):
        wearers = {tag: [] for tag in self.tags}
        for line in sorted(visible):
            mark = self.marks[line]
            if mark.role == "A":
                wearers[mark.tag].append(line)
        credited = all(wearers.values())
        vetoes = [(x, y) for x, y in self.vetoes if x in visible and y in visible]
        disputed = {line for edge in vetoes for line in edge}
        graph = [(x, y) for x, y, residual in self.compatible
                 if residual <= limit and x in visible and y in visible]
        degree = Counter(line for edge in graph for line in edge)
        decisions = {}
        exclusions = {}
        directions = defaultdict(list)
        for x, y in graph:
            first, second = self.marks[x], self.marks[y]
            roles = {first.role, second.role}
            if max(degree[x], degree[y]) != 1:
                reason = "ambiguous degree"
            elif roles != {"A", "B"} or not credited:
                reason = "roles" if roles != {"A", "B"} else "wearer credit"
            elif x in disputed or y in disputed:
                reason = "disputed"
            elif len(first.gaps) != 4:
                reason = "other click count"
            else:
                a, b = (first, second) if first.role == "A" else (second, first)
                directions[b.tag].append((a, b))
                continue
            exclusions[x, y] = reason

        for items in directions.values():
            previous = None
            position = 1
            for a, b in sorted(items, key=lambda pair: (pair[1].start, pair[1].line)):
                label = "initial"
                if previous:
                    starts = [now.start - old.start for now, old in zip((a, b), previous)]
                    if min(starts) > 0 and max(starts) <= 10 and all(
                        self.duration[old.line] <= now.start for now, old in zip((a, b), previous)
                    ):
                        position += 1
                        label = "short" if max(starts) <= 5 else "longer"
                    else:
                        position = 1
                decisions[b.line] = (a.line, tuple(m.line for m in previous or ()), position, label)
                previous = a, b
        return decisions, graph, exclusions, vetoes, wearers

    def visibility(self, b, issue, a_cutoff, start_credit):
        return frozenset(
            mark.line for mark in self.rows
            if (available := mark.availability(start_credit)) is not None
            and available <= (issue if mark.tag == b.tag else a_cutoff)
        )


def category(state):
    return state[-1] if state is not None else "no link"


def relate(b, full, prefix, pair, visible, limit):
    """Private diagnostics for edge changes that can touch a prior sequence."""
    old, old_edges, old_exclusions, old_vetoes, old_wearers = full
    now, edges, exclusions, vetoes, wearers = prefix
    relevant = {b.line}
    for states in (old, now):
        for line, state in states.items():
            mark = pair.marks[line]
            if mark.tag == b.tag and (mark.start, line) <= (b.start, b.line):
                relevant.update((line, state[0], *state[1]))
    old_incident = [(x, y) for x, y, residual in pair.compatible
                    if residual <= limit and b.line in (x, y)]
    return {
        "missing_opposite": sorted({line for edge in old_incident for line in edge
                                    if line not in visible}),
        "newly_missing_timing_edges": [edge for edge in old_edges
                                        if edge not in edges and relevant.intersection(edge)],
        "future_veto_edges": [edge for edge in old_vetoes
                               if edge not in vetoes and relevant.intersection(edge)],
        "full_incident_exclusions": [(edge, reason) for edge, reason in old_exclusions.items()
                                     if b.line in edge],
        "prefix_incident_exclusions": [(edge, reason) for edge, reason in exclusions.items()
                                       if b.line in edge],
        "changed_upstream_B_lines": sorted(
            line for line in old.keys() | now.keys()
            if pair.marks[line].tag == b.tag
            and (pair.marks[line].start, line) < (b.start, b.line)
            and old.get(line) != now.get(line)
        ),
        "full_wearer_credit": {tag: bool(rows) for tag, rows in old_wearers.items()},
        "prefix_wearer_credit": {tag: bool(rows) for tag, rows in wearers.items()},
        "full_only_wearer_credit_lines": {
            tag: rows for tag, rows in old_wearers.items() if not wearers[tag]
        },
    }


def evaluate(tags, limit, start_credit=False):
    records = []
    baselines = {}
    for date, x, y, offset_text in PAIRS:
        offset = D(offset_text)
        pair = Pair(tags[x], tags[y], offset)
        full = pair.snapshot(pair.marks.keys(), limit)
        full_states, graph, exclusions, _, _ = full
        late = max(max(mark.start, mark.end or mark.start) for mark in pair.rows)
        late_visible = pair.visibility(pair.rows[0], late, late, True)
        if pair.snapshot(late_visible, limit) != full:
            raise AssertionError("All-marks comparator changed")
        baselines[date] = (len(graph), len(full_states),
                           dict(Counter(exclusions.values())))
        classes = defaultdict(set)
        for line, state in full_states.items():
            classes[pair.marks[line].tag, state[2]].add(state[3])

        for b in pair.rows:
            if b.role != "B" or len(b.gaps) != 4:
                continue
            issue = D(floor((b.end + 1) * 10)) / 10
            nominal_a = issue - (offset if b.tag == y else -offset)
            lo, hi = nominal_a - HALF, nominal_a + HALF
            cutoffs = {lo, nominal_a, hi}
            for mark in pair.rows:
                available = mark.availability(start_credit)
                if mark.tag != b.tag and available is not None and lo <= available <= hi:
                    cutoffs.add(available)
            reference = full_states.get(b.line)
            states = {}
            diagnostics = {}
            for cutoff in sorted(cutoffs):
                visible = pair.visibility(b, issue, cutoff, start_credit)
                snapshot = pair.snapshot(visible, limit)
                state = snapshot[0].get(b.line)
                key = str(cutoff.normalize())
                states[key] = state
                incident_rejected = [
                    [list(edge), reason] for edge, reason in snapshot[2].items()
                    if b.line in edge
                ]
                if state != reference or incident_rejected:
                    diagnostics[key] = relate(b, full, snapshot, pair, visible, limit)
            nominal = states[str(nominal_a.normalize())]
            records.append({
                "date": date, "tag": b.tag, "line": b.line, "full": reference,
                "nominal": nominal, "states": states, "diagnostics": diagnostics,
                "mixed": reference is not None and
                         classes[b.tag, reference[2]] == {"short", "longer"},
            })
    return records, baselines


def tally(rows):
    out = Counter(n=len(rows))
    labels = Counter()
    for record in rows:
        full, nominal = record["full"], record["nominal"]
        states = set(record["states"].values())
        labels[f"{category(full)} -> {category(nominal)}"] += 1
        out["nominal_match"] += nominal == full
        out["invariant_match"] += states == {full}
        out["robust_difference"] += full not in states
        out["ambiguous"] += len(states) > 1
        out["position_class_invariant_match"] += {(state[2:] if state else None)
                                                  for state in states} == {
                                                      full[2:] if full else None}
        for i, name in enumerate(("opposite", "predecessor", "position", "class")):
            out[f"nominal_{name}_change"] += ((full[i] if full else None)
                                              != (nominal[i] if nominal else None))
    return dict(out), dict(sorted(labels.items()))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    tags = read_marks(args.retag)
    all_cases = {}
    for limit, start_credit in ((HALF, False), (D(".1"), False), (HALF, True)):
        rows, baseline = evaluate(tags, limit, start_credit)
        label = f"{limit} seconds, unqualified wearer starts {start_credit}"
        print(label, "full-record graph", baseline)
        print("all", tally(rows))
        print("full-record linked", tally([row for row in rows if row["full"]]))
        print("full-record mixed", tally([row for row in rows if row["mixed"]]))
        for date, x, y, _ in PAIRS:
            print(date, tally([row for row in rows if row["date"] == date]))
            for tag in (x, y):
                print(tag, tally([row for row in rows if row["tag"] == tag]))
            print("omit", date, tally([row for row in rows if row["date"] != date]))
        all_cases[label] = rows
    if args.private_cases:
        args.private_cases.write_text(json.dumps(all_cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
