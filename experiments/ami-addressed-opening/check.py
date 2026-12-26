"""Independently recount the AMI forecasts using DOM and integer microseconds."""

from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import file_digest, sha256
from itertools import product
from math import log
import json
from pathlib import Path
import sys
from xml.dom.minidom import parseString
from zipfile import ZipFile

PIN = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
EXPECTED = "e5e2f4b95daeee83b3f4ec57d09edc58f04c649aa01c953f67bc65f87b5af7d9"
TEAMS = {
    "ES2008": "ab", "ES2009": "cd", "IS1000": "a", "IS1001": "abc",
    "IS1003": "bd", "IS1006": "bd", "IS1008": "abcd", "TS3005": "ab",
}
ROLES = frozenset("ABCD")
SECOND = 1_000_000
HORIZON = 16 * SECOND
QUIET = SECOND // 2
MARGIN = SECOND // 4


def micros(seconds):
    amount = Decimal(seconds) * SECOND
    if not amount.is_finite() or amount != int(amount):
        raise ValueError("invalid timestamp")
    return int(amount)


def elements(node):
    return [child for child in node.childNodes if child.nodeType == child.ELEMENT_NODE]


def xml(archive, folder, name):
    return parseString(archive.read(f"{folder}/{name}.xml")).documentElement


def range_keys(href):
    return [part.split(")", 1)[0] for part in href.split("id(")[1:]]


def span(starts):
    opening = starts[:5]
    if len(opening) < 5 or sorted(set(opening)) != opening:
        return None
    return opening[-1] - opening[0]


def onsets_and_ends(archive, session, role):
    words = elements(xml(archive, "words", f"{session}.{role}.words"))
    ids = [node.getAttribute("nite:id") for node in words]
    timed = {}
    latest = 0
    for i, node in enumerate(words):
        if node.tagName == "w" and node.getAttribute("punc") != "true":
            start = node.getAttribute("starttime")
            try:
                ticks = micros(start), micros(node.getAttribute("endtime"))
            except ArithmeticError as exc:
                raise ValueError("invalid lexical timing") from exc
            if not latest <= ticks[0] <= ticks[1]:
                raise ValueError("invalid lexical order")
            latest = ticks[0]
            timed[i] = (*ticks, str(Decimal(start)))
    return dict(zip(ids, range(len(ids)))), timed


def read_acts(archive, session, role, positions, times):
    decoded = []
    for rank, node in enumerate(elements(xml(archive, "dialogueActs", f"{session}.{role}.dialog-act"))):
        children = elements(node)
        ranges = [n.getAttribute("href") for n in children if n.localName == "child"]
        if len(ranges) != 1:
            continue
        ids = range_keys(ranges[0])
        if not ids or any(key not in positions for key in ids):
            continue
        mask = range(positions[ids[0]], positions[ids[-1]] + 1)
        words = [times[key] for key in mask if key in times]
        if not words:
            continue
        kinds = [n.getAttribute("href") for n in children if n.getAttribute("role") == "da-aspect"]
        size = span([w[0] for w in words])
        decoded.append({
            "rank": rank, "id": node.getAttribute("nite:id"), "from": role,
            "to": node.getAttribute("addressee"), "start": words[0][0],
            "end": max(w[1] for w in words), "span": size,
            "type": kinds[0] if len(kinds) == 1 else None,
            "issue": words[4][0] if size is not None else None,
            "issue_text": words[4][2] if size is not None else None,
        })
    return decoded


def windows(words):
    cluster = []
    boundary = -QUIET - 1
    for on, off, _ in words:
        if on > boundary + QUIET:
            if cluster:
                yield cluster, boundary
            cluster = []
        cluster.append(on)
        boundary = max(off, boundary)
    if cluster:
        yield cluster, boundary


def latest_state(stream, issue):
    prior = [(on, off, text) for on, off, text in stream if on <= issue]
    past = list(windows(prior))
    if not past or issue - past[-1][1] < QUIET:
        return None
    eligible = [
        span(starts) for starts, end in past
        if issue - end <= 60 * SECOND and span(starts) is not None
    ]
    if not eligible:
        return None
    return issue - past[-1][1], log(eligible[-1] / SECOND)


def first_five_after(stream, issue):
    first = next((run for run, _ in windows(stream) if run[0] > issue), None)
    if first is None:
        return "unobserved", None, None
    if first[0] - issue <= MARGIN:
        return "early", None, first[0]
    if first[0] - issue > HORIZON:
        return "late", None, first[0]
    length = span(first)
    if length is None or first[4] - issue > HORIZON:
        return "short_or_unordered", None, first[0]
    return "scored", log(length / SECOND), first[0]


def compare(target, previous, fresh, decoy):
    if target is None:
        return None
    return [
        round(abs(target - (previous * 0.9 + alternative * 0.1)), 9)
        if alternative is not None else None
        for alternative in [previous, fresh, decoy]
    ]


def rebuild(archive, session, duration):
    streams, acts = {}, []
    for role in sorted(ROLES):
        positions, clock = onsets_and_ends(archive, session, role)
        streams[role] = list(clock.values())
        acts.extend(read_acts(archive, session, role, positions, clock))

    by_id = {act["id"]: act for act in acts}
    linked = defaultdict(list)
    for pair in elements(xml(archive, "dialogueActs", f"{session}.adjacency-pairs")):
        fields = {}
        for p in elements(pair):
            ids = range_keys(p.getAttribute("href"))
            if ids:
                fields[p.getAttribute("role")] = ids[0]
        if fields.get("target") in by_id:
            linked[fields.get("source")].append(by_id[fields["target"]])

    typed = [act for act in acts if act["span"] is not None and act["type"] is not None]
    candidates = sorted(
        (act for act in typed if act["to"] in ROLES - {act["from"]}),
        key=lambda act: act["issue"],
    )
    tied = Counter(act["issue"] for act in candidates)
    space_until = 0
    for act in candidates:
        time, speaker, addressed = act["issue"], act["from"], act["to"]
        if time < space_until or time + HORIZON > duration or tied[time] != 1:
            continue
        b_past = latest_state(streams[addressed], time)
        if b_past is None:
            continue
        choices = []
        for role in sorted(ROLES - {speaker, addressed}):
            state = latest_state(streams[role], time)
            if state is not None:
                choices.append((abs(state[0] - b_past[0]), role, state[1]))
        if not choices:
            continue
        _, other, c_past = min(choices)
        previous = sorted(
            (a for a in typed if a["from"] == speaker and a["type"] == act["type"]
             and 0 < act["start"] - a["end"] <= 120 * SECOND),
            key=lambda a: (a["end"], -a["start"], -a["rank"]),
        )
        decoy = previous[-1] if previous else None
        cue = log(act["span"] / SECOND)
        older = log(decoy["span"] / SECOND) if decoy else None
        sb, b, b_at = first_five_after(streams[addressed], time)
        sc, c, _ = first_five_after(streams[other], time)
        is_linked = sb == "scored" and any(
            answer["from"] == addressed and abs(answer["start"] - b_at) <= MARGIN
            for answer in linked[act["id"]]
        )
        yield [
            session, act["id"], act["issue_text"], addressed, other, decoy["id"] if decoy else None,
            sb, sc, is_linked, compare(b, b_past[1], cue, older), compare(c, c_past, cue, older),
        ]
        space_until = time + HORIZON


def main(path):
    with Path(path).open("rb") as data:
        if file_digest(data, "sha256").hexdigest() != PIN:
            raise SystemExit("AMI archive SHA-256 mismatch")
    rows, dropped = [], []
    sessions = {team + suffix for team, suffixes in TEAMS.items() for suffix in suffixes}
    with ZipFile(path) as archive:
        durations = {
            node.getAttribute("observation"): micros(node.getAttribute("duration"))
            for node in elements(xml(archive, "corpusResources", "meetings"))
            if node.getAttribute("observation") in sessions
        }
        for team, suffixes in TEAMS.items():
            for suffix in suffixes:
                session = team + suffix
                try:
                    rows.extend(rebuild(archive, session, durations[session]))
                except ValueError:
                    dropped.append(session)
    signature = sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
    assert signature == EXPECTED, signature
    pairs = [row for row in rows if row[-2] is not None and row[-1] is not None]
    team_effects = defaultdict(list)
    for row in pairs:
        b, c = row[-2:]
        team_effects[row[0][:-1]].append((b[0] - b[1]) - (c[0] - c[1]))
    values = [sum(v) / len(v) for v in team_effects.values()]
    total = sum(values)
    extreme = sum(
        abs(sum(s * v for s, v in zip(signs, values))) >= abs(total) - 1e-8
        for signs in product([-1, 1], repeat=len(values))
    )
    print(f"Matched {len(rows)} issues, {len(pairs)} complete pairs, {len(team_effects)} teams")
    decoys = [row for row in pairs if row[5] is not None]
    print(f"Older-cue comparison: {len(decoys)} complete pairs, "
          f"{len({row[0][:-1] for row in decoys})} teams")
    print(f"Timing exclusions {dropped}; interaction {total / len(values):+.6f}; flips {extreme}/{2**len(values)}")
    print(f"Case SHA-256: {signature}")


if __name__ == "__main__":
    main(sys.argv[1])
