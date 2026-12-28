"""Independent DOM, rational clock and Newton refit for the S1533M comparison."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import exp, log, log1p, sqrt
from pathlib import Path
from statistics import mean, median, stdev
from typing import NamedTuple
from xml.dom.minidom import parseString
from zipfile import ZipFile
import json
import os
import random
import re

for variable in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.linalg import solve
from scipy.special import expit

QUESTION = {"check", "query_yn", "query_w"}
REPLY = {"reply_y", "reply_n", "reply_w"}
ROOT = "maptaskv2-2/Data/"
SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)*")


class Row(NamedTuple):
    dialogue: str
    group: int
    quartet: str
    start: F
    key: tuple
    target: int
    numeric: tuple
    gaps: tuple
    tags: tuple
    words: tuple


def children(node):
    return [child for child in node.childNodes if child.nodeType == child.ELEMENT_NODE]


def read(archive, name):
    return parseString(archive.read(ROOT + name + ".xml")).documentElement


def references(node, folders):
    keys = set()
    for child in children(node):
        if child.localName == "child":
            filename, fragment = child.getAttribute("href").split("#")
            ids = re.findall(r"\(([^)]+)\)", fragment)
            positions = folders[filename]
            begin, end = positions.index(ids[0]), positions.index(ids[-1])
            assert begin <= end
            keys.update(positions[begin:end + 1])
    return keys


def design(archive):
    people_groups, maps = defaultdict(set), defaultdict(set)
    designs, cohorts = [], []
    for c in read(archive, "corpus-resources/maptask-corpus").getElementsByTagName("conv"):
        pair = {p.getAttribute("href") for p in children(c) if p.getAttribute("role") in ("g", "f")}
        assert len(pair) == 2
        group = 1 + (int(c.getAttribute("quad")) - 1) % 4
        people_groups[group].update(pair)
        maps[group].add(c.getAttribute("map"))
        gathered = [pool for pool in cohorts if pool & pair]
        cohorts = [pool for pool in cohorts if not pool & pair]
        cohorts.append(pair.union(*gathered))
        designs.append((c.getAttribute("id"), group, min(pair), c.getAttribute("eyecontact") == "yes"))
    assert len(cohorts) == 16 and all(len(cohort) == 4 for cohort in cohorts)
    assert len(designs) == 128
    for design_sets in (people_groups, maps):
        assert len(set.union(*design_sets.values())) == sum(map(len, design_sets.values()))
    labels = {member: min(pool) for pool in cohorts for member in pool}
    return [(name, group, labels[member], eyes) for name, group, member, eyes in sorted(designs)]


def ascertain(archive, meta, displacement):
    name, group, quartet, eyes = meta
    units, ids_by_file, mask = {}, {}, defaultdict(list)
    for role in ("g", "f"):
        path = name + "." + role + ".timed-units"
        nodes = children(read(archive, "timed-units/" + path))
        ids_by_file[path + ".xml"] = [node.getAttribute("id") for node in nodes]
        for node in nodes:
            if node.tagName not in ("tu", "sil", "noi"):
                continue
            try:
                left, right = F(node.getAttribute("start")), F(node.getAttribute("end"))
                if not 0 <= left <= right:
                    raise ValueError("Invalid interval")
            except (ValueError, ZeroDivisionError):
                if node.tagName == "tu":
                    raise
                continue
            left += displacement if role == "f" else 0
            right += displacement if role == "f" else 0
            if 0 <= left < right:
                mask[role].append((left, right))
            if node.tagName == "tu":
                raw = "".join(item.data for item in node.childNodes if item.nodeType == item.TEXT_NODE)
                units[node.getAttribute("id")] = (left, right, role, raw)
    alphabetic = {k: u for k, u in units.items() if any(c.isascii() and c.isalpha() for c in u[3])}
    moves, partitions, entries, spent = {}, {}, [], set()
    for role in ("g", "f"):
        path = name + "." + role + ".moves"
        nodes = children(read(archive, "moves/" + path))
        partitions[path + ".xml"] = [node.getAttribute("id") for node in nodes]
        for level, node in enumerate(nodes):
            mid = node.getAttribute("id")
            real = node.tagName == "move"
            if real:
                moves[mid] = (node.getAttribute("label"), node.getAttribute("aban") == "true_aban",
                              node.getAttribute("meta") == "true_meta", level)
            marks = references(node, ids_by_file) & units.keys()
            if marks and node.tagName in ("move", "ims"):
                start = min(units[k][0] for k in marks)
                end = max(units[k][1] for k in marks)
                entries.append((start, end, role, mid if real else None, marks))
                spent.update(marks)
    entries.extend((units[k][0], units[k][1], units[k][2], None, {k}) for k in units.keys() - spent)
    entries.sort(key=lambda row: row[0])
    tied = {a[0] for a, b in zip(entries, entries[1:]) if a[0] == b[0]}

    def index(folder):
        owner_by_move, owners = defaultdict(set), {}
        nodes = read(archive, f"{folder}/{name}.{folder}").getElementsByTagName(folder[:-1])
        for node in nodes:
            gid = node.getAttribute("id")
            members = references(node, partitions) & moves.keys()
            owners[gid] = (node.getAttribute("type"), node.getAttribute("aban"), members)
            for mid in members:
                owner_by_move[mid].add(gid)
        return owner_by_move, owners

    game_by_move, games = index("games")
    txn_by_move, transactions = index("transactions")
    questions = []
    cells = defaultdict(set)
    timing, early_polar = Counter(), Counter()
    for A, B in zip(entries, entries[1:]):
        a0, a1, sender, a, amarks = A
        b0, b1, partner, b, bmarks = B
        if a is None or b is None or a0 in tied or b0 in tied or sender == partner or b0 - a0 > 30:
            continue
        qa, aban_a, meta_a, _ = moves[a]
        rb, aban_b, meta_b, _ = moves[b]
        if qa not in QUESTION or aban_a or len(game_by_move[a]) != 1 or len(game_by_move[b]) != 1:
            continue
        ta = txn_by_move[a]
        if len(ta) != 1 or ta != txn_by_move[b] or transactions[next(iter(ta))][0] != "normal":
            continue
        ga = next(iter(game_by_move[a]))
        gtype, gaban, members = games[ga]
        if qa != gtype or gaban == "true_aban" or {mid for mid in members if moves[mid][0] in QUESTION} != {a}:
            continue
        linked = int(ga in game_by_move[b])
        if linked and (aban_b or {mid for mid in members if moves[mid][0] in REPLY} != {b}):
            continue
        if b0 <= a1:
            relation = "before_issue" if b0 < a1 else "at_issue"
            timing[relation, linked] += 1
            if linked and qa != "query_w" and rb in ("reply_y", "reply_n"):
                early_polar[relation, rb] += 1
            continue
        if any(t < b0 and e > a1 for t, e, _, _ in units.values()):
            timing["later_with_gap_speech", linked] += 1
            continue
        cell = (name, sender, qa == "query_w")
        cells[cell].add(linked)
        questions.append((A, B, qa, rb, cell, linked))

    def covers(role, lower, upper):
        edge = None
        for start, end in sorted(mask[role]):
            if end < lower:
                continue
            if edge is None:
                if start > lower:
                    break
                edge = end
            elif start > edge + F(1, 10):
                break
            else:
                edge = max(edge, end)
            if edge >= upper:
                return True
        return False

    primary, secondary, prior = [], [], Counter()
    unfiltered, after_screens = Counter(), Counter()
    for A, B, qa, rb, cell, linked in questions:
        unfiltered[linked] += 1
        if len(cells[cell]) == 2:
            prior[linked] += 1
        a0, a1, sender, a, amarks = A
        b0, b1, partner, b, bmarks = B
        if moves[a][2] or moves[b][2] or moves[b][1] or rb == "uncodable":
            continue
        if any(left <= a1 < right and role == partner for left, right, role, _ in alphabetic.values()):
            continue
        if not covers("g", a1 - 10, b1) or not covers("f", a1 - 10, b1):
            continue
        first = {k for k, u in alphabetic.items() if u[2] == partner and u[0] == b0}
        if len(first) != 1 or not first <= bmarks:
            continue
        current = sorted((alphabetic[key] for key in amarks & alphabetic.keys()), key=lambda u: u[:2])
        if len(current) < 5 or any(left >= right or role != sender for left, right, role, _ in current):
            continue
        intervals = [nxt[0] - prev[1] for prev, nxt in zip(current, current[1:])]
        if min(intervals) < 0:
            continue
        if any(a0 <= left < a1 and right > a0 and k not in amarks for k, (left, right, _, _) in alphabetic.items()):
            continue

        after_screens[linked] += 1
        gaps = tuple(float(gap / (a1 - a0)) for gap in intervals)
        mid = mean(gaps)
        numbers = [float(min(a1, 600) / 600), float(a1 - a0), len(current), min(gaps), max(gaps),
                   mid, sqrt(mean((gap - mid) ** 2 for gap in gaps))]
        tags = [int(sender == "g"), int(qa == "query_yn"), int(qa == "query_w"), int(eyes)]
        for role in ("g", "f"):
            for width in (2, 10):
                numbers.append(sum(s == role and a0 - width <= t < a0 for t, _, s, _ in alphabetic.values()))
                numbers.append(sum(s == role and mid is not None and a0 - width <= t < a0
                                   for t, _, s, mid, _ in entries))
            latest = max((end for t, end, s, _ in alphabetic.values() if s == role and t < a0 and end <= a0),
                         default=a0 - 10)
            numbers.append(float(min(a0 - latest, 10)))
            finished = sorted((end, t, moves[mid][3], moves[mid][0]) for t, end, s, mid, _ in entries
                              if s == role and mid is not None and t < a0 and end <= a0)
            tags.extend(([item[-1] for item in reversed(finished[-2:])] + ["<missing>"] * 2)[:2])
        words = tuple(tuple(TOKEN.findall(unit[3].lower())) for unit in current)
        args = (tuple(numbers), gaps, tuple(tags), words)
        if linked and qa != "query_w" and rb in ("reply_n", "reply_y"):
            primary.append(Row(name, group, quartet, a0, (name, a, b), int(rb == "reply_n"), *args))
        if len(cells[cell]) == 2:
            secondary.append((cell, Row(name, group, quartet, a0, (name, a, b), linked, *args)))
    final_cells = defaultdict(set)
    for cell, row in secondary:
        final_cells[cell].add(row.target)
    return (primary, [row for cell, row in secondary if len(final_cells[cell]) == 2],
            [unfiltered[0], unfiltered[1]], [prior[0], prior[1]],
            timing, early_polar, [after_screens[0], after_screens[1]])


def gap_position(gaps):
    n = len(gaps) // 2
    return mean(gaps[-n:]) - mean(gaps[:n])


def feature_matrix(train, test):
    counts = Counter(word for row in train for unit in row.words for word in unit)
    vocabulary = sorted(counts, key=lambda word: (-counts[word], word))[:64]
    keyword = {word: i for i, word in enumerate(vocabulary)}
    depth = len(vocabulary) + 1
    history = sorted({label for row in train for label in row.tags[4:]})

    def categorical(row):
        encoded = list(row.tags[:4])
        encoded.extend(int(label == candidate) for label in row.tags[4:] for candidate in history)
        tokens = [word for unit in row.words for word in unit]
        first = keyword.get(tokens[0], depth - 1)
        last = keyword.get(tokens[-1], depth - 1)
        encoded.extend(int(i == first) for i in range(depth))
        encoded.extend(int(i == last) for i in range(depth))
        split = len(row.words) // 2
        for half in (row.words[:split], row.words[split:]):
            bag = [keyword.get(word, depth - 1) for unit in half for word in unit]
            encoded.extend(bag.count(i) / len(bag) if bag else 0. for i in range(depth))
        return encoded

    raw = np.array([(*row.numeric, gap_position(row.gaps)) for row in train])
    loc, scale = raw.mean(axis=0), raw.std(axis=0)
    scale[scale == 0] = 1

    def matrix(rows):
        continuous = np.array([(*row.numeric, gap_position(row.gaps)) for row in rows])
        return np.column_stack([np.ones(len(rows)), [categorical(row) for row in rows], (continuous - loc) / scale])

    return matrix(train), matrix(test), loc[-1], scale[-1]


def newton(x, y, weight):
    ridge = np.full(x.shape[1], .01)
    ridge[0] = 0
    beta = np.zeros(x.shape[1])
    for _ in range(30):
        probability = expit(x @ beta)
        gradient = x.T @ ((probability - y) * weight) + ridge * beta
        if np.max(np.abs(gradient)) < 1e-10:
            return beta
        fisher = x.T @ ((probability * (1 - probability) * weight)[:, None] * x)
        fisher.flat[::len(beta) + 1] += ridge
        beta -= solve(fisher, gradient, assume_a="pos")
    raise RuntimeError("Independent Newton iteration did not converge")


def individual_loss(logit, outcome):
    s = (1 - 2 * outcome) * logit
    return (max(0, s) + log1p(exp(-abs(s)))) / log(2)


def near(a, b, tolerance=2e-6):
    if abs(a - b) > tolerance:
        raise AssertionError(f"Numeric mismatch {a} versus {b}")


def audit_model(rows, scores, ledger):
    external = {(name, a, b): (group, label, base_logit, score_logit, base_loss, score_loss)
                for name, group, a, b, label, base_logit, score_logit, base_loss, score_loss in ledger}
    assert len(external) == len(rows)
    folds, shuffles = [], []
    for index, fold in enumerate(scores["folds"], 1):
        train = [row for row in rows if row.group != index]
        test = sorted((row for row in rows if row.group == index), key=lambda row: (row.dialogue, row.start))
        sizes = Counter(row.group for row in train)
        weight = np.array([1 / (len(sizes) * sizes[row.group]) for row in train])
        labels = np.array([row.target for row in train])
        x, z, center, scale = feature_matrix(train, test)
        simple, full = newton(x[:, :-1], labels, weight), newton(x, labels, weight)
        base_logits = z[:, :-1] @ simple
        non_gap = z[:, :-1] @ full[:-1]
        full_logits = non_gap + full[-1] * z[:, -1]
        near(full[-1], fold["slope"], 1e-5)
        loss_a, loss_b = [], []
        for row, logit_a, logit_b in zip(test, base_logits, full_logits):
            group, label, a, b, l0, l1 = external[row.key]
            assert (group, label) == (row.group, row.target)
            near(individual_loss(a, label), l0, 1e-12)
            near(individual_loss(b, label), l1, 1e-12)
            near(logit_a, a, 5e-5)
            near(logit_b, b, 5e-5)
            loss_a.append(individual_loss(logit_a, label))
            loss_b.append(individual_loss(logit_b, label))
        near(mean(loss_a), fold["base"])
        near(mean(loss_b), fold["cue"])
        folds.append(mean(loss_a) - mean(loss_b))
        shuffles.append((test, non_gap, center, scale, full[-1]))
    average = mean(folds)
    band = 3.182446 * stdev(folds) / 2
    near(average, scores["gain"])
    for actual, expected in zip((average - band, average + band), scores["interval"]):
        near(actual, expected)
    for i, expected in enumerate(scores["omit_one"]):
        near(mean(folds[:i] + folds[i + 1:]), expected)
    rng = random.Random(15332385)
    fake = []
    for _ in range(99):
        draw = []
        for test, ordinary, center, scale, beta in shuffles:
            loss = []
            for row, stem in zip(test, ordinary):
                ordered = rng.sample(row.gaps, len(row.gaps))
                logit = stem + beta * (gap_position(ordered) - center) / scale
                loss.append(individual_loss(logit, row.target))
            draw.append(mean(loss))
        fake.append(mean(draw))
    near(median(fake), scores["shuffle_median"])


def compare(archive, original):
    with ZipFile(archive) as z:
        designs = design(z)
        for clock, shift in (("0", F(0)), ("-0.10", F(-1, 10)), ("0.10", F(1, 10))):
            ref = next(phase for phase in original["results"]["clocks"] if phase["shift"] == clock)
            rows = [ascertain(z, conversation, shift) for conversation in designs]
            for column, field in ((2, "benchmark"), (3, "benchmark_mixed")):
                assert list(map(sum, zip(*(item[column] for item in rows)))) == ref[field]
            timing = sum((item[4] for item in rows), Counter())
            early_polar = sum((item[5] for item in rows), Counter())
            for relation in ("before_issue", "at_issue", "later_with_gap_speech"):
                assert [timing[relation, linked] for linked in (0, 1)] == ref["handoff_timing"][relation]
            for relation in ("before_issue", "at_issue"):
                assert [early_polar[relation, label] for label in ("reply_y", "reply_n")] == ref[
                    "linked_polar_by_issue"][relation]
            covered = list(map(sum, zip(*(item[6] for item in rows))))
            assert covered == ref["secondary_before_matching"]["counts"]
            print(clock, "timing and coverage agree",
                  {k: ref[k] for k in ("handoff_timing", "linked_polar_by_issue", "benchmark", "benchmark_mixed")},
                  "after extra screens", covered)
            for column, endpoint in enumerate(("primary", "secondary")):
                data = [row for item in rows for row in item[column]]
                got = {row.key: row for row in data}
                trace = original["cases"][clock]
                assert len(got) == len(data) == len(trace["eligible"][endpoint])
                counts = Counter((row.group, row.target) for row in data)
                assert [[counts[group, y] for y in (0, 1)] for group in range(1, 5)] == ref[endpoint]["by_group"]
                assert len({row.quartet for row in data}) == ref[endpoint]["quartets"]
                for dialogue, group, a, b, outcome, numeric, gaps in trace["eligible"][endpoint]:
                    row = got[(dialogue, a, b)]
                    assert (group, outcome) == (row.group, row.target)
                    assert len(numeric) == len(row.numeric) and len(gaps) == len(row.gaps)
                    for x, y in zip(numeric + gaps, row.numeric + row.gaps):
                        near(x, y, 1e-12)
                if "estimate" in ref[endpoint]:
                    audit_model(data, ref[endpoint]["estimate"], trace["predictions"][endpoint])
                print(clock, endpoint, ref[endpoint]["counts"], "XML, features and held losses agree",
                      round(ref[endpoint].get("estimate", {}).get("gain", 0), 8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    if sha256(args.archive.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S1533M input")
    compare(args.archive, json.loads(args.cases.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()