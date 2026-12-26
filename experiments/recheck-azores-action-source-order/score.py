"""Replay source-role and timing bounds for named visual movement marks."""
import argparse
import csv
import hashlib
import itertools
import json
import re
from collections import Counter
from pathlib import Path

INPUTS = {
    "Aco_audit_case1.csv": "a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604",
    "Vis_audit_case1.csv": "fdbebdd5783435a92a66c69b2ad4a3f0e144d52d6d441ff7c020679cc95a8ef6",
}
TIMESTAMP = re.compile(r"([0-9]+):([0-5][0-9])")
FAST = re.compile(r"\b(?:fast|rapid)[ -]+click[ -]*train\b", re.I)
ALL_SOURCES = frozenset((1, 2, 3, 4))  # 4 represents any other whale.
VISUAL = {
    2: "no video", 3: "ongoing travel", 4: "lost view",
    5: "surfacing and observed join; no new horizontal start",
    6: "no video", 7: "ongoing travel",
    8: (3, "dive"), 9: (1, "dive"), 10: (2, "dive"),
    11: "unresolved behavior", 12: "no video; reversed interval",
    13: "enters view", 14: "ongoing travel", 15: "roll",
    16: (1, "turn"), 17: "already approaching when first visible",
    18: "gape", 19: "contact", 20: "gape", 21: "contact",
    22: "gape", 23: "contact", 24: "contact", 25: "contact",
    26: "gape", 27: "roll and impact with ongoing contact",
    28: "gape", 29: "gape", 30: "gape and ongoing approach",
    31: "enters view", 32: "ongoing travel", 33: "observer activity",
}


def read_table(directory, filename, columns):
    path = directory / filename
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUTS[filename]:
        raise ValueError(f"Input hash mismatch: {filename}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader)[:len(columns)] != columns:
            raise ValueError(f"Unexpected columns: {filename}")
        return [(index, row) for index, row in enumerate(reader, 2) if any(row)]


def seconds(mark):
    match = TIMESTAMP.fullmatch(mark.strip())
    if not match:
        raise ValueError(f"Malformed elapsed time: {mark!r}")
    minutes, second = map(int, match.groups())
    return 60 * minutes + second


def visual_rows(rows):
    if set(VISUAL) != {index for index, _ in rows}:
        raise ValueError("Visual review does not cover the input rows")
    actions = {}
    for index, row in rows:
        start = seconds(row[0])
        if row[3] and float(row[3]) != start:
            raise ValueError(f"Visual clock mismatch on row {index}")
        label = VISUAL[index]
        if isinstance(label, tuple):
            actor, action = label
            opportunity = actions.setdefault((actor, start), (index, set()))
            opportunity[1].add(action)
    return [(index, actor, start, sorted(kinds))
            for (actor, start), (index, kinds) in actions.items()]


def acoustic_rows(rows):
    blocks = []
    ledger = {}
    for index, (start, end, code, note) in rows:
        code_words = re.findall(r"[a-z]+", code.lower())
        category = code_words[0] if code_words else ""
        if category in {"coda", "codas"}:
            kind = "coda"
        elif category == "rc" and FAST.search(note):
            kind = "rapid"
        else:
            ledger[index] = "outside acoustic classes"
            continue
        # The explicit role is encoded in Code. The Note may contain a
        # background observation with no role or an explicit extra role.
        role_words = set(code_words[1:]) | set(re.findall(r"[a-z]+", note.lower()))
        focal = bool(role_words & {"f", "focal"})
        nonfocal = bool(role_words & {"nf", "nonfocal"})
        sources = (ALL_SOURCES if focal == nonfocal else
                   frozenset((3,)) if focal else ALL_SOURCES - {3})
        try:
            start = seconds(start)
        except ValueError:
            ledger[index] = "unusable start"
            continue
        completion = None
        end_status = "missing"
        if end.strip():
            try:
                candidate = seconds(end)
            except ValueError:
                end_status = "malformed"
            else:
                end_status = "before start"
                if candidate >= start:
                    completion = candidate
                    end_status = "usable"
        ledger[index] = [kind, sorted(sources), start, completion, end_status]
        blocks.append((index, kind, sources, (start, completion)))
    return blocks, ledger


def criteria(actor, sources):
    ratings = ["any"]
    if sources - {actor}:
        ratings.append("possible_nonself")
    if actor not in sources:
        ratings.append("role_distinct")
    return ratings


def classify(delta, radius):
    low, high = delta - radius, delta + radius
    possible = high > 0 and low <= 40
    guaranteed = low > 0 and high <= 40
    return possible, guaranteed


def compare(actions, blocks, shift, radius):
    cases = {action[0]: set() for action in actions}
    for index, actor, time, _ in actions:
        for block, kind, sources, endpoints in blocks:
            for endpoint_index, stamp in enumerate(endpoints):
                if stamp is None:
                    continue
                endpoint = ("start", "completion")[endpoint_index]
                gap = 4 * (time - stamp) - shift
                for side, delta in (("lead", gap), ("lag", -gap)):
                    possible, guaranteed = classify(delta, radius)
                    for rating in criteria(actor, sources):
                        prefix = (kind, endpoint, side, rating)
                        if possible:
                            cases[index].add((*prefix, "possible", block))
                        if guaranteed:
                            cases[index].add((*prefix, "guaranteed", block))
    return cases


def summarize(cases):
    tallies = Counter()
    for hits in cases.values():
        keys = {hit[:-1] for hit in hits}
        keys |= {("all", *hit[1:]) for hit in keys}
        tallies.update(".".join(key) for key in keys)
    return dict(sorted(tallies.items()))


def run(directory):
    visual = read_table(directory, "Vis_audit_case1.csv",
                        ["Time (elapsed since chunk start)", "end", "Note", "Seconds"])
    acoustic = read_table(directory, "Aco_audit_case1.csv",
                           ["Time (elapsed since chunk start)", "end", "Code", "Note"])
    actions = visual_rows(visual)
    blocks, acoustic_ledger = acoustic_rows(acoustic)
    nominal = compare(actions, blocks, 0, 0)
    primary = compare(actions, blocks, 0, 5)
    scenarios = {}
    for clock, propagation in itertools.product(range(-5, 6), (0, 1, 4)):
        scenarios[f"{clock:+d}s/{propagation / 4:.2f}s"] = summarize(
            compare(actions, blocks, 4 * clock, 4 + propagation))
    details = {
        "visual": VISUAL,
        "acoustic": acoustic_ledger,
        "actions": actions,
        "nominal_matches": {idx: sorted(hits) for idx, hits in nominal.items()},
        "primary_matches": {idx: sorted(hits) for idx, hits in primary.items()},
        "tipping": {
            idx: [[block, ("start", "completion")[end_index], stamp, time - stamp,
                   min(time - stamp, 10 - (time - stamp))]
                  for block, _, _, endpoints in blocks
                  for end_index, stamp in enumerate(endpoints)
                  if stamp is not None and 0 < time - stamp <= 10]
            for idx, _, time, _ in actions
        },
    }
    summary = {
        "visual_rows": len(visual),
        "acoustic_rows": len(acoustic),
        "actions": len(actions),
        "visual_dispositions": dict(sorted(Counter(
            value if isinstance(value, str) else value[1] for value in VISUAL.values()).items())),
        "acoustic_blocks": dict(sorted(Counter(kind for _, kind, _, _ in blocks).items())),
        "missing_completions": sum(end is None for _, _, _, (_, end) in blocks),
        "nominal": summarize(nominal),
        "primary": summarize(primary),
        "leave_actor_out": {
            actor: [sum(value != actor for _, value, _, _ in actions),
                    summarize({i: nominal[i] for i, value, _, _ in actions if value != actor}),
                    summarize({i: primary[i] for i, value, _, _ in actions if value != actor})]
            for actor in sorted({actor for _, actor, _, _ in actions})
        },
        "scenarios": scenarios,
    }
    return summary, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    summary, details = run(args.directory)
    print(json.dumps(summary, indent=2))
    if args.details is not None:
        with args.details.open("x", encoding="utf-8") as stream:
            json.dump(details, stream, indent=2)
            stream.write("\n")


if __name__ == "__main__":
    main()
