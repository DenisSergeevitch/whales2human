"""Replay marked and pause-confirmed handoff opportunities, as specified in plan.md."""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
from statistics import mean
from xml.etree import ElementTree as XML
from zipfile import ZipFile

DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
DATA = "maptaskv2-2/Data/"
HZ, WAIT, BRIDGE = 10000, 2500, 1000
QUESTION = {"query_yn", "query_w", "check"}
REPLY = {"reply_y", "reply_n", "reply_w"}
GROUPS = ((1, 5), (2, 6), (3, 7), (4, 8))
MODES = ("marked", "delayed", "pause")
FAIL_AFTER_MARKED = {"too_early", "busy_delayed", "no_anchor", "renewal"}
FAIL_AFTER_DELAYED = {"no_anchor", "renewal"}


@dataclass(frozen=True)
class Move:
    begin: int
    end: int
    role: str
    key: str | None
    label: str = ""
    abandoned: bool = False


def document(archive, relative):
    return XML.fromstring(archive.read(DATA + relative + ".xml"))


def tick(raw):
    value = Decimal(raw) * HZ
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError("off-grid or nonfinite clock")
    return int(value)


def bounds(row):
    a, b = tick(row.attrib["start"]), tick(row.attrib["end"])
    if not 0 <= a <= b:
        raise ValueError("negative or reversed clock")
    return a, b


def index(nodes):
    ordered = list(nodes)
    positions = {node.attrib["id"]: pos for pos, node in enumerate(ordered)}
    if len(positions) != len(ordered):
        raise ValueError("duplicate identifier")
    return ordered, positions


def children(node, files):
    for child in node.findall("{http://nite.sourceforge.net/}child"):
        filename, fragment = child.attrib["href"].split("#")
        match = re.fullmatch(r"id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?", fragment)
        if not match:
            raise ValueError("invalid child reference")
        entries, positions = files[filename]
        first, last = match.groups()
        lo, hi = positions[first], positions[last or first]
        if hi < lo:
            raise ValueError("reversed child reference")
        yield from entries[lo:hi+1]


def participants(archive):
    graph, owners = defaultdict(set), {}
    for conv in document(archive, "corpus-resources/maptask-corpus"):
        roles = {p.get("role"): p.attrib["href"] for p in conv if p.get("role") in ("g", "f")}
        g, f = roles["g"], roles["f"]
        graph[g].add(f)
        graph[f].add(g)
        key = conv.attrib["id"]
        if key in owners:
            raise ValueError("duplicate dialogue")
        owners[key] = g
    memberships, groups = {}, 0
    for node in sorted(graph):
        if node in memberships:
            continue
        groups += 1
        pending = [node]
        while pending:
            person = pending.pop()
            if person not in memberships:
                memberships[person] = groups
                pending.extend(graph[person])
    return {key: memberships[person] for key, person in owners.items()}


def merged(spans, bridge=0):
    out = []
    for start, end in sorted(spans):
        if out and start <= out[-1][1] + bridge:
            out[-1] = out[-1][0], max(out[-1][1], end)
        else:
            out.append((start, end))
    return out


class Track:
    def __init__(self, speech, observed):
        self.speech = sorted(speech)
        self.intervals = merged(speech)
        self.starts = [a for a, _ in self.intervals]
        self.ends = {b: i for i, (_, b) in enumerate(self.intervals)}
        self.coverage = merged(observed, BRIDGE)
        self.cover_starts = [a for a, _ in self.coverage]

    def covers(self, first, last):
        i = bisect_right(self.cover_starts, first) - 1
        return i >= 0 and self.coverage[i][1] >= last

    def busy(self, time):
        i = bisect_right(self.starts, time) - 1
        return i >= 0 and self.intervals[i][1] > time

    def cancel_reason(self, end):
        if end not in self.ends:
            return "no_anchor"
        i = self.ends[end] + 1
        return "renewal" if i < len(self.starts) and self.starts[i] <= end + WAIT else "retained"


def prefix_confirmation(speech, end):
    cutoff = end + WAIT
    prefix = [(a, min(b, cutoff + 1)) for a, b in speech if a <= cutoff and b >= end]
    union = merged(prefix)
    return any(b == end for _, b in union) and not any(end < a <= cutoff for a, _ in union)


def fixture():
    for intervals, expected in [
        ([(0, 100), (2600, 2700)], "renewal"),
        ([(0, 100), (2601, 2700)], "retained"),
        ([(0, 100), (100, 3000)], "no_anchor"),
        ([(0, 100), (50, 3000)], "no_anchor"),
        ([(0, 50)], "no_anchor"),
    ]:
        track = Track(intervals, intervals)
        if track.cancel_reason(100) != expected or prefix_confirmation(intervals, 100) != (expected == "retained"):
            raise AssertionError("pause clock fixture failed")


def read_dialogue(archive, name, counts):
    unit_files, move_files, units, tracks = {}, {}, {}, {}
    for role in ("g", "f"):
        prefix = name + "." + role
        unit_name = prefix + ".timed-units"
        move_name = prefix + ".moves"
        unit_files[unit_name + ".xml"] = index(document(archive, "timed-units/" + unit_name))
        move_files[move_name + ".xml"] = index(document(archive, "moves/" + move_name))
        speech, observed = [], []
        for node in unit_files[unit_name + ".xml"][0]:
            if node.tag not in {"tu", "sil", "noi"}:
                continue
            try:
                a, b = bounds(node)
            except (KeyError, ArithmeticError, ValueError):
                if node.tag == "tu":
                    raise
                counts["invalid coverage marks"] += 1
                continue
            if node.tag == "tu":
                key = node.attrib["id"]
                if key in units:
                    raise ValueError("duplicate timed-unit ID across roles")
                units[key] = Move(a, b, role, None)
                if a < b:
                    speech.append((a, b))
                else:
                    counts["zero-duration speech"] += 1
            if a < b:
                observed.append((a, b))
        tracks[role] = Track(speech, observed)
    used, segments, moves = set(), [], {}
    for filename, (entries, _) in move_files.items():
        role = filename.split(".")[1]
        for node in entries:
            key = node.attrib["id"] if node.tag == "move" else None
            if key is not None:
                if key in moves:
                    raise ValueError("duplicate move ID across roles")
                moves[key] = node.get("label", "")
            hits = {n.attrib["id"] for n in children(node, unit_files) if n.tag == "tu"}
            if hits:
                used.update(hits)
                starts, ends = zip(*((units[key].begin, units[key].end) for key in hits))
                segments.append(Move(min(starts), max(ends), role, key, node.get("label", ""),
                                     node.get("aban") == "true_aban"))
    segments.extend(units[key] for key in units.keys() - used)
    game_by_move, tx_by_move = defaultdict(set), defaultdict(set)
    games, tx_types = {}, {}
    for layer, tag in (("games", "game"), ("transactions", "transaction")):
        for node in document(archive, layer + "/" + name + "." + layer).iter(tag):
            key = node.attrib["id"]
            member_keys = {n.attrib["id"] for n in children(node, move_files) if n.tag == "move"}
            if layer == "games":
                if key in games:
                    raise ValueError("duplicate game ID")
                kinds = [moves[k] for k in member_keys]
                games[key] = (node.get("type"), node.get("aban") == "true_aban",
                              sum(x in QUESTION for x in kinds), sum(x in REPLY for x in kinds))
                for member in member_keys:
                    game_by_move[member].add(key)
            else:
                if key in tx_types:
                    raise ValueError("duplicate transaction ID")
                tx_types[key] = node.get("type")
                for member in member_keys:
                    tx_by_move[member].add(key)
    return sorted(segments, key=lambda row: row.begin), units.values(), tracks, games, game_by_move, tx_types, tx_by_move


def class_of(a, b, games, game_by_move, tx_types, tx_by_move):
    if a.label not in QUESTION or a.abandoned:
        return "other cue"
    ag, bg = game_by_move[a.key], game_by_move[b.key]
    at, bt = tx_by_move[a.key], tx_by_move[b.key]
    if len(ag) != 1 or len(bg) != 1:
        return "game"
    if len(at) != 1 or at != bt or tx_types[next(iter(at))] != "normal":
        return "transaction"
    kind, abandoned, nq, nr = games[next(iter(ag))]
    if kind != a.label or abandoned or nq != 1:
        return "question"
    if ag != bg:
        return "switch"
    return "answer" if b.label in REPLY and not b.abandoned and nr == 1 else "reply"


def evaluate(a, b, tracks):
    t, s = a.end, b.begin
    if s <= t:
        return ("touch" if s == t else "overlap"), []
    cutoff = t + WAIT
    missing = [role for role, track in sorted(tracks.items()) if not track.covers(t, min(s, cutoff))]
    if missing:
        return "coverage", missing
    if tracks[b.role].busy(t):
        return "busy_marked", []
    if s <= cutoff:
        return "too_early", []
    if tracks[b.role].busy(cutoff):
        return "busy_delayed", []
    return tracks[a.role].cancel_reason(t), []


def scan_dialogue(archive, key, quartet, counts, emissions):
    segments, units, tracks, games, g_by_move, tx_types, tx_by_move = read_dialogue(archive, key, counts)
    starts = Counter(x.begin for x in segments)
    moves_at = sorted(x.begin for x in segments if x.key is not None)
    move_ends = {(x.role, x.end) for x in segments if x.key is not None}
    words = sorted((x.begin, x.end) for x in units)
    begins = [a for a, _ in words]
    max_ends = []
    for _, end in words:
        max_ends.append(max(end, max_ends[-1]) if max_ends else end)
    for role, track in tracks.items():
        for end in track.ends:
            if track.cancel_reason(end) == "retained":
                supported = track.covers(end, end + WAIT)
                result = "match" if (role, end) in move_ends else "no end"
                emissions[(role, result if supported else "unsupported")] += 1
    for a, b in zip(segments, segments[1:]):
        counts["adjacent"] += 1
        if starts[a.begin] > 1 or starts[b.begin] > 1:
            counts["tied start barrier"] += 1
            continue
        if a.key is None or b.key is None:
            counts["unclassified speech barrier"] += 1
            continue
        if a.role == b.role:
            counts["same role"] += 1
            continue
        if b.begin - a.begin > 30 * HZ:
            counts[">30 s"] += 1
            continue
        label = class_of(a, b, games, g_by_move, tx_types, tx_by_move)
        j = bisect_left(begins, b.begin) - 1
        traffic = j >= 0 and max_ends[j] > a.end and b.begin > a.end
        result, missing = evaluate(a, b, tracks)
        track = tracks[a.role]
        if prefix_confirmation(track.speech, a.end) != (track.cancel_reason(a.end) == "retained"):
            raise AssertionError("prefix changed A issue")
        for time in (a.end, a.end + WAIT):
            state = any(start <= time < end for start, end in tracks[b.role].speech)
            if state != tracks[b.role].busy(time):
                raise AssertionError("prefix changed B activity")
        yield dict(dialogue=key, quartet=quartet, role=a.role, question=("wh" if a.label == "query_w" else "yn"),
                   source=a.key, target=b.key, begin=a.begin, end=a.end, start=b.begin,
                   label=label, traffic=traffic, result=result, missing=missing,
                   duration=min((a.end-a.begin)//HZ, 2),
                   pace=int(bisect_left(moves_at, a.begin)-bisect_left(moves_at, a.begin-10*HZ) >= 5))


def matched(rows, extra=None):
    cells = defaultdict(lambda: defaultdict(list))
    for row in rows:
        key = (row["quartet"], row["dialogue"], row["role"], row["question"])
        if extra:
            key += (row[extra],)
        cells[key][row["label"]].append(row)
    return {key: classes for key, classes in cells.items() if len(classes) == 2}


def loss_vectors(row):
    return (0, int(row["result"] in FAIL_AFTER_MARKED), int(row["result"] != "retained"))


def stratified(cells, level="quartet"):
    grouped = defaultdict(lambda: defaultdict(list))
    for (quartet, dialogue, *_), classes in cells.items():
        area = next(i+1 for i, quads in enumerate(GROUPS) if int(dialogue[1]) in quads)
        grouped[area if level == "component" else quartet][dialogue].append(
            tuple(mean(mode) for label in ("answer", "switch")
                  for mode in zip(*(loss_vectors(row) for row in classes[label]))))
    return {group: tuple(mean(col) for col in zip(*(tuple(mean(col) for col in zip(*dialogue_cells))
                                                   for dialogue_cells in dialogues.values())))
            for group, dialogues in sorted(grouped.items())}


def contrast(vector):
    return vector[2] - vector[0] - vector[5] + vector[3]


def summary(cells, level="quartet"):
    groups = stratified(cells, level)
    counts = {label: sum(len(c[label]) for c in cells.values()) for label in ("answer", "switch")}
    observed = {label: dict(zip(MODES, map(sum, zip(*(loss_vectors(row) for c in cells.values() for row in c[label])))))
                if cells else {} for label in counts}
    estimates = [contrast(x) for x in groups.values()]
    data = dict(cells=len(cells), count=counts, observed_losses=observed, groups=groups)
    if not estimates:
        return data
    data["contrast"] = mean(estimates)
    data["omit_range"] = [min(leave), max(leave)] if (leave := [mean(estimates[:i]+estimates[i+1:])
                                                             for i in range(len(estimates)) if len(estimates)>1]) else []
    data["mean_losses"] = tuple(mean(col) for col in zip(*groups.values()))
    if level == "quartet":
        rng = Random(20261226)
        draws = sorted(mean(rng.choice(estimates) for _ in estimates) for _ in range(10000))
        data["interval"] = [draws[249], draws[9749]]
    return data


def report(rows, structural, emissions):
    labels = [r for r in rows if r["label"] in {"answer", "switch"}
              and r["start"] > r["end"] and not r["traffic"]]
    parent = matched(labels)
    risk = [r for r in labels if r["result"] not in {"coverage", "busy_marked"}]
    cells = matched(risk)
    primary = summary(cells)
    support = len(primary["groups"]) >= 8 and min(primary["count"].values()) >= 25 and sum(primary["count"].values()) >= 100
    verdict = "inconclusive"
    if support:
        lo, hi = primary["interval"]
        if hi < 0.05:
            verdict = "below practical threshold"
        elif lo > 0.05 and primary["omit_range"][0] > 0:
            verdict = "selective loss supported"
    print("STRUCTURE", dict(structural))
    print("PARENT", dict(Counter(r["label"] for r in labels)),
          {k: sum(len(c[k]) for c in parent.values()) for k in ("answer", "switch")},
          len(parent), len({key[1] for key in parent}), len({key[0] for key in parent}))
    print("PARENT_TO_RISK", dict(Counter((r["label"], r["result"], "+".join(r["missing"])) for r in labels)))
    print("PRIMARY", primary, verdict)
    for extra in ("duration", "pace"):
        print(extra.upper(), summary(matched(risk, extra)))
    print("MAP_COMPONENTS", summary(cells, "component"))
    by_dialogue = Counter()
    for key, classes in cells.items():
        by_dialogue[key[1]] += sum(map(len, classes.values()))
    if by_dialogue:
        omit = min(by_dialogue, key=lambda d: (-by_dialogue[d], d))
        kept = {key: val for key, val in cells.items() if key[1] != omit}
        print("LARGEST_OMISSION", by_dialogue[omit], summary(kept).get("contrast"))
    print("BROAD", len(rows), dict(Counter(r["result"] for r in rows)))
    for traffic in (False, True):
        subset = [r for r in rows if r["start"] > r["end"] and r["traffic"] == traffic]
        print("FUTURE", traffic, len(subset), dict(Counter((r["result"], "+".join(r["missing"])) for r in subset)))
    print("EMISSIONS", dict(emissions))
    return primary


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("private_cases", type=Path, nargs="?")
    cli.add_argument("--cases", type=Path)
    args = cli.parse_args()
    path = args.cases or args.private_cases
    if args.cases and args.private_cases:
        cli.error("choose one private cases path")
    if sha256(args.archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected input digest")
    fixture()
    counts, emissions = Counter(), Counter()
    with ZipFile(args.archive) as archive:
        license_text = archive.read("maptaskv2-2/00LICENSE.txt").decode("utf-8-sig")
        if not re.search(r"attribution[- ]sharealike", license_text, re.I) or "4.0" not in license_text:
            raise ValueError("unexpected archive terms")
        groups = participants(archive)
        if len(groups) != 128 or len(set(groups.values())) != 16:
            raise ValueError("unexpected grouping")
        rows = [row for key, group in sorted(groups.items())
                for row in scan_dialogue(archive, key, group, counts, emissions)]
    primary = report(rows, counts, emissions)
    if path:
        path.write_text(json.dumps(dict(rows=rows, primary=primary), ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
