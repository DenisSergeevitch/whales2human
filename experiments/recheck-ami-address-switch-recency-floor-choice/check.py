"""Rebuild the AMI floor-choice rows with DOM and direct interval comparisons."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import file_digest, sha256
import json
from random import Random
from xml.dom.minidom import parseString
from zipfile import ZipFile


HASH = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
TEAMS = {
    "ES2008": "ab", "ES2009": "cd", "IS1000": "a", "IS1001": "abc",
    "IS1003": "bd", "IS1006": "bd", "IS1008": "abcd", "TS3005": "ab",
}
CHANNELS = frozenset(("A", "B", "C", "D"))
MEETINGS = tuple(team + letter for team, letters in TEAMS.items() for letter in letters)


def children(node):
    return [n for n in node.childNodes if n.nodeType == n.ELEMENT_NODE]


def xml(zipfile, path):
    return parseString(zipfile.read(path)).documentElement


def group_map(meta):
    identities = {}
    for meeting in MEETINGS:
        people = [n for n in children(meta[meeting]) if n.tagName == "speaker"]
        assert {n.getAttribute("nxt_agent") for n in people} == CHANNELS
        labels = {n.getAttribute("global_name") for n in people}
        assert len(labels) == 4 and "" not in labels
        identities.setdefault(meeting[:-1], set()).update(labels)
    connected = {}
    for team in identities:
        reached = {team}
        while True:
            related = reached | {
                other for other, names in identities.items()
                if any(names & identities[prior] for prior in reached)
            }
            if related == reached:
                break
            reached = related
        connected[team] = "+".join(sorted(reached))
    return connected


def word_range(links, expected_file, positions):
    if len(links) != 1:
        return None
    filename, marker, locator = links[0].partition("#")
    refs = locator.split("..")
    if filename != expected_file or not marker or len(refs) not in (1, 2):
        return None
    ids = []
    for ref in refs:
        if not ref.startswith("id(") or not ref.endswith(")") or ref[3:-1] not in positions:
            return None
        ids.append(positions[ref[3:-1]])
    if ids[0] > ids[-1]:
        return None
    return range(ids[0], ids[-1] + 1)


def read_meeting(archive, meeting, duration):
    voices, acts = {}, []
    for voice in sorted(CHANNELS):
        stem = meeting + "." + voice
        filename = stem + ".words.xml"
        words = children(xml(archive, "words/" + filename))
        positions, timed = {}, {}
        previous = Decimal(0)
        for position, node in enumerate(words):
            identifier = node.getAttribute("nite:id")
            if identifier:
                if identifier in positions:
                    raise ValueError("duplicate word index")
                positions[identifier] = position
            if node.tagName != "w" or node.getAttribute("punc") == "true":
                continue
            begin = Decimal(node.getAttribute("starttime") or "NaN")
            finish = Decimal(node.getAttribute("endtime") or "NaN")
            if not (begin.is_finite() and finish.is_finite() and previous <= begin <= finish <= duration):
                raise ValueError("invalid lexical times")
            previous = begin
            timed[position] = begin, finish
        voices[voice] = tuple(timed.values())
        nodes = children(xml(archive, f"dialogueActs/{stem}.dialog-act.xml"))
        for order, node in enumerate(nodes):
            if node.tagName != "dact":
                continue
            addressee = node.getAttribute("addressee")
            if addressee not in CHANNELS or addressee == voice:
                continue
            subs = children(node)
            kinds = [n.getAttribute("href") for n in subs if n.getAttribute("role") == "da-aspect"]
            refs = [n.getAttribute("href") for n in subs if n.localName == "child"]
            interval = word_range(refs, filename, positions)
            if interval is None or len(kinds) != 1 or not kinds[0]:
                continue
            included = [timed[k] for k in interval if k in timed]
            if not included:
                continue
            start = included[0][0]
            end = max(finish for _, finish in included)
            if start < end:
                key = node.getAttribute("nite:id") or f"{voice}:{order}"
                acts.append((end, voice, order, start, addressee, kinds[0], key))
    return voices, sorted(acts)


def derive(meeting, team, streams, acts, duration):
    by_end = Counter(a[0] for a in acts)
    retained = {False: [], True: []}
    last = {False: Decimal(-2), True: Decimal(-2)}
    for end, voice, _, start, label, kind, key in acts:
        if by_end[end] != 1 or end + 2 > duration:
            continue
        if any(left < end < right for stream in streams.values() for left, right in stream):
            continue
        peer_previous = {}
        for other in CHANNELS - {voice}:
            candidate_ends = [right for _, right in streams[other] if start - 60 <= right < start]
            if candidate_ends:
                peer_previous[other] = max(candidate_ends)
        if len(peer_previous) != 3:
            continue
        tail = max(peer_previous.values())
        recent = [other for other, finish in peer_previous.items() if finish == tail]
        if tail < start - 10 or len(recent) != 1:
            continue
        left_overlap = any(
            left < end and right > start for other in CHANNELS - {voice}
            for left, right in streams[other]
        )
        historical = sorted(
            ((-finish, order, target) for finish, speaker, order, _, target, typ, _ in acts
             if speaker == voice and typ == kind and start - 120 <= finish < start),
        )
        earlier = None if not historical else historical[0][2]
        first = sorted(
            (left, other) for other in CHANNELS
            if (left := next((on for on, _ in streams[other] if end <= on <= end + 2), None)) is not None
        )
        outcomes = []
        for gap in (Decimal(".05"), Decimal(".10")):
            if not first:
                outcomes.append("none")
            elif first[0][0] == end or (len(first) > 1 and first[1][0] <= first[0][0] + gap):
                outcomes.append("ambiguous")
            else:
                outcomes.append(first[0][1])
        row = [meeting, team, key, str(end), voice, label, recent[0], earlier, *outcomes]
        for relaxed in (False, True):
            if (relaxed or not left_overlap) and end >= last[relaxed] + 2:
                retained[relaxed].append(row)
                last[relaxed] = end
    return retained[False], retained[True]


def fingerprint(rows):
    return sha256(json.dumps(sorted(rows), separators=(",", ":")).encode("ascii")).hexdigest()


def count(rows, selector=8, pessimistic=False, just_prior=False):
    by_team = defaultdict(list)
    for row in rows:
        _, team, _, _, speaker, addr, last, prior, *_ = row
        winner = row[selector]
        if addr == last or (just_prior and prior is None) or (winner == "ambiguous" and not pessimistic):
            continue
        if winner == "ambiguous":
            winner = last
        by_team[team].append((winner == addr, winner == last, winner == prior, winner == speaker,
                              winner not in {addr, last, speaker, "none"}, winner == "none"))
    stats = {}
    for team, results in sorted(by_team.items()):
        stats[team] = dict(zip(("address", "recency", "earlier", "caller", "fourth", "none"),
                               map(sum, zip(*results))))
        stats[team]["n"] = len(results)
    if not stats:
        return {"n": 0, "teams": {}}
    n = len(stats)
    rates = {rule: sum(Fraction(c[rule], c["n"]) for c in stats.values()) / n
             for rule in ("address", "recency", "earlier")}
    differences = [Fraction(c["address"] - c["recency"], c["n"]) for c in stats.values()]
    rng = Random(20261226)
    simulation = sorted(sum(differences[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    omissions = [(sum(differences) - part) / (n - 1) for part in differences] if n > 1 else []
    return {
        "teams": stats, "n": sum(c["n"] for c in stats.values()),
        **{rule: float(rate) for rule, rate in rates.items()},
        "gain": float(rates["address"] - rates["recency"]),
        "interval": [float(simulation[249]), float(simulation[9749])],
        "omit": list(map(float, omissions)),
    }


def walk(path):
    with open(path, "rb") as handle:
        assert file_digest(handle, "sha256").hexdigest() == HASH
    main, overlap, dropped = [], [], {}
    with ZipFile(path) as archive:
        meta = {n.getAttribute("observation"): n for n in children(xml(archive, "corpusResources/meetings.xml"))}
        groups = group_map(meta)
        for meeting in MEETINGS:
            try:
                duration = Decimal(meta[meeting].getAttribute("duration") or "NaN")
                if not duration.is_finite() or duration <= 0:
                    raise ValueError("invalid session duration")
                streams, acts = read_meeting(archive, meeting, duration)
            except (KeyError, ValueError, ArithmeticError) as exc:
                dropped[meeting] = str(exc)
                continue
            strict, relaxed = derive(meeting, groups[meeting[:-1]], streams, acts, duration)
            main.extend(strict)
            overlap.extend(relaxed)
    return {
        "session_drops": dropped, "group_map": groups, "roster": len(main), "overlap_roster": len(overlap),
        "primary": count(main), "wide": count(main, selector=9), "worst": count(main, pessimistic=True),
        "overlap": count(overlap), "earlier": count(main, just_prior=True),
        "primary_digest": fingerprint(main), "overlap_digest": fingerprint(overlap),
    }


def compare(reader, scored):
    for key, observed in reader.items():
        expected = scored[key]
        if key not in {"primary", "wide", "worst", "overlap", "earlier"}:
            assert observed == expected, key
            continue
        assert observed["teams"] == expected["teams"] and observed["n"] == expected["n"], key
        if not observed["n"]:
            continue
        for measure in ("address", "recency", "earlier", "gain"):
            assert abs(observed[measure] - expected[measure]) < 1e-12, (key, measure)
        for measure in ("interval", "omit"):
            assert len(observed[measure]) == len(expected[measure]), (key, measure)
            for a, b in zip(observed[measure], expected[measure]):
                assert abs(a - b) < 1e-12, (key, measure)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--against", help="Optional path to the scorer's JSON output")
    opts = parser.parse_args()
    result = walk(opts.archive)
    if opts.against:
        with open(opts.against, encoding="utf-8-sig") as reference:
            compare(result, json.load(reference))
        result["comparison"] = "agree on both case digests and all scores"
    print(json.dumps(result, indent=2, sort_keys=True))
