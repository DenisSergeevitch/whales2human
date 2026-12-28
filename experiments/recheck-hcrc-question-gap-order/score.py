"""Frozen HCRC question-pause forecast. The optional case file stays private."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from hashlib import file_digest
from math import floor
from pathlib import Path
import os
import json
import random
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

for variable in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

ROOT = "maptaskv2-2/Data/"
SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
NS = "{http://nite.sourceforge.net/}"
LINK = re.compile(r"([^#]+)#id\(([^()]+)\)(?:\.\.id\(([^()]+)\))?")
TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)*")
LETTER = re.compile(r"[A-Za-z]")
QUESTIONS = {"check", "query_yn", "query_w"}
REPLIES = {"reply_y", "reply_n", "reply_w"}
ROLES = ("g", "f")
CLOCKS = (D(0), D("-.10"), D(".10"))


@dataclass(frozen=True)
class Unit:
    role: str
    start: D
    end: D
    text: str
    uid: str

    @property
    def alphabetic(self):
        return bool(LETTER.search(self.text))


@dataclass(frozen=True)
class Entry:
    role: str
    start: D
    end: D
    uid: str
    action: str
    lexical: tuple
    members: frozenset
    abandoned: bool
    meta: bool
    ordinal: int


@dataclass(frozen=True)
class Case:
    dialogue: str
    group: int
    quartet: str
    cell: tuple
    start: D
    uid: str
    uid_reply: str
    target: int
    binary: tuple
    numeric: tuple
    history: tuple
    question: tuple
    gaps: tuple


def digest(path):
    with path.open("rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected S1533M ZIP SHA-256")


def xml(archive, path):
    return ET.fromstring(archive.read(ROOT + path))


def indexed(nodes):
    nodes = list(nodes)
    positions = {node.attrib["id"]: i for i, node in enumerate(nodes)}
    if len(positions) != len(nodes):
        raise ValueError("Duplicate XML ID")
    return nodes, positions


def links(node, files):
    for child in node.findall(NS + "child"):
        match = LINK.fullmatch(child.attrib["href"])
        if match is None:
            raise ValueError("Invalid child link")
        path, left, right = match.groups()
        children, positions = files[path]
        start, end = positions[left], positions[right or left]
        if start > end:
            raise ValueError("Reversed child range")
        yield from children[start:end + 1]


def valid_bounds(node):
    start, end = map(D, (node.attrib["start"], node.attrib["end"]))
    if not start.is_finite() or not end.is_finite() or not 0 <= start <= end:
        raise ValueError("Invalid timed unit")
    return start, end


def merged(intervals):
    union = []
    for start, end in sorted(intervals):
        if union and start <= union[-1][1] + D(".10"):
            union[-1] = (union[-1][0], max(end, union[-1][1]))
        else:
            union.append((start, end))
    return union


def metadata(archive):
    speakers = {node.attrib["id"] for node in xml(
        archive, "corpus-resources/maptask-participants.xml").iter("speaker")}
    maps = {node.attrib["id"] for node in xml(
        archive, "corpus-resources/maptask-landmarks.xml").iter("map")}
    coverage = defaultdict(lambda: (set(), set()))
    connections = defaultdict(set)
    rows = []
    tree = xml(archive, "corpus-resources/maptask-corpus.xml")
    for node in sorted(tree.iter("conv"), key=lambda item: item.attrib["id"]):
        people = {}
        for child in node:
            if child.get("role") in ROLES:
                path, pid, tail = LINK.fullmatch(child.attrib["href"]).groups()
                if path != "maptask-participants.xml" or tail or pid not in speakers:
                    raise ValueError("Invalid participant")
                people[child.attrib["role"]] = pid
        giver, follower = (people[role] for role in ROLES)
        connections[giver].add(follower)
        connections[follower].add(giver)
        group = (int(node.attrib["quad"]) - 1) % 4 + 1
        map_id = node.attrib["map"]
        if map_id not in maps:
            raise ValueError("Unknown map ID")
        coverage[group][0].update(people.values())
        coverage[group][1].add(map_id)
        rows.append((node.attrib["id"], group, giver, node.attrib["eyecontact"] == "yes"))
    for index in (0, 1):
        sets = [entry[index] for entry in coverage.values()]
        if len(set.union(*sets)) != sum(map(len, sets)):
            raise ValueError("People or maps shared across held components")
    quartets = {}
    for person in sorted(connections):
        pending = [person]
        while pending:
            member = pending.pop()
            if member not in quartets:
                quartets[member] = person
                pending.extend(connections[member])
    if len(set(quartets.values())) != 16 or len(rows) != 128 or set(coverage) != {1, 2, 3, 4}:
        raise ValueError("Unexpected dialogue or group inventory")
    return [(name, group, quartets[giver], eye) for name, group, giver, eye in rows]


def read_dialogue(archive, name, shift):
    timed_files, move_files, units, coverage = {}, {}, {}, {}
    for role in ROLES:
        prefix = f"{name}.{role}"
        timed = prefix + ".timed-units.xml"
        moves = prefix + ".moves.xml"
        timed_files[timed] = indexed(xml(archive, "timed-units/" + timed))
        move_files[moves] = indexed(xml(archive, "moves/" + moves))
        offset = shift if role == "f" else D(0)
        intervals = []
        for node in timed_files[timed][0]:
            if node.tag not in {"tu", "sil", "noi"}:
                continue
            try:
                start, end = valid_bounds(node)
            except (KeyError, InvalidOperation, ValueError):
                if node.tag == "tu":
                    raise
                continue
            start, end = start + offset, end + offset
            if node.tag == "tu":
                uid = node.attrib["id"]
                if uid in units:
                    raise ValueError("Duplicate timed unit")
                units[uid] = Unit(role, start, end, "".join(node.itertext()), uid)
            if start < end and start >= 0:
                intervals.append((start, end))
        coverage[role] = merged(intervals)

    entries, assigned, moves = [], set(), {}
    for role in ROLES:
        for ordinal, node in enumerate(move_files[f"{name}.{role}.moves.xml"][0]):
            if node.tag not in {"move", "ims"}:
                continue
            if node.tag == "move":
                moves[node.attrib["id"]] = node.attrib.get("label", "")
            members = frozenset(child.attrib["id"] for child in links(node, timed_files) if child.tag == "tu")
            if members:
                assigned.update(members)
                marks = sorted((units[uid] for uid in members), key=lambda u: (u.start, u.end, u.uid))
                entries.append(Entry(role, marks[0].start, max(u.end for u in marks),
                                     node.attrib["id"] if node.tag == "move" else "",
                                     node.attrib.get("label", ""),
                                     tuple(u for u in marks if u.alphabetic), members,
                                     node.get("aban") == "true_aban",
                                     node.get("meta") == "true_meta", ordinal))
    for uid, unit in units.items():
        if uid not in assigned:
            entries.append(Entry(unit.role, unit.start, unit.end, "", "", (), frozenset(),
                                 False, False, -1))
    games, game_members, kinds = defaultdict(set), {}, {}
    for node in xml(archive, f"games/{name}.games.xml").iter("game"):
        uid = node.attrib["id"]
        kinds[uid] = (node.attrib["type"], node.get("aban") == "true_aban")
        game_members[uid] = {child.attrib["id"] for child in links(node, move_files) if child.tag == "move"}
        for member in game_members[uid]:
            games[member].add(uid)
    transactions, normal = defaultdict(set), set()
    for node in xml(archive, f"transactions/{name}.transactions.xml").iter("transaction"):
        uid = node.attrib["id"]
        if node.get("type") == "normal":
            normal.add(uid)
        for child in links(node, move_files):
            if child.tag == "move":
                transactions[child.attrib["id"]].add(uid)
    counts = {
        game: (sum(moves[u] in QUESTIONS for u in members), sum(moves[u] in REPLIES for u in members))
        for game, members in game_members.items()
    }
    return sorted(entries, key=lambda e: e.start), tuple(units.values()), coverage, games, kinds, counts, transactions, normal


def benchmark_pairs(dialogue):
    entries, units, _, games, kinds, counts, transactions, normal = dialogue
    onsets = Counter(e.start for e in entries)
    starts, endmax = [], []
    for unit in sorted(units, key=lambda u: u.start):
        starts.append(unit.start)
        endmax.append(max(endmax[-1], unit.end) if endmax else unit.end)
    for a, b in zip(entries, entries[1:]):
        if onsets[a.start] > 1 or onsets[b.start] > 1:
            reason = "tied"
        elif not a.uid or not b.uid:
            reason = "barrier"
        elif a.role == b.role:
            reason = "same_role"
        elif b.start - a.start > 30:
            reason = "late"
        elif a.action not in QUESTIONS or a.abandoned:
            reason = "question"
        elif len(games[a.uid]) != 1 or len(games[b.uid]) != 1:
            reason = "game"
        elif len(transactions[a.uid]) != 1 or transactions[a.uid] != transactions[b.uid] or not transactions[a.uid] <= normal:
            reason = "transaction"
        else:
            game = next(iter(games[a.uid]))
            linked = game in games[b.uid]
            nq, nr = counts[game]
            if kinds[game] != (a.action, False) or nq != 1:
                reason = "game_question"
            elif linked and (b.action not in REPLIES or b.abandoned or nr != 1):
                reason = "game_reply"
            elif b.start <= a.end:
                reason = ("answer_" if linked else "other_") + ("overlap" if b.start < a.end else "touch")
            elif endmax[bisect_left(starts, b.start) - 1] > a.end:
                reason = ("answer_" if linked else "other_") + "gap_speech"
            else:
                yield a, b, int(linked), ""
                continue
        yield a, b, None, reason


def issue(a, b, units, coverage):
    if a.meta or b.meta or b.abandoned or b.action == "uncodable":
        return "move_flag"
    if any(u.role == b.role and u.alphabetic and u.start <= a.end < u.end for u in units):
        return "active_partner"
    if not all(any(start <= a.end - 10 and b.end <= end for start, end in coverage[role]) for role in ROLES):
        return "coverage"
    first = [u for u in units if u.role == b.role and u.alphabetic and u.start == b.start]
    if len(first) != 1 or first[0].uid not in b.members:
        return "response_word"
    if len(a.lexical) < 5 or any(u.end <= u.start or u.role != a.role for u in a.lexical):
        return "question_words"
    if any(x.end > y.start for x, y in zip(a.lexical, a.lexical[1:])):
        return "question_overlap"
    if any(u.alphabetic and a.start <= u.start < a.end and u.end > a.start and u.uid not in a.members
           for u in units):
        return "intervening_word"
    return ""


def features(a, eye, units, entries):
    duration = a.end - a.start
    gaps = tuple(float((y.start - x.end) / duration) for x, y in zip(a.lexical, a.lexical[1:]))
    binary = (int(a.role == "g"), int(a.action == "query_yn"), int(a.action == "query_w"), int(eye))
    numeric = [float(min(a.end, 600) / 600), float(duration), len(a.lexical), min(gaps), max(gaps),
               float(np.mean(gaps)), float(np.std(gaps))]
    history = []
    for role in ROLES:
        words = [u for u in units if u.role == role and u.alphabetic and u.start < a.start]
        moves = [e for e in entries if e.uid and e.role == role and e.start < a.start]
        for width in (2, 10):
            numeric.extend((sum(a.start - width <= u.start for u in words),
                            sum(a.start - width <= e.start for e in moves)))
        last = max((u.end for u in words if u.end <= a.start), default=a.start - 10)
        numeric.append(float(min(a.start - last, 10)))
        recent = sorted((e for e in moves if e.end <= a.start), key=lambda e: (e.end, e.start, e.ordinal))
        labels = [e.action for e in recent[-2:]][::-1]
        history.extend((labels + ["<missing>"] * 2)[:2])
    words_by_unit = tuple(tuple(TOKEN.findall(u.text.lower())) for u in a.lexical)
    return binary, tuple(numeric), tuple(history), words_by_unit, gaps


def cutoff_guard(a, eye, units, entries, original):
    clipped = tuple(Unit(u.role, u.start, min(u.end, a.end), u.text, u.uid)
                    for u in units if u.start <= a.end)
    past = [e for e in entries if e.start <= a.end and e.end <= a.end]
    if features(a, eye, clipped, past) != original:
        # A move already started before A can have a later end. Its onset remains visible.
        censored = [Entry(e.role, e.start, min(e.end, a.end), e.uid,
                          e.action if e.end <= a.end else "", e.lexical, e.members,
                          e.abandoned, e.meta, e.ordinal)
                    for e in entries if e.start <= a.end]
        if features(a, eye, clipped, censored) != original:
            raise ValueError("Post-issue annotations changed forecast features")


def mixed(cases):
    support = defaultdict(set)
    for row in cases:
        support[row.cell].add(row.target)
    return {cell for cell, labels in support.items() if len(labels) == 2}


def collect(archive, groups, shift, audit):
    rows, counters, benchmark_counts, benchmark_mixed = defaultdict(list), Counter(), Counter(), Counter()
    early_polar = Counter()
    for name, group, quartet, eye in groups:
        try:
            dialogue = read_dialogue(archive, name, shift)
        except (KeyError, IOError, InvalidOperation, ValueError, ET.ParseError) as error:
            counters["rejected_dialogue"] += 1
            audit.append((str(shift), name, "", "", "invalid_dialogue", str(error)))
            continue
        entries, units, coverage, *_ = dialogue
        eligible = []
        by_cell = defaultdict(set)
        for a, b, linked, reason in benchmark_pairs(dialogue):
            if reason:
                counters["benchmark_" + reason] += 1
                if reason in {"answer_overlap", "answer_touch"} and a.action != "query_w":
                    early_polar[reason, b.action] += 1
                audit.append((str(shift), name, a.uid, b.uid, reason, "benchmark"))
                continue
            cell = (name, a.role, a.action == "query_w")
            by_cell[cell].add(linked)
            eligible.append((a, b, linked, cell))
            benchmark_counts[linked] += 1
        for a, b, linked, cell in eligible:
            original_mixed = len(by_cell[cell]) == 2
            if original_mixed:
                benchmark_mixed[linked] += 1
            reason = issue(a, b, units, coverage)
            if reason:
                counters[f"extra_{linked}_{reason}"] += 1
                audit.append((str(shift), name, a.uid, b.uid, reason, f"linked={linked}"))
                continue
            feature_tuple = features(a, eye, units, entries)
            if shift == 0:
                cutoff_guard(a, eye, units, entries, feature_tuple)
            if linked and a.action != "query_w" and b.action in {"reply_n", "reply_y"}:
                rows["primary"].append(Case(name, group, quartet, cell, a.start, a.uid, b.uid,
                                            int(b.action == "reply_n"), *feature_tuple))
            else:
                audit.append((str(shift), name, a.uid, b.uid, "outside_polarity", "primary"))
            case = Case(name, group, quartet, cell, a.start, a.uid, b.uid, linked, *feature_tuple)
            rows["all_secondary"].append(case)
            if original_mixed:
                rows["secondary"].append(case)
            else:
                audit.append((str(shift), name, a.uid, b.uid, "benchmark_unmixed", "secondary"))
    keep = mixed(rows["secondary"])
    for row in rows["secondary"]:
        if row.cell not in keep:
            audit.append((str(shift), row.dialogue, row.uid, row.uid_reply, "final_unmixed", "secondary"))
    rows["secondary"] = [row for row in rows["secondary"] if row.cell in keep]
    info = {"benchmark": list(map(benchmark_counts.get, (0, 1), (0, 0))),
            "benchmark_mixed": list(map(benchmark_mixed.get, (0, 1), (0, 0))),
            "handoff_timing": {
                timing: [counters[f"benchmark_{label}_{reason}"] for label in ("other", "answer")]
                for timing, reason in (("before_issue", "overlap"), ("at_issue", "touch"),
                                       ("later_with_gap_speech", "gap_speech"))
            },
            "linked_polar_by_issue": {
                timing: [early_polar[f"answer_{reason}", label] for label in ("reply_y", "reply_n")]
                for timing, reason in (("before_issue", "overlap"), ("at_issue", "touch"))
            },
            "screens": dict(counters)}
    if shift == 0 and counters["rejected_dialogue"] == 0:
        if info["benchmark"] != [144, 1642] or info["benchmark_mixed"] != [130, 558]:
            raise ValueError(f"Unexpected nominal benchmark counts: {info}")
    return rows, info


def shape(gaps):
    half = len(gaps) // 2
    return (sum(gaps[-half:]) - sum(gaps[:half])) / half


def vocab(training):
    counts = Counter(word for row in training for unit in row.question for word in unit)
    return {word: index for index, word in enumerate(sorted(counts, key=lambda word: (-counts[word], word))[:64])}


def tables(training, sample):
    lex = vocab(training)
    history = sorted({label for row in training for label in row.history})
    history_columns = {label: i for i, label in enumerate(history)}
    columns = len(lex) + 1

    def category_rows(rows):
        matrix = np.zeros((len(rows), 4 + 4 * len(history) + 4 * columns))
        for index, row in enumerate(rows):
            vector = matrix[index]
            vector[:4] = row.binary
            for i, label in enumerate(row.history):
                if label in history_columns:
                    vector[4 + i * len(history) + history_columns[label]] = 1
            start = 4 + 4 * len(history)
            tokens = [lex.get(word, len(lex)) for unit in row.question for word in unit]
            vector[start + tokens[0]] = vector[start + columns + tokens[-1]] = 1
            mid = len(row.question) // 2
            for j, part in enumerate((row.question[:mid], row.question[mid:]), 2):
                token_counts = Counter(lex.get(word, len(lex)) for unit in part for word in unit)
                total = sum(token_counts.values())
                for k, count in token_counts.items():
                    vector[start + j * columns + k] = count / total
        return matrix

    continuous = np.array([(*row.numeric, shape(row.gaps)) for row in training])
    test = np.array([(*row.numeric, shape(row.gaps)) for row in sample])
    location = continuous.mean(axis=0)
    scale = continuous.std(axis=0)
    scale[scale == 0] = 1
    x = np.column_stack([np.ones(len(training)), category_rows(training), (continuous - location) / scale])
    z = np.column_stack([np.ones(len(sample)), category_rows(sample), (test - location) / scale])
    return x, z, location[-1], scale[-1]


def logloss(logits, labels):
    return np.logaddexp(0, (1 - 2 * labels) * logits) / np.log(2)


def fit(x, y, weights):
    def loss(beta):
        logits = x @ beta
        penalty = np.r_[0, beta[1:]] * .01
        objective = weights @ np.logaddexp(0, (1 - 2 * y) * logits) + .5 * (penalty @ beta)
        gradient = x.T @ (weights * (expit(logits) - y)) + penalty
        return objective, gradient
    result = minimize(loss, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 1000})
    if not result.success or max(abs(result.jac)) > 1e-6:
        raise RuntimeError(f"Optimization failed: {result.message}")
    return result.x


def support(rows, endpoint):
    by_group = [[sum(row.group == group and row.target == y for row in rows) for y in (0, 1)]
                for group in range(1, 5)]
    counts = [sum(pair[y] for pair in by_group) for y in (0, 1)]
    cells = [len({row.cell for row in rows if row.group == group}) for group in range(1, 5)]
    quartets = len({row.quartet for row in rows})
    if endpoint == "primary":
        allowed = len(rows) >= 100 and all(min(pair) >= 5 for pair in by_group)
    else:
        allowed = len(rows) >= 100 and min(counts) >= 25 and quartets >= 8 and min(cells) >= 2
    return {"counts": counts, "by_group": by_group, "cells": cells, "quartets": quartets,
            "supported": allowed}


def estimate(rows, prediction):
    folds = []
    rng = random.Random(15332385)
    for group in range(1, 5):
        train = [row for row in rows if row.group != group]
        test = sorted((row for row in rows if row.group == group), key=lambda row: (row.dialogue, row.start))
        weights = Counter(row.group for row in train)
        weight = np.array([1 / (len(weights) * weights[row.group]) for row in train])
        y, truth = np.array([row.target for row in train]), np.array([row.target for row in test])
        x, z, center, scale = tables(train, test)
        base = fit(x[:, :-1], y, weight)
        cue = fit(x, y, weight)
        a = z[:, :-1] @ base
        b = z @ cue
        baseline, extended = logloss(a, truth), logloss(b, truth)
        fold = {"base": float(baseline.mean()), "cue": float(extended.mean()), "slope": float(cue[-1])}
        folds.append(fold)
        for row, base_value, cue_value, loss0, loss1 in zip(test, a, b, baseline, extended, strict=True):
            prediction.append([row.dialogue, row.group, row.uid, row.uid_reply, row.target,
                               float(base_value), float(cue_value), float(loss0), float(loss1)])
    shuffled_losses = np.empty((99, 4))
    for draw in range(99):
        for group, fold in enumerate(folds, 1):
            test = sorted((row for row in rows if row.group == group), key=lambda row: (row.dialogue, row.start))
            if draw == 0:
                # The matching fold fits and holds a fixed row order for every draw.
                train = [row for row in rows if row.group != group]
                counts = Counter(row.group for row in train)
                weights = np.array([1 / (len(counts) * counts[row.group]) for row in train])
                x, z, loc, scl = tables(train, test)
                beta = fit(x, np.array([row.target for row in train]), weights)
                fold["held"] = (z[:, :-1] @ beta[:-1], loc, scl, np.array([r.target for r in test]))
            ordinary, loc, scl, truth = fold["held"]
            shuffled = [shape(rng.sample(row.gaps, k=len(row.gaps))) for row in test]
            logits = ordinary + fold["slope"] * (np.array(shuffled) - loc) / scl
            shuffled_losses[draw, group - 1] = logloss(logits, truth).mean()
    for fold in folds:
        del fold["held"]
    gains = np.array([fold["base"] - fold["cue"] for fold in folds])
    offset = 3.182446 * gains.std(ddof=1) / 2
    return {"folds": folds, "gain": float(gains.mean()),
            "interval": [float(gains.mean() - offset), float(gains.mean() + offset)],
            "omit_one": [float(np.delete(gains, i).mean()) for i in range(4)],
            "shuffle_median": float(np.median(shuffled_losses.mean(axis=1)))}


def verdict(clock_results, endpoint):
    nominal = clock_results[0][endpoint]
    if "estimate" not in nominal:
        return "below_support"
    metrics = nominal["estimate"]
    if metrics["interval"][1] <= .01:
        return "useful_gain_failed"
    if (metrics["interval"][0] > .01 and min(metrics["omit_one"]) > 0
            and all(result[endpoint].get("estimate", {}).get("gain", 0) > 0 for result in clock_results[1:])
            and (endpoint != "primary" or sum(fold["slope"] > 0 for fold in metrics["folds"]) >= 3)
            and np.mean([fold["cue"] for fold in metrics["folds"]]) < metrics["shuffle_median"]):
        return "useful_gain"
    return "inconclusive"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cases", nargs="?", type=Path)
    args = parser.parse_args()
    digest(args.archive)
    audit, private, outputs = [], {}, []
    with ZipFile(args.archive) as archive:
        groups = metadata(archive)
        for shift in CLOCKS:
            rows, output = collect(archive, groups, shift, audit)
            phase = {"eligible": {}, "predictions": {}}
            output["shift"] = str(shift)
            output["secondary_before_matching"] = support(rows["all_secondary"], "secondary")
            for endpoint in ("primary", "secondary"):
                cases = rows[endpoint]
                phase["eligible"][endpoint] = [[r.dialogue, r.group, r.uid, r.uid_reply, r.target,
                                                 list(r.numeric), list(r.gaps)] for r in cases]
                phase["predictions"][endpoint] = []
                output[endpoint] = support(cases, endpoint)
                nominal_ok = shift == 0 or outputs[0][endpoint]["supported"]
                if output[endpoint]["supported"] and nominal_ok:
                    output[endpoint]["estimate"] = estimate(cases, phase["predictions"][endpoint])
            private[str(shift)] = phase
            outputs.append(output)
    result = {"clocks": outputs, "verdict": {name: verdict(outputs, name)
                                           for name in ("primary", "secondary")}}
    if args.cases is not None:
        args.cases.write_text(json.dumps({"results": result, "cases": private, "exclusions": audit},
                                         allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()