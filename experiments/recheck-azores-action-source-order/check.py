"""Independently recount the two pinned audits with a quarter-second sweep."""
import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path


def read(path, digest):
    digest_actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest_actual != digest:
        raise ValueError(f"Unexpected digest for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [(line, row) for line, row in enumerate(csv.DictReader(stream), 2)
                if any(row.values())]


def tick(text):
    minute, second = map(int, text.split(":"))
    if minute < 0 or not 0 <= second <= 59:
        raise ValueError(text)
    return 240 * minute + 4 * second


def action_notes(path):
    rows = read(path, "fdbebdd5783435a92a66c69b2ad4a3f0e144d52d6d441ff7c020679cc95a8ef6")
    # Separate rule-based extraction checks the manual ledger. The pinned
    # notes have these two explicit forms for a named movement onset.
    actions = []
    for index, row in rows:
        time = tick(row["Time (elapsed since chunk start)"])
        if float(row["Seconds"]) * 4 != time:
            raise ValueError(f"Visual clock mismatch at {index}")
        note = row["Note"].strip().casefold()
        dive = re.match(r"shallow dive\s*:\s*whale\s+([123])\b", note)
        turn = re.match(r"whale\s+([123])\s+turns\s+towards\s+whale\b", note)
        match = dive or turn
        if match is not None:
            actions.append((index, time, int(match[1])))
    return len(rows), actions


def acoustic_notes(path):
    rows = read(path, "a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604")
    blocks = []
    for index, row in rows:
        code = row["Code"].strip().casefold()
        note = row["Note"].strip().casefold()
        if re.match(r"^codas?\b", code):
            kind = "coda"
        elif re.match(r"^rc\b", code) and re.search(r"\b(?:fast|rapid)[ -]+click[ -]*train\b", note):
            kind = "rapid"
        else:
            continue
        focal = re.search(r"\b(?:f|focal)\b", code + " " + note)
        remote = re.search(r"\b(?:nf|nonfocal)\b", code + " " + note)
        if focal and not remote:
            roles = (3,)
        elif remote and not focal:
            roles = (1, 2, 4)
        else:
            roles = (1, 2, 3, 4)
        start = tick(row["Time (elapsed since chunk start)"])
        finish = tick(row["end"]) if row["end"].strip() else None
        blocks.append((index, kind, roles, start, finish))
    return len(rows), blocks


def sweep(actions, blocks, displacement, pad):
    hits = defaultdict(set)
    matches = {index: set() for index, _, _ in actions}
    adjustments = range(displacement - pad, displacement + pad + 1)
    for block, kind, emitters, start, end in blocks:
        for event, marked in (("start", start), ("completion", end)):
            if marked is None or marked < start:
                continue
            for index, movement, actor in actions:
                role_tests = {
                    "any": True,
                    "possible_nonself": any(actor != emitter for emitter in emitters),
                    "role_distinct": all(actor != emitter for emitter in emitters),
                }
                for direction, sign in (("lead", 1), ("lag", -1)):
                    outcomes = [0 < sign * (movement - marked - error) <= 40
                                for error in adjustments]
                    for scope, accepted in role_tests.items():
                        if accepted:
                            for bound, flag in (("possible", any(outcomes)), ("guaranteed", all(outcomes))):
                                if flag:
                                    suffix = (event, direction, scope, bound)
                                    matches[index].add((kind, *suffix, block))
                                    hits[".".join((kind, *suffix))].add(index)
                                    hits[".".join(("all", *suffix))].add(index)
    return {key: len(cases) for key, cases in sorted(hits.items())}, matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("SCORES", "CASES"))
    args = parser.parse_args()
    visual_total, actions = action_notes(args.directory / "Vis_audit_case1.csv")
    acoustic_total, blocks = acoustic_notes(args.directory / "Aco_audit_case1.csv")
    nominal, nominal_matches = sweep(actions, blocks, 0, 0)
    primary, primary_matches = sweep(actions, blocks, 0, 5)
    scenarios = {
        f"{clock:+d}s/{pad / 4:.2f}s": sweep(actions, blocks, clock * 4, pad + 4)[0]
        for clock in range(-5, 6)
        for pad in (0, 1, 4)
    }
    action_rows = [row for row, _, _ in actions]
    assert (visual_total, acoustic_total, len(blocks)) == (32, 59, 40)
    assert action_rows == [8, 9, 10, 16]
    expected = ("all.start.lead.any.guaranteed", "all.completion.lead.role_distinct.guaranteed",
                "all.start.lag.any.guaranteed", "all.completion.lag.role_distinct.guaranteed")
    assert (nominal[expected[0]], primary[expected[1]],
            nominal[expected[2]], primary[expected[3]]) == (2, 1, 3, 1)
    if args.compare:
        raw_scores, raw_cases = (json.loads(path.read_text(encoding="utf-8-sig"))
                                 for path in args.compare)
        assert raw_scores["nominal"] == nominal
        assert raw_scores["primary"] == primary
        assert raw_scores["scenarios"] == scenarios
        assert raw_cases["nominal_matches"] == {
            str(index): [list(hit) for hit in sorted(matches)]
            for index, matches in nominal_matches.items()
        }
        assert raw_cases["primary_matches"] == {
            str(index): [list(hit) for hit in sorted(matches)]
            for index, matches in primary_matches.items()
        }
        print("Independent agreement on all 33 scenario tables and the nominal/primary case ledgers.")
    print("Independent replay: four action rows, 40 acoustic blocks.")
    print("Lead 2/4 nominal starts vs 1/4 role-distinct robust completions.")
    print("Mirrored lag 3/4 nominal starts vs 1/4 role-distinct robust completions.")


if __name__ == "__main__":
    main()
