"""AMI floor choice on the meeting annotations used in #2486."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import file_digest, sha256
from itertools import accumulate
import json
import random
import re
from statistics import mean
from xml.etree import ElementTree as ET
from zipfile import ZipFile


PIN = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
SESSIONS = """ES2008a ES2008b ES2009c ES2009d IS1000a IS1001a IS1001b IS1001c
IS1003b IS1003d IS1006b IS1006d IS1008a IS1008b IS1008c IS1008d TS3005a TS3005b""".split()
ROLES = "ABCD"
NITE = "{http://nite.sourceforge.net/}"
GUARDS = (Decimal("0.05"), Decimal("0.10"))
REF = re.compile(r"id\(([^()]+)\)(?:\.\.id\(([^()]+)\))?")


@dataclass(frozen=True)
class Act:
    order: int
    key: str
    role: str
    label: str
    kind: str
    start: Decimal
    end: Decimal


class Stream:
    def __init__(self, words):
        self.words = words
        self.starts = tuple(left for left, _ in words)
        self.ends = tuple(sorted(right for _, right in words))
        self.running_end = tuple(accumulate((right for _, right in words), max))

    def overlaps(self, start, end):
        stop = bisect_left(self.starts, end)
        return stop > 0 and (
            self.running_end[stop - 1] > start or bisect_right(self.starts, start) < stop
        )

    def ongoing(self, t):
        stop = bisect_left(self.starts, t)
        return stop > 0 and self.running_end[stop - 1] > t

    def previous(self, start):
        i = bisect_left(self.ends, start)
        return self.ends[i - 1] if i else None

    def first(self, t):
        i = bisect_left(self.starts, t)
        if i < len(self.starts) and self.starts[i] <= t + 2:
            return self.starts[i]
        return None

    def prefix(self, t):
        return Stream(self.words[:bisect_right(self.starts, t)])


def load(archive, session, duration):
    streams, acts, rejected = {}, [], []
    for role in ROLES:
        prefix = f"{session}.{role}"
        filename = f"{prefix}.words.xml"
        nodes = list(ET.fromstring(archive.read(f"words/{filename}")))
        positions, timed = {}, {}
        last = Decimal(0)
        for i, node in enumerate(nodes):
            key = node.get(NITE + "id")
            if key:
                if key in positions:
                    raise ValueError("duplicate word index")
                positions[key] = i
            if node.tag == "w" and node.get("punc") != "true":
                start = Decimal(node.get("starttime", "NaN"))
                end = Decimal(node.get("endtime", "NaN"))
                if not (start.is_finite() and end.is_finite() and last <= start <= end <= duration):
                    raise ValueError("invalid lexical times")
                last = start
                timed[i] = (start, end)
        streams[role] = Stream(tuple(timed.values()))
        nodes = ET.fromstring(archive.read(f"dialogueActs/{prefix}.dialog-act.xml"))
        for i, node in enumerate(nodes):
            if node.tag != "dact":
                continue
            key = node.get(NITE + "id", f"{role}:{i}")
            children = [child.get("href", "") for child in node if child.tag == NITE + "child"]
            types = [child.get("href") for child in node if child.get("role") == "da-aspect"]
            tokens = []
            if len(children) == 1 and len(types) == 1 and types[0]:
                file, _, pointer = children[0].partition("#")
                match = REF.fullmatch(pointer)
                if file == filename and match:
                    lo = positions.get(match[1], -1)
                    hi = positions.get(match[2] or match[1], -1)
                    if 0 <= lo <= hi:
                        tokens = [timed[j] for j in range(lo, hi + 1) if j in timed]
            if not tokens:
                rejected.append((key, "malformed or no lexical tokens"))
                continue
            start, end = min(t[0] for t in tokens), max(t[1] for t in tokens)
            if start >= end:
                rejected.append((key, "nonpositive act duration"))
                continue
            label = node.get("addressee")
            if label not in set(ROLES) - {role}:
                rejected.append((key, "no single other addressee"))
                continue
            acts.append(Act(i, key, role, label, types[0], start, end))
    return streams, acts, rejected


def gates(anchor, streams, duration, ties, allow_overlap):
    start, end = anchor.start, anchor.end
    if ties[end] > 1:
        return "tied anchors", None
    if end + 2 > duration:
        return "insufficient follow-up", None
    if any(stream.ongoing(end) for stream in streams.values()):
        return "speech continuing across decision", None
    peers = {role: stream for role, stream in streams.items() if role != anchor.role}
    if not allow_overlap and any(stream.overlaps(start, end) for stream in peers.values()):
        return "within-cue overlap", None
    latest = {role: stream.previous(start) for role, stream in peers.items()}
    if any(value is None or start - value > 60 for value in latest.values()):
        return "missing peer history", None
    newest = max(latest.values())
    if start - newest > 10:
        return "no recent speaker", None
    choices = [role for role in latest if latest[role] == newest]
    if len(choices) != 1:
        return "recency tie", None
    return "eligible", choices[0]


def outcome(starts, t, guard):
    present = sorted((start, role) for role, start in starts.items() if start is not None)
    if not present:
        return "none"
    first, role = present[0]
    if first == t or (len(present) > 1 and present[1][0] - first <= guard):
        return "ambiguous"
    return role


def classify(session, team, streams, acts, duration, allow_overlap):
    rows, excluded = [], []
    ties = Counter(act.end for act in acts)
    last = Decimal(-2)
    for cue in sorted(acts, key=lambda item: (item.end, item.role, item.order)):
        state, recent = gates(cue, streams, duration, ties, allow_overlap)
        masked = {role: stream.prefix(cue.end) for role, stream in streams.items()}
        assert (state, recent) == gates(cue, masked, duration, ties, allow_overlap)
        if state == "eligible" and cue.end - last < 2:
            state = "within earlier retained window"
        if state != "eligible":
            excluded.append((cue.key, state))
            continue
        last = cue.end
        past = [
            act for act in acts
            if act.role == cue.role and act.kind == cue.kind and 0 < cue.start - act.end <= 120
        ]
        decoy = min(past, key=lambda act: (-act.end, act.order), default=None)
        starts = {role: stream.first(cue.end) for role, stream in streams.items()}
        targets = [outcome(starts, cue.end, guard) for guard in GUARDS]
        rows.append([
            session, team, cue.key, str(cue.end), cue.role, cue.label, recent,
            decoy.label if decoy else None, *targets,
        ])
    return rows, excluded


def team_members(metadata):
    names = {}
    for session in SESSIONS:
        meeting = metadata[session]
        speakers = [speaker for speaker in meeting if speaker.tag == "speaker"]
        by_role = {speaker.get("nxt_agent"): speaker.get("global_name") for speaker in speakers}
        if set(by_role) != set(ROLES) or len(speakers) != 4 or not all(by_role.values()):
            raise ValueError("incomplete participant metadata")
        if len(set(by_role.values())) != 4:
            raise ValueError("duplicate participant within meeting")
        names.setdefault(session[:-1], set()).update(by_role.values())
    groups = {team: {team} for team in names}
    for team in sorted(names):
        for other in sorted(names):
            if names[team] & names[other]:
                union = groups[team] | groups[other]
                groups.update({label: union for label in union})
    return {team: "+".join(sorted(group)) for team, group in groups.items()}


def summary(rows, column=8, worst=False, decoy=False):
    counts = defaultdict(Counter)
    for row in rows:
        _, team, _, _, caller, label, recent, historic, *_ = row
        if label == recent or (decoy and historic is None):
            continue
        result = row[column]
        if result == "ambiguous" and not worst:
            continue
        result = recent if result == "ambiguous" else result
        count = counts[team]
        count["n"] += 1
        count["address"] += result == label
        count["recency"] += result == recent
        count["earlier"] += result == historic
        count["caller"] += result == caller
        count["none"] += result == "none"
        count["fourth"] += result not in {label, recent, caller, "none"}
    if not counts:
        return {"teams": {}, "n": 0}
    blocks = [counts[team] for team in sorted(counts)]
    differences = [(c["address"] - c["recency"]) / c["n"] for c in blocks]
    rng = random.Random(20261226)
    boots = sorted(mean(rng.choice(differences) for _ in blocks) for _ in range(10000))
    return {
        "teams": dict(counts), "n": sum(c["n"] for c in blocks),
        **{key: mean(c[key] / c["n"] for c in blocks) for key in ("address", "recency", "earlier")},
        "gain": mean(differences), "interval": [boots[249], boots[9749]],
        "omit": [mean(v for j, v in enumerate(differences) if j != i)
                 for i in range(len(blocks))] if len(blocks) > 1 else [],
    }


def digest(rows):
    encoded = json.dumps(sorted(rows), separators=(",", ":")).encode("ascii")
    return sha256(encoded).hexdigest()


def run(path, cases=None):
    with open(path, "rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != PIN:
            raise ValueError("unexpected archive digest")
    main, overlap, private, session_drops = [], [], [], {}
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read("corpusResources/meetings.xml"))
        metadata = {m.get("observation"): m for m in root if m.get("observation") in SESSIONS}
        groups = team_members(metadata)
        for session in SESSIONS:
            try:
                duration = Decimal(metadata[session].get("duration", "NaN"))
                if not duration.is_finite() or duration <= 0:
                    raise ValueError("invalid session duration")
                streams, acts, rejected = load(archive, session, duration)
            except (KeyError, ValueError, ArithmeticError) as exc:
                session_drops[session] = str(exc)
                continue
            group = groups[session[:-1]]
            rows, blocked = classify(session, group, streams, acts, duration, False)
            relaxed, blocked_relaxed = classify(session, group, streams, acts, duration, True)
            main.extend(rows)
            overlap.extend(relaxed)
            private.append([session, rejected, blocked, blocked_relaxed])
    primary = summary(main)
    coverage = Counter(reason for _, rejected, blocked, _ in private for _, reason in rejected + blocked)
    outcome_coverage = Counter(
        "ambiguous disagreement" if row[8] == "ambiguous" and row[5] != row[6]
        else "scored disagreement" if row[5] != row[6] else "agreement" for row in main
    )
    scored_enough = (
        primary["n"] >= 80 and len(primary["teams"]) >= 6
        and sum(c["address"] + c["recency"] for c in primary["teams"].values()) >= 30
    )
    if scored_enough and primary["gain"] >= .05 and primary["interval"][0] > 0 and min(primary["omit"]) > 0:
        verdict = "positive over recency"
    elif scored_enough and primary["interval"][1] < .05:
        verdict = "five-point gain failed"
    else:
        verdict = "unresolved"
    payload = {
        "session_drops": session_drops, "group_map": groups, "exclusions": dict(coverage),
        "roster": len(main), "outcome_coverage": dict(outcome_coverage), "overlap_roster": len(overlap),
        "primary": primary, "worst": summary(main, worst=True), "wide": summary(main, column=9),
        "overlap": summary(overlap), "earlier": summary(main, decoy=True), "verdict": verdict,
        "primary_digest": digest(main), "overlap_digest": digest(overlap),
    }
    if cases:
        with open(cases, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"primary": main, "overlap": overlap, "excluded": private}, handle)
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--cases", help="Private case and exclusion audit file")
    opts = parser.parse_args()
    run(opts.archive, opts.cases)
