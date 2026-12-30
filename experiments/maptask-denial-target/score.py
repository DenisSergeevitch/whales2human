"""Score the registered discordant Map Task landmark choices."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import mean, stdev
from xml.etree import ElementTree as ET
from zipfile import ZipFile

D = Decimal
GAP = D("0.10")
FOLLOW = D("2.5")
HISTORY = D(10)
SHIFTS = (-GAP, D(0), GAP)
PREFIX = "maptaskv2-2/"
DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
NS = "{http://nite.sourceforge.net/}"
LINK = re.compile(r"([^#]+)#id\(([^()]+)\)(?:\.\.id\(([^()]+)\))?")


def lookup_pointer(node, filename, valid):
    pointers = [p for p in node.findall(NS + "pointer") if p.get("role") == "landmark"]
    href = LINK.fullmatch(pointers[0].get("href", "")) if len(pointers) == 1 else None
    if href and href[1] == filename and href[3] is None and href[2] in valid:
        return href[2]
    return None


@dataclass
class Stream:
    words: dict
    coverage: list
    references: list
    annotations: list
    moves: list


def read_stream(xml, dialog, role, landmarks, counts):
    stem = f"{dialog}.{role}"
    timed = f"{stem}.timed-units.xml"
    items = list(xml(f"timed-units/{timed}"))
    order = {node.attrib["id"]: i for i, node in enumerate(items)}
    if len(order) != len(items):
        raise ValueError("Duplicate timed-unit ID")
    words, intervals = {}, []
    for i, node in enumerate(items):
        if node.tag not in {"tu", "sil", "noi"}:
            continue
        lexical = node.tag == "tu" and any(ch.isalpha() for ch in node.text or "")
        try:
            lo, hi = (D(node.get(key, "")) for key in ("start", "end"))
            valid = lo.is_finite() and hi.is_finite() and 0 <= lo <= hi
        except InvalidOperation:
            valid = False
        if not valid:
            if lexical:
                raise ValueError("Invalid alphabetic-unit time")
            counts["invalid_nonspeech_time"] += 1
            continue
        if lo == hi:
            counts["zero_duration"] += 1
            continue
        intervals.append((lo, hi))
        if lexical:
            words[i] = (lo, hi)
    coverage = []
    for lo, hi in sorted(intervals):
        if coverage and lo <= coverage[-1][1] + GAP:
            coverage[-1] = coverage[-1][0], max(coverage[-1][1], hi)
        else:
            coverage.append((lo, hi))

    def members(node):
        covered = set()
        broken = False
        for child in node.findall(NS + "child"):
            href = LINK.fullmatch(child.get("href", ""))
            if not href or href[1] != timed:
                broken = True
                continue
            lo = order.get(href[2])
            hi = order.get(href[3] or href[2])
            if lo is None or hi is None or lo > hi:
                broken = True
                continue
            covered.update(i for i in range(lo, hi + 1) if i in words)
        return covered, broken or not covered

    references, annotations, moves = [], [], []
    for node in xml(f"landmark-refs/{stem}.landmark-refs.xml"):
        if node.tag != "landmark_reference" and not (node.tag == "landmark_denial" and role == "f"):
            continue
        units, broken = members(node)
        target = lookup_pointer(node, "maptask-landmarks.xml", landmarks)
        endpoint = target is not None and landmarks[target]["name"] in {"start", "finish"}
        if node.tag == "landmark_denial":
            counts["invalid_denial_span"] += broken
            counts["invalid_denial_target"] += target is None
            counts["endpoint_denial_target"] += endpoint
            if units:
                annotations.append((units, min(words[i][0] for i in units), broken, None if endpoint else target))
        elif broken or target is None:
            counts["invalid_reference"] += 1
        elif endpoint:
            counts["endpoint_reference"] += 1
        else:
            references.append((max(words[i][1] for i in units), target))
    if role == "f":
        for node in xml(f"moves/{stem}.moves.xml").iter("move"):
            units, broken = members(node)
            if broken:
                counts["invalid_move_span"] += 1
                continue
            flags = node.get("aban") == "true_aban" or node.get("meta") == "true_meta"
            moves.append((min(words[i][0] for i in units), units, node.get("label"), flags))
    return Stream(words, coverage, sorted(references), annotations, moves)


def newest(references):
    if not references:
        return None
    latest = max(end for end, _ in references)
    possible = {target for end, target in references if end == latest}
    return next(iter(possible)) if len(possible) == 1 else None


def choose(references, t, absent):
    recent = [(end, target) for end, target in references if t - HISTORY <= end < t]
    if not any(t - FOLLOW <= end for end, _ in recent):
        return "no_recent_reference", None
    immediate = newest(recent)
    missing = [(end, target) for end, target in recent if target in absent]
    earlier = newest(missing)
    if not missing:
        return "no_absent_candidate", None
    if immediate is None or earlier is None:
        return "cue_tie", None
    if immediate == earlier:
        return "rules_agree", None
    return "discordant", (earlier, immediate)


def opportunities(giver, follower, absent, allowed, vocabulary, shift, counts):
    move_occurrences = Counter(i for _, units, _, _ in follower.moves for i in units)
    word_onsets = Counter(s for s, _ in follower.words.values())
    move_onsets = Counter(t for t, *_ in follower.moves)
    references = [(end, target) for end, target in giver.references if target in allowed]
    for t_follower, units, label, flagged in follower.moves:
        counts["moves"] += 1
        if flagged or label not in vocabulary or label == "uncodable":
            counts["excluded_move"] += 1
            continue
        first = {i for i in units if follower.words[i][0] == t_follower}
        if len(first) != 1 or word_onsets[t_follower] != 1 or move_onsets[t_follower] != 1:
            counts["onset_tie"] += 1
            continue
        if move_occurrences[next(iter(first))] != 1:
            counts["ambiguous_move_start"] += 1
            continue
        if any(s < t_follower < e for s, e in follower.words.values()):
            counts["prior_speech_active"] += 1
            continue
        t = t_follower + shift
        reason, choices = choose(references, t, absent)
        prefix = [(end, target) for end, target in references if end < t]
        if choose(prefix, t, absent) != (reason, choices):
            raise AssertionError("Selection changed when later references were removed")
        counts[reason] += 1
        if not choices:
            continue
        if not all(any(lo + offset <= t - HISTORY and t + FOLLOW <= hi + offset
                       for lo, hi in stream.coverage)
                   for stream, offset in ((giver, D(0)), (follower, shift))):
            counts["coverage"] += 1
            continue
        denials = [(span, broken, target) for span, onset, broken, target in follower.annotations
                   if span & units and (broken or onset <= t_follower + FOLLOW)]
        if any(broken or not span <= units or any(move_occurrences[i] != 1 for i in span)
               or target is None for span, broken, target in denials):
            counts["ambiguous_denial"] += 1
            continue
        targets = {target for _, _, target in denials}
        if len(targets) != 1:
            counts["multiple_targets" if targets else "no_denial"] += 1
            continue
        prior = any(t - HISTORY <= end + shift < t and key in choices
                    for end, key in follower.references)
        yield str(t), *choices, next(iter(targets)), prior


def reconstruct(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected archive version")
    rows = {shift: [] for shift in SHIFTS}
    screens = {shift: Counter() for shift in SHIFTS}
    diagnostics = Counter()
    with ZipFile(path) as archive:
        if b"Attribution-ShareAlike 4.0 International" not in archive.read(PREFIX + "00LICENSE.txt"):
            raise ValueError("Expected CC BY-SA 4.0 notice")

        def xml(name):
            return ET.fromstring(archive.read(PREFIX + "Data/" + name))

        designs = {m.attrib["id"]: {k.attrib["id"]: k.attrib for k in m}
                   for m in xml("corpus-resources/maptask-landmarks.xml").iter("map")}
        speakers = {s.attrib["id"] for s in xml("corpus-resources/maptask-participants.xml").iter("speaker")}
        vocabulary = {node.text.strip() for code in xml("maptask.xml").iter("code") if code.get("name") == "move"
                      for attr in code if attr.get("name") == "label" for node in attr}
        components = defaultdict(set)
        maps = defaultdict(set)
        dialogues = list(xml("corpus-resources/maptask-corpus.xml").iter("conv"))
        if len({d.attrib["id"] for d in dialogues}) != 128 or len(dialogues) != 128:
            raise ValueError("Unexpected corpus dialogue inventory")
        for dialog in dialogues:
            name, map_id = (dialog.attrib[key] for key in ("id", "map"))
            quad = int(dialog.attrib["quad"])
            if quad not in range(1, 9):
                raise ValueError("Unexpected quad")
            component = (quad - 1) % 4 + 1
            participants = {node.attrib["role"]: LINK.fullmatch(node.attrib["href"]) for node in dialog}
            if len(dialog) != 2 or set(participants) != {"f", "g"} or any(
                p is None or p[1] != "maptask-participants.xml" or p[2] not in speakers or p[3] is not None
                for p in participants.values()
            ):
                raise ValueError("Unresolved participant role")
            components[component].update(p[2] for p in participants.values())
            maps[component].add(map_id)
            landmarks = designs[map_id]
            absent, shared = set(), set()
            for key, attr in landmarks.items():
                if attr["name"] in {"start", "finish"}:
                    continue
                design = tuple(attr[f] for f in ("sim", "giver_map_appears", "follower_map_appears"))
                if design == ("same", "1", "1"):
                    shared.add(key)
                elif design == ("dif_f01", "1", "0"):
                    absent.add(key)
            giver, follower = (read_stream(xml, name, role, landmarks, diagnostics) for role in ("g", "f"))
            for shift in SHIFTS:
                counts = screens[shift]
                for row in opportunities(giver, follower, absent, absent | shared, vocabulary, shift, counts):
                    rows[shift].append((component, name, *row))
        for lookup in (maps, components):
            if set(lookup) != {1, 2, 3, 4} or sum(map(len, lookup.values())) != len(set.union(*lookup.values())):
                raise ValueError("Overlapping or missing participant/map components")
    return rows, screens, diagnostics


def summarize(rows):
    recorded = {i: defaultdict(list) for i in (1, 2, 3, 4)}
    for component, dialogue, _, earlier, recent, actual, _ in rows:
        recorded[component][dialogue].append((earlier, recent, actual))
    support = [[sum(map(len, group.values())), len(group)] for group in recorded.values()]
    result = {"support_moves_dialogues": support}
    if any(n < 5 or d < 4 for n, d in support):
        return result
    grouped = {
        component: {name: [int(earlier == actual) - int(recent == actual) for earlier, recent, actual in cases]
                    for name, cases in group.items()}
        for component, group in recorded.items()
    }
    component_means = [mean(map(mean, group.values())) for group in grouped.values()]
    effect = mean(component_means)
    margin = 3.182446 * stdev(component_means) / 2
    omit = [mean(component_means[:i] + component_means[i+1:]) for i in range(4)]
    cluster_sizes = [(len(values), name, component) for component, group in grouped.items()
                     for name, values in group.items()]
    _, largest, component = min(cluster_sizes, key=lambda x: (-x[0], x[1]))
    omitted_means = list(component_means)
    omitted_means[component - 1] = mean(mean(values) for name, values in grouped[component].items() if name != largest)
    counts = [[sum(value == match for v in group.values() for value in v) for match in (1, -1, 0)]
              for group in grouped.values()]
    return result | {"wins_map_recency_neither": counts, "component_gain": component_means, "gain": effect,
                     "interval": [effect - margin, effect + margin], "omit_component_gain": omit,
                     "omit_largest_dialogue_gain": mean(omitted_means)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--audit", type=Path, help="Private row audit, with targets masked at unsupported clocks")
    args = parser.parse_args()
    rows, screens, diagnostics = reconstruct(args.zip)
    print("Input diagnostics", json.dumps(diagnostics, sort_keys=True))
    outputs = {shift: summarize(rows[shift]) for shift in SHIFTS}
    for shift, result in outputs.items():
        stats = {"clock": str(shift), "screens": screens[shift], **result}
        if "gain" in result:
            stats["prior_reference"] = {str(prior): summarize([row for row in rows[shift] if row[-1] == prior])
                                        for prior in (False, True)}
        print(json.dumps(stats, sort_keys=True))
    nominal = outputs[D(0)]
    if "gain" in nominal and nominal["interval"][1] <= 0.1:
        verdict = "material advantage rejected"
    elif ("gain" in nominal and nominal["interval"][0] > 0.1 and min(nominal["omit_component_gain"]) > 0
          and all(result.get("gain", 0) > 0 for result in outputs.values())):
        verdict = "material advantage supported"
    else:
        verdict = "inconclusive"
    print("Verdict:", verdict)
    if args.audit:
        audit = {
            str(shift): values if "gain" in outputs[shift] else [row[:5] + (None, row[-1]) for row in values]
            for shift, values in rows.items()
        }
        args.audit.write_text(json.dumps(audit), encoding="utf-8")


if __name__ == "__main__":
    main()
