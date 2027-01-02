"""Replay the registered AMI incumbent and broad calibration."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
MEETINGS = (
    "ES2008a ES2008b ES2009c ES2009d IS1000a IS1001a IS1001b IS1001c "
    "IS1003b IS1003d IS1006b IS1006d IS1008a IS1008b IS1008c IS1008d "
    "TS3005a TS3005b"
).split()
NS = "{http://nite.sourceforge.net/}"
HREF = re.compile(r"([^#]+)#id\(([^()]+)\)(?:\.\.id\(([^()]+)\))?")
SEED = 261226


@dataclass(frozen=True)
class Word:
    key: str
    start: int
    end: int


def millis(raw):
    try:
        time = Decimal(raw) * 1000
    except (InvalidOperation, TypeError):
        return None
    if not time.is_finite():
        return None
    if time != time.to_integral_value():
        raise ValueError("word time is not on the archive's millisecond grid")
    return int(time)


def interval(node):
    start = millis(node.get("starttime"))
    end = millis(node.get("endtime"))
    if start is not None and end is not None and 0 <= start < end:
        return Word(node.get(NS + "id", ""), start, end)
    return None


class Channel:
    def __init__(self, root):
        self.name_order = {}
        self.lexical = []
        self.gaps = []
        for node in root:
            key = node.get(NS + "id")
            if key:
                if key in self.name_order:
                    raise ValueError("duplicate word XML element")
                self.name_order[key] = len(self.lexical)
            word = interval(node) if node.tag in {"w", "gap"} else None
            if node.tag == "gap" and word:
                self.gaps.append(word)
            lexical = node.tag == "w" and node.get("punc") != "true"
            self.lexical.append((lexical, word))
        self.words = sorted(
            (word for lexical, word in self.lexical if lexical and word),
            key=lambda word: (word.start, word.end, word.key),
        )
        self.starts = [word.start for word in self.words]
        self.ends = sorted(word.end for word in self.words)
        self.prefix_end = []
        self.run_start = []
        self.return_onsets = []
        for word in self.words:
            latest = self.prefix_end[-1] if self.prefix_end else -math.inf
            if word.start - latest >= 200:
                self.return_onsets.append(word.start)
            ongoing = self.prefix_end and word.start - latest <= 200
            self.run_start.append(self.run_start[-1] if ongoing else word.start)
            self.prefix_end.append(max(latest, word.end))
        self.bad_bounds = []
        for index, (lexical, word) in enumerate(self.lexical):
            if lexical and word is None:
                lower = next(
                    (w.start for is_word, w in reversed(self.lexical[:index]) if is_word and w),
                    -math.inf,
                )
                upper = next(
                    (w.end for is_word, w in self.lexical[index + 1:] if is_word and w),
                    math.inf,
                )
                self.bad_bounds.append((min(lower, upper), max(lower, upper)))

    def touching(self, t):
        index = bisect_right(self.starts, t) - 1
        matches = []
        while index >= 0 and self.prefix_end[index] >= t:
            if self.words[index].end >= t:
                matches.append(index)
            index -= 1
        return matches

    def crosses(self, t):
        return [i for i in self.touching(t) if self.words[i].start < t < self.words[i].end]

    def history_count(self, t):
        return bisect_left(self.starts, t) - bisect_right(self.starts, t - 10000)


def cue_times(node, channel, wordfile):
    children = []
    for ref in node.findall(NS + "child"):
        match = HREF.fullmatch(ref.get("href", ""))
        if not match or match[1] != wordfile:
            return "unresolved_child", None
        first = channel.name_order.get(match[2])
        last = channel.name_order.get(match[3] or match[2])
        if first is None or last is None or last < first:
            return "unresolved_child", None
        children.extend(word for lexical, word in channel.lexical[first:last + 1] if lexical)
    if not children:
        return "no_lexical_child", None
    if any(word is None for word in children):
        return "invalid_child_timing", None
    start = min(word.start for word in children)
    end = max(word.end for word in children)
    kinds = [pointer.get("href") for pointer in node.findall(NS + "pointer")
             if pointer.get("role") == "da-aspect"]
    return None, (start, end, kinds[0] if len(kinds) == 1 else "(unknown)")


def incumbent(channels, sender, start, decision):
    crossing = [(ch, i) for ch, stream in channels.items() if ch != sender
                for i in stream.crosses(start)]
    if len(crossing) != 1:
        return "no_incumbent" if not crossing else "ambiguous_incumbent", None
    name, index = crossing[0]
    if any(stream.touching(start) for ch, stream in channels.items() if ch not in {sender, name}):
        return "ambiguous_incumbent", None
    channel = channels[name]
    anchor = channel.words[index]
    if anchor.start > start - 50 or anchor.end < start + 50:
        return "incumbent_near_onset", None
    end = anchor.end
    for j in range(index + 1, bisect_right(channel.starts, decision)):
        word = channel.words[j]
        if word.start > end + 200:
            return "incumbent_reentered_by_decision", None
        end = max(end, word.end)
    if end > decision - 200:
        return "incumbent_not_paused", None
    return None, (name, anchor.key)


def candidate_row(channels, candidate, start, t, primary):
    stream = channels[candidate]
    start_crossings = stream.crosses(start)
    end_crossings = stream.crosses(t)
    prior_end_index = bisect_right(stream.ends, t)
    age = t - stream.ends[prior_end_index - 1] if prior_end_index else 10000
    duration = (start - min(stream.run_start[i] for i in start_crossings)
                if start_crossings else 0)
    own = stream.history_count(t)
    other = sum(voice.history_count(t) for ch, voice in channels.items() if ch != candidate)
    starts = stream.starts if primary else stream.return_onsets
    lo = bisect_right(starts, t)
    hi = bisect_right(starts, t + 2000)
    lower = bisect_right(starts, t + 50) < bisect_left(starts, t + 1950)
    upper = bisect_left(starts, t - 50) < bisect_right(starts, t + 2050)
    values = [
        min(5000, t - start) / 5000,
        min(3600000, t) / 3600000,
        (0 if end_crossings else min(10000, age)) / 10000,
        min(40, own) / 40,
        min(40, other) / 40,
        bool(start_crossings),
        bool(end_crossings),
        min(10000, duration) / 10000,
    ]
    return {
        "channel": candidate,
        "features": values,
        "outcome": int(lo < hi),
        "first_mark_ms": starts[lo] if lo < hi else None,
        "bound": [int(lower), int(upper)],
        "near_edge": (bisect_left(starts, t - 50) < bisect_right(starts, t + 50)
                      or bisect_left(starts, t + 1950) < bisect_right(starts, t + 2050)),
        "history": "incumbent" if start_crossings else "recent" if own else "quiet",
    }


def reconstruct(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("AMI archive SHA-256 mismatch")
    panels = {"broad": [], "primary": []}
    audit = []
    names = set(MEETINGS)
    with ZipFile(path) as archive:
        entries = set(archive.namelist())
        resource = ET.fromstring(archive.read("corpusResources/meetings.xml"))
        roster = {
            m.get("observation"): sorted(s.get("nxt_agent").lower() for s in m if s.tag == "speaker")
            for m in resource if m.get("observation") in names
        }
        if set(roster) != names:
            raise ValueError("incomplete meeting roster")
        for meeting in MEETINGS:
            wordfiles = {ch: f"{meeting}.{ch.upper()}.words.xml" for ch in roster[meeting]}
            actfiles = {ch: f"dialogueActs/{meeting}.{ch.upper()}.dialog-act.xml"
                        for ch in roster[meeting]}
            channels = {ch: Channel(ET.fromstring(archive.read(f"words/{file}")))
                        for ch, file in wordfiles.items() if f"words/{file}" in entries}
            pending = []
            for sender, file in actfiles.items():
                if file not in entries:
                    raise ValueError(f"missing dialogue-act file for {meeting}.{sender}")
                acts = ET.fromstring(archive.read(file))
                for node in acts.findall("dact"):
                    key = node.get(NS + "id")
                    addr = node.get("addressee", "").strip().lower()
                    record = {"meeting": meeting, "cue": key, "sender": sender}
                    audit.append(record)
                    if not addr:
                        record["coverage"] = "missing_address"
                        continue
                    if addr not in roster[meeting] or addr == sender:
                        record["coverage"] = "other_address"
                        continue
                    if len(channels) < 3 or set(channels) != set(roster[meeting]):
                        record["coverage"] = "incomplete_channels"
                        continue
                    reason, timing = cue_times(node, channels[sender], wordfiles[sender])
                    if reason:
                        record["coverage"] = reason
                        continue
                    start, t, kind = timing
                    low, high = start - 10000, t + 2000
                    if any(not stream.words or stream.starts[0] >= low or stream.ends[-1] <= high
                           for stream in channels.values()):
                        record["coverage"] = "channel_edges"
                        continue
                    if any(left <= high and right >= low for stream in channels.values()
                           for left, right in stream.bad_bounds):
                        record["coverage"] = "invalid_word_timing"
                        continue
                    gaps = any(left.start <= high and left.end >= low for stream in channels.values()
                               for left in stream.gaps)
                    record["coverage"] = "broad"
                    info = {**record, "team": meeting[:-1], "target": addr, "type": kind,
                            "start_ms": start, "decision_ms": t, "gap_mark": gaps}
                    rows = [candidate_row(channels, name, start, t, False)
                            for name in channels if name != sender]
                    panels["broad"].append({**info, "rows": rows})
                    reason, candidate = incumbent(channels, sender, start, t)
                    record["primary"] = reason if reason else "pending"
                    if candidate:
                        name, anchor = candidate
                        row = candidate_row(channels, name, start, t, True)
                        pending.append(({**info, "anchor": anchor, "rows": [row]}, record))
            used = set()
            for cue, record in sorted(pending, key=lambda item: (
                item[0]["decision_ms"], item[0]["start_ms"], item[0]["cue"]
            )):
                duplicate = cue["anchor"] in used
                record["primary"] = "duplicate_anchor" if duplicate else "primary"
                if not duplicate:
                    used.add(cue["anchor"])
                    panels["primary"].append(cue)
    return panels, audit


def cue_stratum(cue, primary):
    common = (cue["meeting"], cue["sender"], cue["type"])
    return common + (cue["rows"][0]["channel"],) if primary else common + (
        tuple(row["channel"] for row in cue["rows"]),
    )


def assignments(items):
    left = len(items)
    count = 1
    for size in Counter(items).values():
        count *= math.comb(left, size)
        left -= size
    return count


def unrank(items, rank):
    counts = Counter(items)
    keys = sorted(counts)
    length = len(items)
    possible = assignments(items)
    result = []
    while length:
        for key in keys:
            block = possible * counts[key] // length
            if rank < block:
                result.append(key)
                counts[key] -= 1
                length -= 1
                possible = block
                break
            rank -= block
    return result


def rank(items):
    counts = Counter(items)
    keys = sorted(counts)
    possible = assignments(items)
    length = len(items)
    result = 0
    for key in items:
        result += sum(possible * counts[k] // length for k in keys if k < key)
        possible = possible * counts[key] // length
        length -= 1
        counts[key] -= 1
    return result


class Panel:
    def __init__(self, cues, primary):
        self.cues = cues
        self.primary = primary
        self.row_cue = np.repeat(np.arange(len(cues)), [len(cue["rows"]) for cue in cues])
        self.teams = np.array([cue["team"] for cue in cues])
        self.groups = sorted(set(self.teams))
        self.row_team = self.teams[self.row_cue]
        self.rows = [row for cue in cues for row in cue["rows"]]
        self.y = np.array([row["outcome"] for row in self.rows], dtype=float)
        self.channels = np.array([row["channel"] for row in self.rows])
        self.types = np.array([cue["type"] for cue in cues])[self.row_cue]
        self.continuous = np.array([[1, *row["features"]] for row in self.rows])
        self.target = [int(cue["target"] == cue["rows"][0]["channel"]) if primary
                       else cue["target"] for cue in cues]
        self.row_weights = 1 / np.bincount(self.row_cue)[self.row_cue] if self.rows else np.array([])
        strata = defaultdict(list)
        for index, cue in enumerate(cues):
            strata[cue_stratum(cue, primary)].append(index)
        self.blocks = []
        for indexes in strata.values():
            labels = [self.target[i] for i in indexes]
            n = assignments(labels)
            if n > 1:
                self.blocks.append((indexes, labels, n))
        self.mixed = np.zeros(len(cues), dtype=bool)
        for indexes, _, _ in self.blocks:
            self.mixed[indexes] = True
        self.variants = math.prod(n for _, _, n in self.blocks)
        self.folds = self.prepare_folds(self.groups) if len(self.groups) >= 2 else []

    def prepare_folds(self, groups):
        folds = []
        for team in groups:
            train = np.isin(self.row_team, [group for group in groups if group != team])
            test = self.row_team == team
            types = np.unique(self.types[train])
            onehot = self.types[:, None] == types
            x = np.column_stack((self.continuous, onehot))
            weights = self.row_weights[train].copy()
            for train_team in groups:
                if train_team != team:
                    same_team = self.row_team[train] == train_team
                    weights[same_team] /= weights[same_team].sum() * (len(groups) - 1)
            folds.append((train, test, x[train], x[test], weights))
        return folds

    def address(self, targets):
        labels = np.asarray(targets)[self.row_cue]
        return labels if self.primary else (self.channels == labels).astype(float)

    def predict(self, folds, targets=None):
        predicted = np.full(len(self.rows), np.nan)
        address = self.address(targets) if targets is not None else None
        for train, test, x_train, x_test, weights in folds:
            if address is not None:
                x_train = np.column_stack((x_train, address[train]))
                x_test = np.column_stack((x_test, address[test]))
            y = self.y[train]

            def objective(beta):
                eta = x_train @ beta
                loss = weights @ (np.logaddexp(0, eta) - y * eta)
                penalty = 0.005 * np.dot(beta[1:], beta[1:])
                gradient = x_train.T @ (weights * (expit(eta) - y))
                gradient[1:] += 0.01 * beta[1:]
                return loss + penalty, gradient

            if not np.any(y != y[0]):
                predicted[test] = y[0]
                continue
            fit = minimize(objective, np.zeros(x_train.shape[1]), jac=True, method="L-BFGS-B",
                           options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 500})
            beta = fit.x
            for _ in range(5):
                loss, gradient = objective(beta)
                if np.max(np.abs(gradient)) <= 1e-9:
                    break
                p = expit(x_train @ beta)
                curvature = weights * p * (1 - p)
                hessian = x_train.T @ (curvature[:, None] * x_train)
                hessian[1:, 1:] += np.eye(len(beta) - 1) * 0.01
                step = np.linalg.solve(hessian, gradient)
                updated = beta - step
                if objective(updated)[0] > loss + 1e-14:
                    raise RuntimeError(f"ridge refinement increased loss: {fit.message}")
                beta = updated
            else:
                raise RuntimeError(f"ridge optimizer failed: {fit.message}")
            predicted[test] = expit(x_test @ beta)
        return predicted

    def weighted(self, values, cue_mask=None):
        mask = np.isfinite(values)
        if cue_mask is not None:
            mask &= cue_mask[self.row_cue]
        return {team: float(np.average(values[chosen], weights=self.row_weights[chosen]))
                for team in self.groups if (chosen := mask & (self.row_team == team)).any()}

    def permuted(self):
        observed = 0
        base = 1
        for _, labels, n in self.blocks:
            observed += base * rank(labels)
            base *= n
        if self.variants - 1 <= 999:
            numbers = (i for i in range(self.variants) if i != observed)
        else:
            rng = random.Random(SEED)
            seen = {observed}
            chosen = []
            while len(chosen) < 999:
                number = rng.randrange(self.variants)
                if number not in seen:
                    seen.add(number)
                    chosen.append(number)
            numbers = iter(chosen)
        for number in numbers:
            labels = self.target.copy()
            for indexes, block, n in self.blocks:
                number, offset = divmod(number, n)
                for index, label in zip(indexes, unrank(block, offset), strict=True):
                    labels[index] = label
            yield labels

    def evaluate(self):
        mixed_teams = len(set(self.teams[self.mixed]))
        support = {team: Counter(self.target[i] for i, value in enumerate(self.teams) if value == team)
                   for team in self.groups}
        both = sum(min(count.get(0, 0), count.get(1, 0)) >= 3 for count in support.values())
        enough = (len(self.cues) >= 80 and both >= 5 and self.mixed.sum() >= 24
                  and mixed_teams >= 4 and self.variants - 1 >= 199 if self.primary
                  else len(self.cues) >= 300 and len(self.groups) >= 6)
        summary = {
            "cues": len(self.cues), "rows": len(self.rows), "teams": len(self.groups),
            "team_support": {team: (sum(count.values()), count.get(1, 0)) if self.primary
                             else sum(count.values()) for team, count in support.items()},
            "teams_with_three_per_address_status": both if self.primary else None,
            "mixed_cues": int(self.mixed.sum()), "mixed_teams": mixed_teams,
            "assignment_count": str(self.variants), "coverage_met": bool(enough),
            "gap_mark_cues": sum(cue["gap_mark"] for cue in self.cues),
        }
        if not self.folds or (self.primary and not enough):
            return summary
        base = self.predict(self.folds)
        added = self.predict(self.folds, self.target)
        errors = (base - self.y) ** 2
        extra = (added - self.y) ** 2
        delta = errors - extra
        average = lambda values, mask=None: float(np.mean(list(self.weighted(values, mask).values())))
        per_team = {}
        for team in self.groups:
            team_mask = self.row_team == team
            per_team[team] = [float(np.average(arr[team_mask], weights=self.row_weights[team_mask]))
                              for arr in (errors, extra)]
        summary.update(base=average(errors), added=average(extra), gain=average(delta),
                       team_losses=per_team)
        if not self.primary:
            summary["history"] = {}
            for tag in ("incumbent", "recent", "quiet"):
                matches = np.array([row["history"] == tag for row in self.rows])
                d = np.where(matches, delta, np.nan)
                summary["history"][tag] = {
                    "rows": int(matches.sum()), "gain": average(d) if matches.any() else None,
                    "addressed_rows": int(sum(self.address(self.target)[matches])),
                    "entries": int(sum(self.y[matches])),
                }
        omit = {}
        if len(self.groups) >= 3:
            for team in self.groups:
                folds = self.prepare_folds([other for other in self.groups if other != team])
                baseline = self.predict(folds)
                candidate = self.predict(folds, self.target)
                omit[team] = average((baseline - self.y) ** 2 - (candidate - self.y) ** 2)
        summary["omit_gains"] = omit
        if enough and self.variants - 1 >= 199:
            observed = average(delta, self.mixed)
            hits = count = 0
            for labels in self.permuted():
                point = self.predict(self.folds, labels)
                value = average(errors - (point - self.y) ** 2, self.mixed)
                count += 1
                hits += value >= observed - 1e-12
            summary.update(permutation_draws=count, permutation_hits=hits,
                           mixed_gain=observed, p=(hits + 1) / (count + 1))
        if self.primary:
            summary["rule_passed"] = (summary["gain"] >= 0.005 and min(omit.values()) > 0
                                      and summary.get("p", 1) <= 0.05)
        for row, baseline, enhanced in zip(self.rows, base, added, strict=True):
            row["baseline"] = float(baseline)
            row["added"] = float(enhanced)
            row["miss"] = bool((enhanced >= 0.5) != row["outcome"])
        return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", type=Path, help="write private event and miss list")
    args = parser.parse_args()
    panels, audit = reconstruct(args.archive)
    summary = {name: Panel(cues, name == "primary").evaluate() for name, cues in panels.items()}
    summary["exclusions"] = {}
    for team in sorted({row["meeting"][:-1] for row in audit}):
        local = [row for row in audit if row["meeting"][:-1] == team]
        summary["exclusions"][team] = {
            "coverage": dict(Counter(row["coverage"] for row in local)),
            "primary": dict(Counter(row["primary"] for row in local if "primary" in row)),
        }
    summary["primary"]["outcomes_descriptive"] = {}
    for addressed in (False, True):
        rows = [cue["rows"][0] for cue in panels["primary"]
                if (cue["target"] == cue["rows"][0]["channel"]) == addressed]
        summary["primary"]["outcomes_descriptive"][str(addressed)] = {
            "rows": len(rows), "returns": sum(row["outcome"] for row in rows),
            "near_edge": sum(row["near_edge"] for row in rows),
            "returns_bounds": [sum(row["bound"][i] for row in rows) for i in (0, 1)],
        }
    if args.cases:
        args.cases.write_text(json.dumps({"sha256": DIGEST, "summary": summary,
                                         "panels": panels, "audit": audit},
                                        ensure_ascii=False, allow_nan=False, separators=(",", ":"))
                              + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
