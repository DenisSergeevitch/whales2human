"""Independently reconstruct denial-target rows using DOM and rational clocks."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from statistics import stdev
from xml.dom import minidom
from zipfile import ZipFile

DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
HORIZON = F(5, 2)
GAP = F(1, 10)


def elements(node, tag=None):
    return [child for child in node.childNodes
            if child.nodeType == child.ELEMENT_NODE and (tag is None or child.localName == tag)]


def attrs(node, *keys):
    return tuple(node.getAttribute(key) for key in keys)


def link(href):
    path, sep, location = href.partition("#")
    terms = location.split("..")
    if not sep or not 1 <= len(terms) <= 2:
        return path, []
    if any(not s.startswith("id(") or not s.endswith(")") or not s[3:-1]
           or "(" in s[3:-1] or ")" in s[3:-1] for s in terms):
        return path, []
    return path, [s[3:-1] for s in terms]


def member_ids(node, path, positions, sequence, speech):
    members = set()
    broken = False
    for child in elements(node, "child"):
        file, terms = link(child.getAttribute("href"))
        if file != path or not terms or any(key not in positions for key in terms):
            broken = True
        else:
            left, right = positions[terms[0]], positions[terms[-1]]
            if left > right:
                broken = True
            else:
                members |= speech.keys() & set(sequence[left:right+1])
    return members, broken or not members


def read_role(xml, dialogue, role, map_entries):
    stem = f"{dialogue}.{role}"
    path = stem + ".timed-units.xml"
    speech = {}
    clock = []
    sequence = []
    for node in elements(xml("timed-units/" + path)):
        key, begin, end = attrs(node, "id", "start", "end")
        sequence.append(key)
        if node.localName not in {"tu", "sil", "noi"}:
            continue
        lexical = node.localName == "tu" and any(ch.isalpha() for child in node.childNodes
                                                if child.nodeType == child.TEXT_NODE for ch in child.data)
        try:
            lo, hi = F(begin), F(end)
            valid = 0 <= lo <= hi
        except (ValueError, ZeroDivisionError):
            valid = False
        if not valid and lexical:
            raise ValueError("Bad alphabetic clock")
        if valid and lo < hi:
            clock.append((lo, hi))
            if lexical:
                speech[key] = lo, hi
    positions = {key: i for i, key in enumerate(sequence)}
    if len(sequence) != len(positions):
        raise ValueError("Duplicate timed unit")

    def decode(node):
        return member_ids(node, path, positions, sequence, speech)

    references = []
    denials = []
    for node in elements(xml(f"landmark-refs/{stem}.landmark-refs.xml")):
        if node.localName not in {"landmark_reference", "landmark_denial"}:
            continue
        span, malformed = decode(node)
        pointers = [link(n.getAttribute("href")) for n in elements(node, "pointer")
                    if n.getAttribute("role") == "landmark"]
        target = None
        if len(pointers) == 1:
            filename, ids = pointers[0]
            if filename == "maptask-landmarks.xml" and len(ids) == 1 and ids[0] in map_entries:
                target = ids[0]
        if node.localName == "landmark_reference" and not malformed and target is not None:
            references.append((max(speech[key][1] for key in span), target))
        if node.localName == "landmark_denial" and span:
            denials.append((span, min(speech[key][0] for key in span), malformed, target))

    moves = []
    if role == "f":
        for node in elements(xml(f"moves/{stem}.moves.xml"), "move"):
            span, malformed = decode(node)
            if not malformed:
                moves.append((span, min(speech[key][0] for key in span), *attrs(node, "label", "aban", "meta")))
    return speech, sorted(clock), references, denials, moves


def covered(intervals, start, end):
    origin = edge = None
    for lo, hi in intervals:
        if edge is None or lo > edge + GAP:
            if lo > start:
                return False
            origin, edge = lo, hi
        else:
            edge = max(hi, edge)
        if origin <= start and end <= edge:
            return True
    return False


def read_choices(giver, follower, types, available, shift):
    fspeech, fclock, freferences, denials, moves = follower
    _, gclock, greferences, _, _ = giver
    counts = Counter(k for ids, *_ in moves for k in ids)
    starts = Counter(start for _, start, *_ in moves)
    words_at = defaultdict(list)
    for key, (lo, hi) in fspeech.items():
        words_at[lo].append((key, hi))
    ongoing = set()
    last_end = None
    for lo, starting in sorted(words_at.items()):
        if last_end is not None and lo < last_end:
            ongoing.add(lo)
        last_end = max([hi for _, hi in starting] + ([last_end] if last_end is not None else []))
    for words, start, label, abandoned, meta in moves:
        if label not in available or label == "uncodable" or abandoned == "true_aban" or meta == "true_meta":
            continue
        onset_words = words_at[start]
        if starts[start] != 1 or len(onset_words) != 1 or counts[onset_words[0][0]] != 1 or start in ongoing:
            continue
        t = start + shift
        just_before = t - HORIZON
        history = t - 10
        candidates = sorted(((end, key) for end, key in greferences if history <= end < t and key in types),
                            reverse=True)
        if not candidates or candidates[0][0] < just_before:
            continue
        absent = [(end, key) for end, key in candidates if types[key] == "absent"]
        if not absent:
            continue
        recent_ids = {key for end, key in candidates if end == candidates[0][0]}
        absent_ids = {key for end, key in absent if end == absent[0][0]}
        if len(recent_ids) != 1 or len(absent_ids) != 1 or recent_ids == absent_ids:
            continue
        if not covered(gclock, history, t + HORIZON) or not covered(fclock, start - 10, start + HORIZON):
            continue
        established = set()
        invalid = False
        for span, onset, malformed, target in denials:
            if not (words & span) or (not malformed and onset > start + HORIZON):
                continue
            if malformed or not span <= words or any(counts[k] != 1 for k in span) or target is None:
                invalid = True
                break
            established.add(target)
        if not invalid and len(established) == 1:
            prior = any(start-10 <= end < start and key in recent_ids | absent_ids for end, key in freferences)
            yield t, absent_ids.pop(), recent_ids.pop(), established.pop(), prior


def collect(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected archive version")
    rows = {s: [] for s in (-GAP, F(0), GAP)}
    with ZipFile(path) as archive:
        base = "maptaskv2-2/"
        if b"Attribution-ShareAlike 4.0 International" not in archive.read(base + "00LICENSE.txt"):
            raise ValueError("Expected CC BY-SA 4.0 notice")

        def xml(name):
            return minidom.parseString(archive.read(base + "Data/" + name)).documentElement

        people = {n.getAttribute("id") for n in xml("corpus-resources/maptask-participants.xml").getElementsByTagName("speaker")}
        atlas = {n.getAttribute("id"): {e.getAttribute("id"): e for e in elements(n)
                                       if e.getAttribute("name") not in {"start", "finish"}}
                 for n in xml("corpus-resources/maptask-landmarks.xml").getElementsByTagName("map")}
        vocab = {child.firstChild.data.strip() for code in xml("maptask.xml").getElementsByTagName("code")
                 if code.getAttribute("name") == "move" for node in elements(code, "attribute")
                 if node.getAttribute("name") == "label" for child in elements(node, "value")}
        source = xml("corpus-resources/maptask-corpus.xml").getElementsByTagName("conv")
        if len(source) != 128 or len({n.getAttribute("id") for n in source}) != 128:
            raise ValueError("Unexpected dialogue inventory")
        map_group, person_group = {}, {}
        for node in source:
            name, map_id, quad = attrs(node, "id", "map", "quad")
            group = {str(q): 1+(q-1)%4 for q in range(1, 9)}[quad]
            roles = elements(node)
            if len(roles) != 2 or {n.getAttribute("role") for n in roles} != {"f", "g"}:
                raise ValueError("Invalid role declarations")
            for entry in roles:
                f, ids = link(entry.getAttribute("href"))
                if f != "maptask-participants.xml" or len(ids) != 1 or ids[0] not in people:
                    raise ValueError("Unresolved participant")
                if person_group.setdefault(ids[0], group) != group:
                    raise ValueError("Participant appears in different components")
            if map_group.setdefault(map_id, group) != group:
                raise ValueError("Map appears in different components")
            entries = atlas[map_id]
            aliases = {("same", "1", "1"): "shared", ("dif_f01", "1", "0"): "absent"}
            types = {}
            for key, entry in entries.items():
                rule = attrs(entry, "sim", "giver_map_appears", "follower_map_appears")
                if rule in aliases:
                    types[key] = aliases[rule]
            giver = read_role(xml, name, "g", entries)
            follower = read_role(xml, name, "f", entries)
            for shift in rows:
                rows[shift].extend((group, name, *row) for row in read_choices(giver, follower, types, vocab, shift))
    return rows


def average(values):
    return sum(values) / len(values)


def evaluate(rows):
    by_group = {i: defaultdict(list) for i in range(1, 5)}
    for group, name, _, first, second, true, _ in rows:
        by_group[group][name].append((first, second, true))
    support = [(sum(map(len, by_dialogue.values())), len(by_dialogue)) for by_dialogue in by_group.values()]
    if any(n < 5 or d < 4 for n, d in support):
        return support, None
    table = []
    means = []
    for dialogues in by_group.values():
        hits = Counter()
        scores = []
        for cases in dialogues.values():
            target_match = Counter("map" if a == c else "recency" if b == c else "neither" for a, b, c in cases)
            hits.update(target_match)
            scores.append(F(target_match["map"] - target_match["recency"], len(cases)))
        table.append([hits["map"], hits["recency"], hits["neither"]])
        means.append(average(scores))
    gain = average(means)
    radius = 3.182446 * stdev(means) / 2
    return support, {"wins_map_recency_neither": table, "gain": float(gain),
                     "interval": [float(gain)-radius, float(gain)+radius]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--compare-audit", type=Path, help="Confirm every eligible row against a private scorer audit")
    args = parser.parse_args()
    rows = collect(args.zip)
    audit = {F(key): sorted((g, d, F(t), a, b, c, p) for g, d, t, a, b, c, p in values)
             for key, values in json.loads(args.compare_audit.read_text(encoding="utf-8")).items()} if args.compare_audit else None
    for shift, target_rows in rows.items():
        support, score = evaluate(target_rows)
        if audit is not None:
            comparable = target_rows if score is not None else [row[:5] + (None, row[-1]) for row in target_rows]
            if sorted(comparable) != audit.get(shift):
                raise AssertionError(f"Independent records differ from scorer for shift {shift}")
        print(json.dumps({"clock": str(shift), "support_moves_dialogues": support, **(score or {})}, sort_keys=True))
    if audit is not None:
        print("Independent audit matched all eligible rows.")


if __name__ == "__main__":
    main()
