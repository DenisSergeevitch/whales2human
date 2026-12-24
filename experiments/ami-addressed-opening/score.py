"""Score the AMI addressee pace forecast using local manual annotations."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import re
from statistics import mean
import xml.etree.ElementTree as ET
from zipfile import ZipFile

PIN = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
SESSIONS = """ES2008a ES2008b ES2009c ES2009d IS1000a IS1001a IS1001b IS1001c
              IS1003b IS1003d IS1006b IS1006d IS1008a IS1008b IS1008c IS1008d
              TS3005a TS3005b""".split()
PEOPLE = "ABCD"
NS = "{http://nite.sourceforge.net/}"
GAP = Decimal("0.5")
GUARD = Decimal("0.25")
HORIZON = 16


@dataclass(frozen=True)
class Run:
    starts: tuple
    end: Decimal


@dataclass(frozen=True)
class Act:
    key: str
    order: int
    person: str
    addressee: str
    kind: str
    run: Run


def speech_runs(words):
    runs = []
    starts = []
    end = Decimal(0)
    for left, right in words:
        if starts and left > end + GAP:
            runs.append(Run(tuple(starts), end))
            starts = []
        end = max(end, right) if starts else right
        starts.append(left)
    if starts:
        runs.append(Run(tuple(starts), end))
    return runs


def pace(run):
    times = run.starts[:5]
    if len(times) == 5 and all(a < b for a, b in zip(times, times[1:])):
        return math.log(float(times[-1] - times[0]))
    return None


def read_session(archive, session):
    words, acts, known_starts = {}, [], {}
    for person in PEOPLE:
        prefix = f"{session}.{person}"
        word_root = ET.fromstring(archive.read(f"words/{prefix}.words.xml"))
        indexed = {node.get(NS + "id"): i for i, node in enumerate(word_root)}
        times = {}
        last = Decimal(0)
        for i, word in enumerate(word_root):
            if word.tag != "w" or word.get("punc") == "true":
                continue
            left = Decimal(word.get("starttime", "NaN"))
            right = Decimal(word.get("endtime", "NaN"))
            if not left.is_finite() or not right.is_finite() or not last <= left <= right:
                return None
            last = left
            times[i] = (left, right)
        words[person] = list(times.values())
        root = ET.fromstring(archive.read(f"dialogueActs/{prefix}.dialog-act.xml"))
        for order, node in enumerate(root):
            ranges = [child.get("href", "") for child in node if child.tag == NS + "child"]
            kinds = [child.get("href") for child in node if child.get("role") == "da-aspect"]
            if len(ranges) != 1:
                continue
            endpoints = re.findall(r"id\(([^)]+)\)", ranges[0])
            if not endpoints or any(key not in indexed for key in endpoints):
                continue
            lo, hi = indexed[endpoints[0]], indexed[endpoints[-1]]
            tokens = [times[i] for i in range(lo, hi + 1) if i in times]
            if not tokens:
                continue
            key = node.get(NS + "id")
            known_starts[key] = (person, tokens[0][0])
            if len(kinds) == 1:
                run = Run(tuple(left for left, _ in tokens), max(right for _, right in tokens))
                if pace(run) is not None:
                    acts.append(Act(key, order, person, node.get("addressee"), kinds[0], run))

    answers = defaultdict(set)
    root = ET.fromstring(archive.read(f"dialogueActs/{session}.adjacency-pairs.xml"))
    for node in root:
        pointers = {child.get("role"): child.get("href", "") for child in node}
        source = pointers.get("source", "").partition("#id(")[2].removesuffix(")")
        target = pointers.get("target", "").partition("#id(")[2].removesuffix(")")
        if source and target in known_starts:
            answers[source].add(known_starts[target])
    return words, acts, answers


def past_state(runs, issue):
    history = [run for run in runs if run.starts[0] <= issue]
    if not history or history[-1].end > issue - GAP:
        return None
    recency = issue - history[-1].end
    for run in reversed(history):
        if issue - run.end > 60:
            break
        value = pace(run)
        if value is not None:
            return recency, value
    return None


def roster(words, runs, acts, duration, masked=False):
    current = [a for a in acts if a.addressee in set(PEOPLE) and a.addressee != a.person]
    counts = Counter(a.run.starts[4] for a in current)
    last = Decimal(-HORIZON)
    for act in sorted(current, key=lambda a: a.run.starts[4]):
        issue = act.run.starts[4]
        if counts[issue] > 1 or issue - last < HORIZON or issue + HORIZON > duration:
            continue
        states = {}
        for person in PEOPLE:
            if person != act.person:
                available = runs[person]
                if masked:
                    starts = [left for left, _ in words[person]]
                    available = speech_runs(words[person][:bisect_right(starts, issue)])
                states[person] = past_state(available, issue)
        addressed = states.pop(act.addressee)
        bystanders = [(state, person) for person, state in states.items() if state is not None]
        if addressed is None or not bystanders:
            continue
        state, bystander = min(bystanders, key=lambda item: (abs(addressed[0] - item[0][0]), item[1]))
        first = act.run.starts[0]
        older = min(
            (
                a for a in acts
                if a.person == act.person and a.kind == act.kind and first - 120 <= a.run.end < first
            ),
            key=lambda a: (-a.run.end, a.run.starts[0], a.order),
            default=None,
        )
        yield act, bystander, addressed[1], state[1], older
        last = issue


def first_outcome(runs, issue):
    run = next((r for r in runs if r.starts[0] > issue), None)
    if run is None:
        return "unobserved", None, None
    delay = run.starts[0] - issue
    if delay <= GUARD:
        return "early", None, run.starts[0]
    if delay > HORIZON:
        return "late", None, run.starts[0]
    value = pace(run)
    if value is None or run.starts[4] > issue + HORIZON:
        return "short_or_unordered", None, run.starts[0]
    return "scored", value, run.starts[0]


def errors(target, history, cue, older):
    if target is None:
        return None
    return [
        abs(target - history),
        abs(target - (0.9 * history + 0.1 * cue)),
        None if older is None else abs(target - (0.9 * history + 0.1 * older)),
    ]


def case_rows(archive):
    metadata = ET.fromstring(archive.read("corpusResources/meetings.xml"))
    durations = {m.get("observation"): Decimal(m.get("duration")) for m in metadata}
    dropped, rows = [], []
    for session in SESSIONS:
        content = read_session(archive, session)
        if content is None:
            dropped.append(session)
            continue
        words, acts, answers = content
        runs = {person: speech_runs(stream) for person, stream in words.items()}
        assigned = list(roster(words, runs, acts, durations[session]))
        assert assigned == list(roster(words, runs, acts, durations[session], masked=True)), session
        for act, bystander, past_b, past_c, decoy in assigned:
            issue = act.run.starts[4]
            b_status, b_value, b_start = first_outcome(runs[act.addressee], issue)
            c_status, c_value, _ = first_outcome(runs[bystander], issue)
            linked = b_status == "scored" and any(
                person == act.addressee and abs(start - b_start) <= GUARD
                for person, start in answers[act.key]
            )
            cue = pace(act.run)
            older = None if decoy is None else pace(decoy.run)
            rows.append([
                session, act.key, str(issue), act.addressee, bystander,
                None if decoy is None else decoy.key, b_status, c_status, linked,
                errors(b_value, past_b, cue, older), errors(c_value, past_c, cue, older),
            ])
    return dropped, rows


def team_stats(rows, decoy=False):
    by_team = defaultdict(list)
    for row in rows:
        by_team[row[0][:-1]].append(row)
    results = {}
    for team, block in sorted(by_team.items()):
        width = 3 if decoy else 2
        b = [mean(row[9][i] for row in block) for i in range(width)]
        c = [mean(row[10][i] for row in block) for i in range(width)]
        interaction = mean((row[9][0] - row[9][1]) - (row[10][0] - row[10][1]) for row in block)
        results[team] = [len(block), b, c, interaction]
    return results


def show(label, results):
    if not results:
        print(f"{label}: no complete pairs")
        return
    values = list(results.values())
    b = [mean(v[1][i] for v in values) for i in range(len(values[0][1]))]
    c = [mean(v[2][i] for v in values) for i in range(len(values[0][2]))]
    interaction = mean(v[3] for v in values)
    print(f"{label}: pairs={sum(v[0] for v in values)} teams={len(values)}")
    print("  B", " ".join(f"{error:.6f}" for error in b),
          "C", " ".join(f"{error:.6f}" for error in c), f"interaction={interaction:+.6f}")
    if label == "primary":
        for team, (n, by_b, by_c, delta) in results.items():
            print(f"  {team} n={n} B={by_b[0]-by_b[1]:+.6f} C={by_c[0]-by_c[1]:+.6f} D={delta:+.6f}")
        null = [abs(mean(s * v[3] for s, v in zip(signs, values)))
                for signs in product((-1, 1), repeat=len(values))]
        numerator = sum(value >= abs(interaction) - 1e-12 for value in null)
        print(f"  sign flips={numerator}/{len(null)}")
        drops = [mean(v[3] for j, v in enumerate(values) if j != i) for i in range(len(values))]
        print(f"  leave-one-team-out {min(drops):+.6f} to {max(drops):+.6f}")


def fingerprint(rows):
    def rounded(block):
        return None if block is None else [None if x is None else round(x, 9) for x in block]

    canonical = [row[:9] + [rounded(row[9]), rounded(row[10])] for row in rows]
    return hashlib.sha256(json.dumps(canonical, separators=(",", ":")).encode()).hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", type=Path, help="write private case-level outcomes as JSON")
    args = parser.parse_args()
    with args.archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != PIN:
            raise SystemExit("AMI archive SHA-256 mismatch")
    with ZipFile(args.archive) as archive:
        dropped, rows = case_rows(archive)
    if args.cases:
        args.cases.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print("Excluded timing:", ", ".join(dropped))
    print("Issues:", len(rows), "with older cue:", sum(row[5] is not None for row in rows))
    print("Mask check: all issues unchanged")
    for role, column in (("B", 6), ("C", 7)):
        print(role, dict(sorted(Counter(row[column] for row in rows).items())))
    complete = [row for row in rows if row[9] is not None and row[10] is not None]
    show("primary", team_stats(complete))
    show("older-cue comparison", team_stats([row for row in complete if row[5] is not None], decoy=True))
    show("linked diagnostic", team_stats([row for row in complete if row[8]]))
    print("Case SHA-256:", fingerprint(rows))


if __name__ == "__main__":
    main()
