"""Independently check AMI XML selection and the fitted comparisons."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
from pathlib import Path
import random
from xml.dom import minidom
from zipfile import ZipFile

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.special import expit

DIGEST = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
SESSIONS = {"ES2008": "ab", "ES2009": "cd", "IS1000": "a", "IS1001": "abc",
            "IS1003": "bd", "IS1006": "bd", "IS1008": "abcd", "TS3005": "ab"}


def element_children(node):
    return [child for child in node.childNodes if child.nodeType == child.ELEMENT_NODE]


def start_end(node):
    try:
        first = Decimal(node.getAttribute("starttime"))
        last = Decimal(node.getAttribute("endtime"))
    except InvalidOperation:
        return None
    return (int(first * 1000), int(last * 1000)) if (
        first.is_finite() and last.is_finite() and 0 <= first < last
    ) else None


def source_panel(archive_path):
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("AMI SHA-256 differs")
    broad, narrow = [], []
    with ZipFile(archive_path) as archive:
        roster = {node.getAttribute("observation"): sorted(
            party.getAttribute("nxt_agent").lower()
            for party in element_children(node) if party.tagName == "speaker"
        ) for node in element_children(minidom.parseString(
            archive.read("corpusResources/meetings.xml")
        ).documentElement)}
        for group, letters in SESSIONS.items():
            for letter in letters:
                meeting = group + letter
                words, invalid = {}, {}
                lexical, offsets, entries = {}, {}, {}
                paths = {ch: f"{meeting}.{ch.upper()}.words.xml" for ch in roster[meeting]}
                for channel, path in paths.items():
                    elements = element_children(minidom.parseString(archive.read(
                        f"words/{path}"
                    )).documentElement)
                    ids = [node.getAttribute("nite:id") for node in elements]
                    offsets[channel] = {key: i for i, key in enumerate(ids) if key}
                    lexical[channel] = {
                        i: start_end(node) for i, node in enumerate(elements)
                        if node.tagName == "w" and node.getAttribute("punc") != "true"
                    }
                    ordered = lexical[channel]
                    words[channel] = sorted((*v, ids[i]) for i, v in ordered.items() if v)
                    invalid[channel] = []
                    valid_order = [(i, pair) for i, pair in ordered.items() if pair]
                    for i, pair in ordered.items():
                        if pair is None:
                            lo = max((j for j, _ in valid_order if j < i), default=None)
                            hi = min((j for j, _ in valid_order if j > i), default=None)
                            a = ordered[lo][0] if lo is not None else -math.inf
                            b = ordered[hi][1] if hi is not None else math.inf
                            invalid[channel].append(sorted((a, b)))
                    ends = -math.inf
                    entries[channel] = []
                    for left, right, _ in words[channel]:
                        if left - ends >= 200:
                            entries[channel].append(left)
                        ends = max(ends, right)
                pending = []
                for b in roster[meeting]:
                    acts = minidom.parseString(archive.read(
                        f"dialogueActs/{meeting}.{b.upper()}.dialog-act.xml"
                    )).documentElement
                    for act in element_children(acts):
                        if act.tagName != "dact":
                            continue
                        target = act.getAttribute("addressee").strip().lower()
                        candidates = [ch for ch in roster[meeting] if ch != b]
                        if target not in candidates:
                            continue
                        word_times = []
                        aspect = []
                        for child in element_children(act):
                            href = child.getAttribute("href")
                            if child.localName == "child":
                                path, refs = href.split("#", 1)
                                if path != paths[b]:
                                    break
                                boundaries = refs.replace("id(", "").replace(")", "").split("..")
                                if any(key not in offsets[b] for key in boundaries):
                                    break
                                first, last = (offsets[b][boundaries[i]] for i in (0, -1))
                                if last < first:
                                    break
                                word_times.extend(lexical[b][i] for i in range(first, last + 1)
                                                  if i in lexical[b])
                            elif child.getAttribute("role") == "da-aspect":
                                aspect.append(href)
                        else:
                            if not word_times or None in word_times:
                                continue
                            s = min(left for left, _ in word_times)
                            t = max(right for _, right in word_times)
                            if len(words) < 3 or any(
                                not stream or min(x[0] for x in stream) >= s - 10000
                                or max(x[1] for x in stream) <= t + 2000
                                or any(left <= t + 2000 and right >= s - 10000
                                       for left, right in invalid[ch])
                                for ch, stream in words.items()
                            ):
                                continue
                            cue = (meeting, act.getAttribute("nite:id"), b, target, s, t,
                                   aspect[0] if len(aspect) == 1 else "(unknown)")

                            def feature_row(ch, outcome):
                                local = words[ch]
                                crossing = [(left, right) for left, right, _ in local
                                            if left < s < right]
                                ongoing = any(left < t < right for left, right, _ in local)
                                onset = None
                                running_end = -math.inf
                                for left, right, _ in local:
                                    if left >= s:
                                        break
                                    if left - running_end > 200:
                                        onset = left
                                    running_end = max(right, running_end)
                                past_ends = [right for _, right, _ in local if right <= t]
                                age = 0 if ongoing else t - max(past_ends, default=t - 10000)
                                own = sum(t - 10000 < left < t for left, _, _ in local)
                                other = sum(t - 10000 < left < t for name, stream in words.items()
                                            if name != ch for left, _, _ in stream)
                                duration = s - onset if crossing else 0
                                return ch, int(outcome), (
                                    min(t-s, 5000)/5000, min(t, 3600000)/3600000,
                                    min(age, 10000)/10000, min(own, 40)/40, min(other, 40)/40,
                                    bool(crossing), ongoing, min(duration, 10000)/10000,
                                )

                            broad.append((cue, tuple(feature_row(
                                ch, any(t < left <= t + 2000 for left in entries[ch])
                            ) for ch in candidates)))
                            active = [(ch, i) for ch in candidates
                                      for i, (left, right, _) in enumerate(words[ch])
                                      if left < s < right]
                            if len(active) != 1:
                                continue
                            a, index = active[0]
                            if any(left <= s <= right for ch in candidates if ch != a
                                   for left, right, _ in words[ch]):
                                continue
                            left, right, anchor = words[a][index]
                            if left > s - 50 or right < s + 50:
                                continue
                            for left, stop, _ in words[a][index + 1:]:
                                if left > t:
                                    break
                                if left > right + 200:
                                    right = t
                                    break
                                right = max(right, stop)
                            if right <= t - 200:
                                event = any(t < left <= t + 2000 for left, _, _ in words[a])
                                pending.append((anchor, cue, (feature_row(a, event),)))
                taken = set()
                for anchor, cue, rows in sorted(pending, key=lambda x: (x[1][5], x[1][4], x[1][1])):
                    if anchor not in taken:
                        taken.add(anchor)
                        narrow.append((cue, rows))
    return {"broad": broad, "primary": narrow}


def assignment_count(labels):
    total = math.factorial(len(labels))
    for n in Counter(labels).values():
        total //= math.factorial(n)
    return total


def permutation_indices(panel, primary):
    groups = defaultdict(list)
    labels = []
    for i, (cue, rows) in enumerate(panel):
        meeting, _, sender, target, _, _, aspect = cue
        groups[(meeting, sender, aspect, tuple(row[0] for row in rows))].append(i)
        labels.append(target == rows[0][0] if primary else target)
    blocks = [(idx, [labels[i] for i in idx]) for idx in groups.values()
              if len({labels[i] for i in idx}) > 1]
    return labels, blocks


def order_code(sequence):
    counts = Counter(sequence)
    remaining = len(sequence)
    choices = assignment_count(sequence)
    position = 0
    for item in sequence:
        smaller = sum(count for key, count in counts.items() if key < item)
        position += choices * smaller // remaining
        choices = choices * counts[item] // remaining
        counts[item] -= 1
        remaining -= 1
    return position


def sequence_for(labels, position):
    sequence = []
    counts = Counter(labels)
    options = assignment_count(labels)
    for remaining in range(len(labels), 0, -1):
        for item in sorted(counts):
            size = options * counts[item] // remaining
            if position < size:
                counts[item] -= 1
                options = size
                sequence.append(item)
                break
            position -= size
    return sequence


def variants(labels, blocks):
    full = 1
    identity = 0
    for _, block in blocks:
        identity += full * order_code(block)
        full *= assignment_count(block)
    if full <= 1000:
        ranks = [k for k in range(full) if k != identity]
    else:
        rng = random.Random(261226)
        seen = {identity}
        ranks = []
        while len(ranks) < 999:
            k = rng.randrange(full)
            if k not in seen:
                ranks.append(k)
                seen.add(k)
    for k in ranks:
        answer = list(labels)
        for indexes, block in blocks:
            k, remainder = divmod(k, assignment_count(block))
            for i, label in zip(indexes, sequence_for(block, remainder), strict=True):
                answer[i] = label
        yield answer


def newton(x, y, w):
    b = np.zeros(x.shape[1])
    if min(y) == max(y):
        return None
    penalize = np.diag([0.] + [0.01] * (len(b) - 1))

    def objective(betas):
        eta = x @ betas
        return float(w @ (np.logaddexp(0, eta) - y * eta) + betas @ penalize @ betas / 2)

    for _ in range(80):
        p = expit(x @ b)
        gradient = x.T @ (w * (p - y)) + penalize @ b
        if np.max(np.abs(gradient)) < 1e-9:
            return b
        hessian = x.T @ (x * (w * p * (1 - p))[:, None]) + penalize
        step = np.linalg.solve(hessian, gradient)
        initial = objective(b)
        for divisor in (1, 2, 4, 8, 16, 32, 64, 128):
            candidate = b - step / divisor
            if objective(candidate) <= initial + 1e-15:
                b = candidate
                break
        else:
            raise RuntimeError("independent fit could not decrease loss")
    raise RuntimeError("independent Newton fit did not converge")


class Comparison:
    def __init__(self, panel):
        self.teams = [cue[0][:-1] for cue, _ in panel]
        self.groups = sorted(set(self.teams))
        self.cue_numbers = np.array([i for i, (_, rows) in enumerate(panel) for _ in rows])
        self.row_teams = np.asarray(self.teams)[self.cue_numbers]
        self.channels = np.array([r[0] for _, rows in panel for r in rows])
        self.y = np.array([r[1] for _, rows in panel for r in rows])
        self.x = np.array([[1, *r[2]] for _, rows in panel for r in rows])
        self.types = np.array([cue[6] for cue, _ in panel])[self.cue_numbers]
        self.weights = np.array([1/len(rows) for _, rows in panel for _ in rows])
        self.fold_parts = self.folds(self.groups)

    def folds(self, groups):
        result = []
        for held in groups:
            test = self.row_teams == held
            train = np.isin(self.row_teams, [x for x in groups if x != held])
            types = sorted(set(self.types[train]))
            x = np.column_stack((self.x, self.types[:, None] == types))
            w = self.weights[train].copy()
            for team in groups:
                if team != held:
                    mask = self.row_teams[train] == team
                    w[mask] = w[mask] / sum(w[mask]) / (len(groups) - 1)
            result.append((train, test, x[train], x[test], w))
        return result

    def forecast(self, labels=None, primary=False, omit=None):
        folds = self.fold_parts if omit is None else self.folds([g for g in self.groups if g != omit])
        p = np.full(len(self.y), np.nan)
        address = None if labels is None else np.asarray(labels)[self.cue_numbers]
        if address is not None and not primary:
            address = self.channels == address
        for train, test, x_train, x_test, w in folds:
            if address is not None:
                x_train = np.column_stack((x_train, address[train]))
                x_test = np.column_stack((x_test, address[test]))
            b = newton(x_train, self.y[train], w)
            p[test] = self.y[train][0] if b is None else expit(x_test @ b)
        return p

    def mean(self, values, subset=None):
        local = []
        for team in self.groups:
            mask = (self.row_teams == team) & np.isfinite(values)
            if subset is not None:
                mask &= np.isin(self.cue_numbers, subset)
            if any(mask):
                local.append(float(np.average(values[mask], weights=self.weights[mask])))
        return math.fsum(local) / len(local)


def check_panel(panel, primary, supplied):
    labels, blocks = permutation_indices(panel, primary)
    mixed = [i for idx, _ in blocks for i in idx]
    mixed_teams = len({panel[i][0][0][:-1] for i in mixed})
    n_assign = math.prod(assignment_count(seq) for _, seq in blocks)
    teams = {cue[0][:-1] for cue, _ in panel}
    count_both = sum(
        min(Counter(labels[i] for i, (cue, _) in enumerate(panel)
                    if cue[0][:-1] == team)[k] for k in (False, True)) >= 3
        for team in teams
    ) if primary else None
    supported = (len(panel) >= 80 and count_both >= 5 and len(mixed) >= 24
                 and mixed_teams >= 4 and n_assign >= 200 if primary
                 else len(panel) >= 300 and len(teams) >= 6)
    observed = {"cues": len(panel), "rows": sum(len(r) for _, r in panel),
                "teams": len(teams), "mixed_cues": len(mixed), "mixed_teams": mixed_teams,
                "assignment_count": str(n_assign), "coverage_met": supported,
                "teams_with_three_per_address_status": count_both}
    if primary:
        observed["return_counts"] = [
            [sum(l == label and rows[0][1] for l, (_, rows) in zip(labels, panel, strict=True)),
             labels.count(label)] for label in (False, True)
        ]
    if len(teams) >= 2 and (not primary or supported):
        fit = Comparison(panel)
        base = fit.forecast()
        added = fit.forecast(labels, primary)
        before = (base - fit.y) ** 2
        after = (added - fit.y) ** 2
        observed.update(base=fit.mean(before), added=fit.mean(after), gain=fit.mean(before - after))
        if len(teams) >= 3:
            observed["omit_gains"] = {}
            for team in sorted(teams):
                first = fit.forecast(omit=team)
                second = fit.forecast(labels, primary, omit=team)
                observed["omit_gains"][team] = fit.mean((first - fit.y)**2 - (second - fit.y)**2)
        if supported and n_assign >= 200:
            reference = fit.mean(before - after, mixed)
            hits = draws = 0
            for shuffled in variants(labels, blocks):
                predicted = fit.forecast(shuffled, primary)
                hits += fit.mean(before - (predicted - fit.y)**2, mixed) >= reference - 1e-12
                draws += 1
            observed.update(permutation_hits=hits, permutation_draws=draws,
                            mixed_gain=reference, p=(hits+1)/(draws+1))
        if supplied:
            saved_rows = [row for cue in supplied["panel"] for row in cue["rows"]]
            for row, b, a in zip(saved_rows, base, added, strict=True):
                if max(abs(row["baseline"] - b), abs(row["added"] - a)) > 1e-6:
                    raise ValueError("independent row probabilities differ")
                if row["miss"] != ((row["added"] >= 0.5) != row["outcome"]):
                    raise ValueError("private miss flag differs")
    if supplied:
        recorded = supplied["summary"]
        for key, value in observed.items():
            if key == "return_counts":
                same = value == [[recorded["outcomes_descriptive"][label][x]
                                  for x in ("returns", "rows")] for label in ("False", "True")]
            elif key == "omit_gains":
                same = value.keys() == recorded[key].keys() and all(
                    abs(score - recorded[key][team]) < 1e-6 for team, score in value.items()
                )
            elif isinstance(value, float):
                same = abs(value - recorded[key]) < 1e-6
            else:
                same = value == recorded[key]
            if not same:
                raise ValueError(f"independent aggregate differs for {key}")
    return observed


def verify_rows(source, case):
    def saved(item):
        cue = tuple(item[key] for key in ("meeting", "cue", "sender", "target", "start_ms",
                                         "decision_ms", "type"))
        rows = tuple((r["channel"], r["outcome"], tuple(r["features"])) for r in item["rows"])
        return cue, rows
    if source != [saved(item) for item in case]:
        raise ValueError("private event IDs, features or outcomes differ from reconstruction")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", type=Path, help="compare existing private event and miss list")
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
    if cases and cases["sha256"] != DIGEST:
        raise ValueError("private case sheet identified a different source")
    panels = source_panel(args.archive)
    result = {}
    for name, panel in panels.items():
        supplied = None
        if cases:
            verify_rows(panel, cases["panels"][name])
            supplied = {"panel": cases["panels"][name], "summary": cases["summary"][name]}
        result[name] = check_panel(panel, name == "primary", supplied)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
