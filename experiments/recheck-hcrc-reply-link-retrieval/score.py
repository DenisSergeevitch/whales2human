"""Frozen exploratory HCRC retrieval and calibration. See plan.md."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean, stdev
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import math
import os
import random
import re

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp

PIN = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
ROOT = "maptaskv2-2/Data/"
Q = {"check", "query_yn", "query_w"}
R = {"reply_y", "reply_n", "reply_w"}
ROLES = ("f", "g")
OPPOSITE = {"f": "g", "g": "f"}
TICKS = 10000
HORIZON = 15 * TICKS
GAP = TICKS // 10
PLAN_PENALTY = 0.01
SENSITIVITY_PENALTY = 0.00001
LINK = re.compile(r"([^#]+)#id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?")
CHILD = "{http://nite.sourceforge.net/}child"


@dataclass(frozen=True)
class Move:
    key: str
    role: str
    ordinal: int
    label: str
    flagged: bool
    start: int | None
    end: int | None

    @property
    def timed(self):
        return self.start is not None and self.end > self.start


@dataclass(frozen=True)
class Dialogue:
    key: str
    quartet: str
    fold: int
    moves: tuple
    starts: dict
    intervals: dict
    memberships: dict
    game_flags: dict
    gold: dict


@dataclass(frozen=True)
class Issue:
    dialogue: str
    quartet: str
    fold: int
    target: Move
    candidates: tuple
    truth: tuple
    features: tuple


def read(archive, path):
    return ET.fromstring(archive.read(ROOT + path))


def verify(path, archive):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected archive SHA-256")
    license_text = archive.read("maptaskv2-2/00LICENSE.txt").decode("utf-8").lower()
    if "attribution-sharealike 4.0 international" not in license_text:
        raise ValueError("Expected CC BY-SA 4.0 in the embedded terms")


def index(root):
    rows = tuple(row for row in root if "id" in row.attrib)
    by_id = {row.attrib["id"]: i for i, row in enumerate(rows)}
    if len(by_id) != len(rows):
        raise ValueError("Duplicate XML ID")
    return rows, by_id


def referenced(node, streams):
    for child in node.findall(CHILD):
        filename, first, last = LINK.fullmatch(child.attrib["href"]).groups()
        rows, positions = streams[filename]
        lo, hi = positions[first], positions[last or first]
        if hi < lo:
            raise ValueError("Reversed XML range")
        yield from rows[lo:hi + 1]


def tick(value):
    dec = Decimal(value) * TICKS
    if not dec.is_finite() or dec < 0 or dec != dec.to_integral_value():
        raise ValueError("Unexpected clock precision or bounds")
    return int(dec)


def metadata(archive):
    people = {x.attrib["id"] for x in read(archive, "corpus-resources/maptask-participants.xml").iter("speaker")}
    maps = {x.attrib["id"] for x in read(archive, "corpus-resources/maptask-landmarks.xml").iter("map")}
    vocabulary = {
        v.text.strip() for code in read(archive, "maptask.xml").iter("code")
        if code.get("name") == "move" for attr in code if attr.get("name") == "label" for v in attr
    }
    if not (Q | R) <= vocabulary:
        raise ValueError("Missing move labels")
    graph = defaultdict(set)
    rows = []
    for node in read(archive, "corpus-resources/maptask-corpus.xml").iter("conv"):
        pair = {}
        for child in node:
            filename, speaker, last = LINK.fullmatch(child.attrib["href"]).groups()
            if filename != "maptask-participants.xml" or last or speaker not in people:
                raise ValueError("Unresolved speaker")
            pair[child.attrib["role"]] = speaker
        if set(pair) != set(ROLES) or len(node) != 2 or node.attrib["map"] not in maps:
            raise ValueError("Unexpected corpus metadata")
        a, b = pair["f"], pair["g"]
        graph[a].add(b)
        graph[b].add(a)
        rows.append((node.attrib["id"], a, b, node.attrib["map"], (int(node.attrib["quad"]) - 1) % 4 + 1))
    quartet = {}
    for root in sorted(graph):
        if root in quartet:
            continue
        todo = [root]
        while todo:
            speaker = todo.pop()
            if speaker not in quartet:
                quartet[speaker] = root
                todo.extend(graph[speaker])
    group_of_map = defaultdict(set)
    group_of_quartet = defaultdict(set)
    output = []
    for key, a, b, map_id, fold in sorted(rows):
        if quartet[a] != quartet[b]:
            raise ValueError("Broken participant grouping")
        group_of_map[map_id].add(fold)
        group_of_quartet[quartet[a]].add(fold)
        output.append((key, quartet[a], fold))
    if (len(output) != 128 or len({r[0] for r in output}) != 128 or len(group_of_quartet) != 16
            or {r[2] for r in output} != {1, 2, 3, 4}
            or any(len(folds) != 1 for table in (group_of_map, group_of_quartet) for folds in table.values())):
        raise ValueError("Unexpected sample or crossing map/participant folds")
    return output, vocabulary


def load_dialogue(archive, key, quartet, fold, shift):
    move_streams = {}
    starts, intervals = {}, {}
    moves = {}
    for role in ROLES:
        stem = f"{key}.{role}"
        timed_name = f"{stem}.timed-units.xml"
        timed = index(read(archive, f"timed-units/{timed_name}"))
        offset = shift if role == "f" else 0
        units = {}
        starts[role], intervals[role] = [], []
        for node in timed[0]:
            if node.tag not in {"tu", "sil", "noi"}:
                continue
            start, end = (tick(node.attrib[name]) + offset for name in ("start", "end"))
            if end < start:
                raise ValueError("Reversed timed unit")
            if node.tag == "tu":
                units[node.attrib["id"]] = (start, end)
                starts[role].append(start)
            if end > start:
                intervals[role].append((start, end))
        name = f"{stem}.moves.xml"
        stream = index(read(archive, f"moves/{name}"))
        move_streams[name] = stream
        for ordinal, node in enumerate(stream[0]):
            if node.tag != "move":
                continue
            edges = [units[x.attrib["id"]] for x in referenced(node, {timed_name: timed}) if x.tag == "tu"]
            node_id = node.attrib["id"]
            if node_id in moves:
                raise ValueError("Duplicate move across roles")
            clean = node.get("aban") != "true_aban" and node.get("meta") != "true_meta"
            start = min((x[0] for x in edges), default=None)
            end = max((x[1] for x in edges), default=None)
            moves[node_id] = Move(node_id, role, ordinal, node.get("label", ""), not clean, start, end)
    memberships = defaultdict(set)
    game_flags = {}
    games = {}
    for game in read(archive, f"games/{key}.games.xml").iter("game"):
        game_id = game.attrib["id"]
        if game_id in games:
            raise ValueError("Duplicate game ID")
        members = {x.attrib["id"] for x in referenced(game, move_streams) if x.tag == "move"}
        games[game_id] = members
        game_flags[game_id] = game.get("aban") == "true_aban"
        for member in members:
            memberships[member].add(game_id)
    gold = {}
    for game in read(archive, f"games/{key}.games.xml").iter("game"):
        game_id = game.attrib["id"]
        if game_flags[game_id]:
            continue
        members = [moves[mid] for mid in games[game_id]]
        questions = [m for m in members if m.label in Q]
        replies = [m for m in members if m.label in R]
        if len(questions) != 1 or len(replies) != 1:
            continue
        a, b = questions[0], replies[0]
        if (a.role != b.role and a.label == game.get("type") and not a.flagged and not b.flagged
                and (a.label == "query_w") == (b.label == "reply_w")
                and memberships[a.key] == memberships[b.key] == {game_id}):
            gold[b.key] = a
    return Dialogue(key, quartet, fold, tuple(moves.values()),
                    {role: tuple(sorted(values)) for role, values in starts.items()},
                    {role: tuple(sorted(values)) for role, values in intervals.items()},
                    dict(memberships), game_flags, gold)


def covered(rows, t):
    stop = bisect_left(rows, (t,))
    active_start, active_end = None, None
    for lo, hi in rows[:stop]:
        hi = min(t, hi)
        if active_end is None or lo > active_end + GAP:
            active_start, active_end = lo, hi
        else:
            active_end = max(active_end, hi)
        if active_end == t:
            return active_start <= t - HORIZON
    return False


def proximity(a, t):
    return t - a.end, t - a.start, a.ordinal


def feature(a, b, starts):
    t = b.start
    base = (int(b.role == "f"), min(t / TICKS, 600) / 600,
            math.log1p((t - a.end) / TICKS) / math.log(16),
            math.log1p(min((t - a.start) / TICKS, 30)) / math.log(31))
    history = []
    for lo, hi, closed in [(a.end, t, False), (a.start, a.end, True), (t - 10 * TICKS, t, False)]:
        for role in (a.role, b.role):
            times = starts[role]
            high = bisect_right(times, hi) if closed else bisect_left(times, hi)
            history.append(min(20, high - bisect_right(times, lo)) / 20)
    return base + tuple(history)


def truth_for(d, a, b, vocabulary):
    if d.gold.get(b.key) == a:
        return 1
    am, bm = d.memberships.get(a.key, set()), d.memberships.get(b.key, set())
    if (len(am) == len(bm) == 1 and am != bm and not a.flagged and not b.flagged
            and b.label in vocabulary and b.label != "uncodable"
            and not any(d.game_flags[g] for g in am | bm)):
        return 0
    return -1


def opportunities(d, vocabulary, counts, ledger):
    timing = Counter(m.start for m in d.moves if m.start is not None)
    questions = {role: sorted((m for m in d.moves if m.role == role and m.timed and m.label in Q and not m.flagged),
                              key=lambda m: (m.end, m.ordinal)) for role in ROLES}
    ends = {role: [m.end for m in questions[role]] for role in ROLES}
    result = []
    for b in sorted(d.moves, key=lambda m: (m.start is None, m.start or 0, m.role, m.ordinal)):
        a = d.gold.get(b.key)
        counts["moves"] += 1
        counts["reference_links"] += a is not None
        t = b.start
        t_available = t is not None and a is not None and a.end is not None
        outside = t_available and not 0 < t - a.end <= HORIZON
        ties = t is not None and timing[t] != 1
        pre_covered = t is not None and all(covered(d.intervals[role], t) for role in ROLES)
        anchor = b.timed and not ties and pre_covered
        counts["timed_anchors"] += b.timed
        counts["anchor_ties"] += b.timed and ties
        counts["anchor_coverage_fail"] += b.timed and not ties and not pre_covered
        if not anchor or outside or (a is not None and not a.timed):
            if a is not None:
                reason = ("reference_timing" if outside else "reference_tie" if ties else
                          "reference_coverage" if t is not None and not pre_covered else
                          "reference_duration")
                counts[reason] += 1
                ledger.append([d.key, b.key, a.key, reason])
            if not anchor:
                if a is None:
                    ledger.append([d.key, b.key, None, "anchor_duration" if not b.timed else
                                   "anchor_tie" if ties else "anchor_coverage"])
                continue
        role = OPPOSITE[b.role]
        low = bisect_left(ends[role], t - HORIZON)
        high = bisect_left(ends[role], t)
        pool = tuple(sorted(questions[role][low:high], key=lambda m: proximity(m, t)))
        prefix_starts = {k: v[:bisect_left(v, t)] for k, v in d.starts.items()}
        prefix_pool = tuple(sorted((m for m in questions[role] if m.start < t and m.end < t
                                    and m.end >= t - HORIZON), key=lambda m: proximity(m, t)))
        values = tuple(feature(m, b, d.starts) for m in pool)
        if prefix_pool != pool or tuple(feature(m, b, prefix_starts) for m in prefix_pool) != values:
            raise AssertionError("Features changed after censoring the future")
        counts["eligible_anchors"] += 1
        if not pool:
            counts["no_candidates"] += 1
            ledger.append([d.key, b.key, None, "no_candidates"])
            continue
        labels = tuple(truth_for(d, m, b, vocabulary) for m in pool)
        counts["with_candidates"] += 1
        counts["singleton_pools"] += len(pool) == 1
        counts["positives"] += labels.count(1)
        counts["negatives"] += labels.count(0)
        counts["unknown_pairs"] += labels.count(-1)
        counts["all_pairs_unknown"] += all(label < 0 for label in labels)
        if 1 in labels and len(pool) == 1:
            counts["reference_singleton"] += 1
            ledger.append([d.key, b.key, a.key, "reference_singleton"])
        if 1 in labels and len(pool) > 1:
            counts["primary_issues"] += 1
            counts["primary_nearest_wrong"] += labels[0] != 1
        if -1 in labels:
            ledger.append([d.key, b.key, [m.key for m, y in zip(pool, labels) if y == -1], "unknown_pairs"])
        result.append(Issue(d.key, d.quartet, d.fold, b, pool, labels, values))
    return result


def weights(issues):
    components = defaultdict(Counter)
    for row in issues:
        components[row.fold][row.quartet] += 1
    return np.array([1 / (len(components) * len(components[row.fold])
                          * components[row.fold][row.quartet]) for row in issues])


@dataclass
class Design:
    issues: list
    x: np.ndarray
    y: np.ndarray
    lengths: np.ndarray
    starts: np.ndarray
    issue_index: np.ndarray
    case_weights: np.ndarray
    row_weights: np.ndarray

    @classmethod
    def build(cls, issues, ranking, full):
        features, labels, lengths = [], [], []
        for row in issues:
            known = [i for i, label in enumerate(row.truth) if ranking or label >= 0]
            if not known:
                raise ValueError("Empty issue in design")
            features.extend(row.features[i][:10 if full else 4] for i in known)
            labels.extend(row.truth[i] == 1 for i in known)
            lengths.append(len(known))
        x = np.array(features, dtype=float)
        if not ranking:
            x = np.column_stack((np.ones(len(x)), x))
        lengths = np.array(lengths)
        starts = np.r_[0, np.cumsum(lengths[:-1])]
        case_weights = weights(issues)
        return cls(issues, x, np.array(labels, dtype=float), lengths, starts,
                   np.repeat(np.arange(len(issues)), lengths), case_weights,
                   np.repeat(case_weights / (1 if ranking else lengths), lengths))


def objective(beta, design, ranking, penalty_strength=PLAN_PENALTY):
    z = design.x @ beta
    penalty = penalty_strength * beta
    if not ranking:
        penalty[0] = 0
    if ranking:
        maxes = np.maximum.reduceat(z, design.starts)
        shifted = z - maxes[design.issue_index]
        exponents = np.exp(shifted)
        sums = np.add.reduceat(exponents, design.starts)
        probabilities = exponents / sums[design.issue_index]
        loss = (design.case_weights @ (maxes + np.log(sums))
                - design.row_weights @ (design.y * z))
    else:
        probabilities = expit(z)
        loss = design.row_weights @ (np.logaddexp(0, z) - design.y * z)
    gradient = design.x.T @ (design.row_weights * (probabilities - design.y))
    return loss + beta @ penalty / 2, gradient + penalty


def coefficients(design, ranking, penalty_strength=PLAN_PENALTY):
    fit = minimize(objective, np.zeros(design.x.shape[1]),
                   args=(design, ranking, penalty_strength), jac=True,
                   method="L-BFGS-B", options={"maxiter": 2000, "gtol": 1e-8, "ftol": 1e-14})
    if not fit.success or not np.isfinite(fit.x).all() or not np.isfinite(fit.fun):
        raise RuntimeError(f"Optimizer failed: {fit.message}")
    return fit.x


def make_gain(values):
    values = list(map(float, values))
    center = mean(values)
    margin = 3.182446 * stdev(values) / 2
    return {"gain": center, "lo": center - margin, "hi": center + margin,
            "by_fold": values, "omissions": [mean(values[:i] + values[i + 1:]) for i in range(4)]}


def top_indices(values, design):
    maxes = np.maximum.reduceat(values, design.starts)
    indices = np.arange(len(values))
    hit = values == maxes[design.issue_index]
    return np.minimum.reduceat(np.where(hit, indices, len(values)), design.starts)


def loss_per_issue(scores, design):
    return np.array([logsumexp(scores[i:i + n]) - scores[i:i + n][design.y[i:i + n] == 1][0]
                     for i, n in zip(design.starts, design.lengths)])


def average_by_quartet(rows, values):
    grouped = defaultdict(list)
    for row, value in zip(rows, values):
        grouped[row.quartet].append(float(value))
    return {str(i): {"n": len(v), "value": mean(v)} for i, v in enumerate(grouped.values(), 1)}


def run_primary(issues, private, rng, audit=None):
    primary = [r for r in issues if len(r.truth) >= 2 and 1 in r.truth]
    primary = sorted(primary, key=lambda r: (r.fold, r.dialogue, r.target.start))
    sizes = Counter(r.fold for r in primary)
    support = {"n": len(primary), "quartets": len({r.quartet for r in primary}),
               "sizes": [sizes[k] for k in range(1, 5)]}
    if len(primary) < 80 or support["quartets"] < 8 or len(sizes) < 4:
        return {"support": support, "status": "insufficient"}
    answers = []
    for fold in range(1, 5):
        train = [r for r in primary if r.fold != fold]
        test = [r for r in primary if r.fold == fold]
        designs = [Design.build(train, True, full) for full in (False, True)]
        held = [Design.build(test, True, full) for full in (False, True)]
        models = [coefficients(d, True) for d in designs]
        if audit:
            audit(designs, held, models, True)
        panel = held[1]
        logits = [d.x @ coef for d, coef in zip(held, models)]
        winners = [top_indices(z, panel) for z in logits]
        simple = panel.y[panel.starts]
        base, full = (panel.y[index] for index in winners)
        base_loss, full_loss = (loss_per_issue(z, panel) for z in logits)
        strata = defaultdict(list)
        for i, row in enumerate(test):
            t = row.target.start
            for rank in range(panel.lengths[i]):
                strata[(row.dialogue, row.target.role, t // (60 * TICKS), rank)].append(panel.starts[i] + rank)
        history_vectors = panel.x[:, 4:]
        shuffle_lists = []
        movable = set()
        for key in sorted(strata):
            group = strata[key]
            vectors = history_vectors[group]
            if len(group) > 1 and np.any(vectors != vectors[0]):
                shuffle_lists.append(group)
                movable.update(panel.issue_index[group].tolist())

        outcomes = Counter()
        for i, row in enumerate(test):
            outcomes[f"base_{int(base[i])}_history_{int(full[i])}"] += 1
            if not (simple[i] and base[i] and full[i]):
                offset = panel.starts[i]
                ids = [m.key for m in row.candidates]
                private.append([row.dialogue, row.target.key, ids[row.truth.index(1)],
                                ids[0], ids[winners[0][i] - offset], ids[winners[1][i] - offset]])
        directions = {}
        for role in ROLES:
            selected = np.array([row.target.role == role for row in test], dtype=bool)
            directions[role] = [int(sum(values[selected])) for values in
                                (np.ones(len(test)), simple, base, full)]
        answers.append((panel, history_vectors @ models[1][4:], panel.x[:, :4] @ models[1][:4],
                        shuffle_lists, movable, simple, base, full, base_loss, full_loss, outcomes,
                        directions))
    proximity_accuracy = [p.case_weights @ base for p, _, _, _, _, _, base, *_ in answers]
    full_accuracy = [p.case_weights @ full for p, _, _, _, _, _, _, full, *_ in answers]
    nearest_accuracy = [p.case_weights @ simple for p, _, _, _, _, simple, *_ in answers]
    effects = make_gain(np.subtract(full_accuracy, proximity_accuracy))
    loss_effects = make_gain([p.case_weights @ (base_loss - full_loss) for
                             p, _, _, _, _, _, _, _, base_loss, full_loss, _, _ in answers])
    null_gains = []
    for _ in range(999):
        fold_gains = []
        for (panel, delta, base_part, strata, _, _, base, *_) in answers:
            fixed_delta = delta.copy()
            for stratum in strata:
                order = stratum.copy()
                rng.shuffle(order)
                fixed_delta[stratum] = delta[order]
            recovered = panel.y[top_indices(base_part + fixed_delta, panel)]
            fold_gains.append(panel.case_weights @ (recovered - base))
        null_gains.append(mean(fold_gains))
    tail = sorted(null_gains)[math.ceil(0.95 * len(null_gains)) - 1]
    counts = sum((r[10] for r in answers), Counter())
    directions = {role: np.sum([row[11][role] for row in answers], axis=0).tolist() for role in ROLES}
    transferable = sum(len(row[4]) for row in answers)
    passed = (effects["gain"] >= 0.05 and effects["lo"] > 0 and
              mean(full_accuracy) > mean(nearest_accuracy) and min(effects["omissions"]) > 0 and
              counts["base_0_history_1"] > counts["base_1_history_0"] and
              transferable >= len(primary) / 2 and effects["gain"] > tail)
    return {"support": support, "status": "passes_nominal" if passed else "fails_nominal",
            "nearest_accuracy": mean(nearest_accuracy), "proximity_accuracy": mean(proximity_accuracy),
            "history_accuracy": mean(full_accuracy), "paired_accuracy": effects, "paired_log_loss": loss_effects,
            "proximity_log_loss": mean(p.case_weights @ lb for p, _, _, _, _, _, _, _, lb, *_ in answers),
            "history_log_loss": mean(p.case_weights @ lh for p, _, _, _, _, _, _, _, _, lh, *_ in answers),
            "discordance": dict(counts), "directions": directions, "transferable": transferable,
            "placebo_p95": tail, "placebo_median": float(np.median(null_gains)),
            "by_quartet": [average_by_quartet(panel.issues, full - base)
                           for panel, _, _, _, _, _, base, full, *_ in answers]}


def run_broad(issues, audit=None, penalty_strength=PLAN_PENALTY):
    broad = [r for r in issues if any(y >= 0 for y in r.truth)]
    folds = [[r for r in broad if r.fold == i] for i in range(1, 5)]
    support = {"n": len(broad), "quartets": len({r.quartet for r in broad}),
               "positive": [sum(r.truth.count(1) for r in held) for held in folds],
               "negative": [sum(r.truth.count(0) for r in held) for held in folds]}
    if (any(sum(support[k]) < 100 or min(support[k]) < 1 for k in ("positive", "negative"))
            or support["quartets"] < 8):
        return {"support": support, "status": "insufficient"}
    losses, calibration, rates = [], [], []
    for i, test in enumerate(folds):
        train = [row for j, fold in enumerate(folds) if i != j for row in fold]
        designs = [Design.build(train, False, full) for full in (False, True)]
        held = [Design.build(test, False, full) for full in (False, True)]
        models = [coefficients(d, False, penalty_strength) for d in designs]
        if audit:
            audit(designs, held, models, False, penalty_strength)
        fold_losses, bins = [], []
        for d, coef in zip(held, models):
            p = expit(d.x @ coef)
            fold_losses.append(d.row_weights @ ((p - d.y) ** 2))
            which = np.minimum(9, np.floor(10 * p).astype(int))
            model_bins = []
            for k in range(10):
                cell = which == k
                w = d.row_weights[cell]
                model_bins.append(np.array([np.count_nonzero(cell), w.sum(), w @ p[cell], w @ d.y[cell]]))
            bins.append(model_bins)
        rates.append(held[0].row_weights @ held[0].y)
        losses.append(fold_losses)
        calibration.append(bins)
    pooled_bins = np.sum(calibration, axis=0)
    reliability = []
    for model in pooled_bins:
        reliability.append([{"n": int(n), "weight": float(w) / 4,
                             "forecast": float(p / w) if w else None,
                             "observed": float(y / w) if w else None}
                            for n, w, p, y in model])
    base, full = np.array(losses).T
    return {"support": support, "status": "scored", "base_brier": mean(base), "history_brier": mean(full),
            "paired_brier": make_gain(base - full), "weighted_prevalence": mean(rates),
            "reliability": reliability}


def execute(path, audit=None, independent=None, broad_penalty_sensitivity=False):
    results, cases = {}, {}
    with ZipFile(path) as archive:
        verify(path, archive)
        corpus, vocabulary = metadata(archive)
        for shift in (0, -GAP, GAP):
            counts, ledger, predictions = Counter(), [], []
            rows = []
            for key, quartet, fold in corpus:
                dialogue = load_dialogue(archive, key, quartet, fold, shift)
                rows.extend(opportunities(dialogue, vocabulary, counts, ledger))
            if independent:
                independent(path, shift, corpus, vocabulary, rows, counts)
            if counts["reference_links"] != sum(counts[name] for name in
                    ("reference_timing", "reference_tie", "reference_coverage", "reference_duration", "positives")):
                raise AssertionError("Reference links were not fully accounted for")
            results[str(shift)] = {"counts": dict(counts),
                                   "primary": run_primary(rows, predictions, random.Random(20261226), audit),
                                   "broad": run_broad(rows, audit)}
            if broad_penalty_sensitivity:
                results[str(shift)]["broad_penalty_sensitivity"] = {
                    "penalty": SENSITIVITY_PENALTY,
                    **run_broad(rows, audit, SENSITIVITY_PENALTY),
                }
            cases[str(shift)] = {"miss_columns": ["dialogue", "B", "gold_A", "nearest_A", "proximity_A", "history_A"],
                                 "misses": predictions, "exclusions": ledger}
            if not predictions and results[str(shift)]["primary"]["status"] == "insufficient":
                cases[str(shift)]["unscored_primary"] = [
                    [r.dialogue, r.target.key, r.candidates[r.truth.index(1)].key, r.candidates[0].key]
                    for r in rows if len(r.truth) >= 2 and 1 in r.truth]
    return results, cases


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--broad-penalty-sensitivity", action="store_true",
                        help="Also refit the broad models with the post hoc L2 penalty of 0.00001.")
    return parser.parse_args()


def main():
    args = arguments()
    results, cases = execute(args.archive, broad_penalty_sensitivity=args.broad_penalty_sensitivity)
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
