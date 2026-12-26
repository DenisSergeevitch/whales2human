"""Independently recount the opportunities and check the decisive replay."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys
from typing import NamedTuple


TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
U = 1_000_000


class Event(NamedTuple):
    line: int
    start: int
    end: int | None
    role: str
    clicks: int


def excerpts(source):
    assert sha256(source.read_bytes()).hexdigest() == (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = [(r["REC"], line, r) for line, r in enumerate(csv.DictReader(stream), 2)
                if r["REC"][:6] in TAGS and r["REC"] not in
                {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}]
    for rec, group in groupby(sorted(rows), key=lambda entry: entry[0]):
        events = []
        for _, line, raw in group:
            start = round(Fraction(raw["TsTo"]) * U)
            clicks = int(raw["nClicks"])
            try:
                gaps = tuple(Fraction(raw[f"ICI{n}"]) for n in range(1, clicks))
            except ValueError:
                gaps = ()
            end = None
            if gaps and all(0 < gap <= 1 for gap in gaps):
                end = start + sum(round(gap * U) for gap in gaps)
            events.append(Event(line, start, end, raw["Whale"].strip(), clicks))
        sections = defaultdict(list)
        section = 0
        previous = None
        for event in sorted(events, key=lambda event: (event.start, event.line)):
            if previous is not None and event.start - previous > 30 * U:
                section += 1
            sections[section].append(event)
            previous = event.start
        for block in sections.values():
            if len({event.start for event in block}) == len(block) and all(
                event.end is not None and event.role for event in block
            ):
                yield rec[:6], block


def opportunities(block):
    # Direct interval scan for each cue, independent of the bisect-based scorer.
    eligible = 0
    anchors = []
    for a in block:
        if a.clicks < 3 or a.end == a.start or (
            a.start - block[0].start < 30 * U or block[-1].start - a.end < 10 * U
        ):
            continue
        peers = [e for e in block if e.role != a.role]
        if any(e.start <= a.end and (e.start >= a.start or e.end > a.end) for e in peers):
            continue
        eligible += 1
        answers = [e for e in peers if 0 < e.start - a.end <= 10 * U]
        if len(answers) != 1:
            continue
        b = answers[0]
        if not 2 * U <= b.start - a.end <= 9_500_000:
            continue
        earlier = [e.start for e in peers if e.role == b.role and e.start < a.start]
        if earlier:
            own = sum(e.role == a.role and a.start - 30 * U <= e.start < a.start for e in block)
            other = sum(a.end - 30 * U <= e.start < a.start for e in peers)
            anchors.append((a, b, own >= 2, a.end - max(earlier), other))
    return eligible, anchors


def valid_shift(block, b, delta):
    if not (block[0].start < b.start and b.end + delta < block[-1].start):
        return False
    stationary = [e for e in block if e.line != b.line]
    if any(
        min(abs(e.start - b.start), abs(e.start - b.start - delta)) <= 250_000
        for e in stationary
    ):
        return False
    if any(
        (e.start < b.start and e.end >= b.start + delta) or
        (e.start > b.start and e.start <= b.end + delta)
        for e in stationary if e.role == b.role
    ):
        return False
    return all(
        e.end < b.start + t or e.start > b.end + t
        for t in (0, delta) for e in stationary if e.role != b.role
    )


def click_class(clicks):
    for i, cap in enumerate((3, 4, 5, 9, float("inf"))):
        if clicks <= cap:
            return i


def recount(source):
    counts = {tag: Counter() for tag in TAGS}
    for tag, block in excerpts(source):
        summary = counts[tag]
        eligible, anchors = opportunities(block)
        summary["eligible"] += eligible
        targets = [anchor for anchor in anchors if anchor[2]]
        controls = [anchor for anchor in anchors if not anchor[2]]
        summary["target_anchors"] += len(targets)
        summary["match_anchors"] += len(controls)
        for a, b, _, wait, other in targets:
            delta = a.end + 10_500_000 - b.start
            if not valid_shift(block, b, delta):
                continue
            summary["feasible_target"] += 1
            for c, d, _, rival_wait, rival_other in controls:
                if b.line == d.line or (a.role, b.role) != (c.role, d.role):
                    continue
                if (click_class(a.clicks) != click_class(c.clicks)
                    or abs(a.start - c.start) > 60 * U or abs(wait - rival_wait) > 2 * U
                    or abs(other - rival_other) > 2):
                    continue
                if 10_250_000 <= d.start + delta - c.end <= 12 * U and valid_shift(block, d, delta):
                    summary["candidate_pairs"] += 1
    return counts


def check_synthetic():
    # Supply a known one-row 0→1 change on a separate synthetic annotation clock.
    from runpy import run_path

    code = run_path(str(Path(__file__).with_name("score.py")))
    mark, anchor, place = code["Mark"], code["Anchor"], code["Placement"]
    marks = tuple(mark(line, role, 3, time * U, U // 2)
                  for line, role, time in [(1, "B", 0), (2, "B", 23), (3, "A", 26),
                                           (4, "A", 31), (5, "A", 35), (6, "B", 39),
                                           (7, "B", 52)])
    scope = ("sw106ax00", 0)
    original = {scope: code["scan"](marks)}
    moving = (scope, place(anchor(marks[4], marks[5], 12_500_000, 1), 7 * U))
    after, failure, changed, _, _ = code["rearrange"]({scope: marks}, original, [moving])
    assert failure is None and after is not None
    assert original[scope][5].y == 0 and after[scope][5].y == 1
    assert changed["0->1"] >= 1 and original[scope][5].base == after[scope][5].base


def verify(source):
    independent = recount(source)
    scorer = Path(__file__).with_name("score.py")
    observed = json.loads(subprocess.check_output([sys.executable, "-I", "-B", str(scorer), str(source)]))
    for tag, counts in independent.items():
        for column in ("eligible", "target_anchors", "match_anchors", "candidate_pairs"):
            assert counts[column] == observed["dates"][tag][column], (tag, column)
    feasible = sum(d["feasible_target"] for d in independent.values())
    assert feasible == observed["exclusions"]["target with no qualifying match"]
    assert sum(d["candidate_pairs"] for d in independent.values()) == observed["pairs"] == 0
    assert sum(d["match_anchors"] > 0 for d in independent.values()) == 2
    assert observed["verdict"] == "coverage gap"
    assert observed["moves_per_world_range"] == [0, 0] and observed["distinct_manifests"] == 1
    assert observed["dates_per_world_range"] == [0, 0] and observed["valid_worlds"] == 64
    assert all(block["gain_difference"] == [0, 0, 0] for block in observed["scores"].values())
    check_synthetic()
    print(json.dumps({"verified": "coverage gap", "dates": independent,
                      "unchanged_manifest": 1, "synthetic_0_to_1": "passed"}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -I check.py PATH/sperm-whale-dialogues.csv")
    verify(Path(sys.argv[1]))
