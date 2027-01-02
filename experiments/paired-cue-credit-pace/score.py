"""Recompute the fixed recorder-switch audit from the pinned tables."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SOURCE_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINK_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DATES = {"sw119": "2014-04-29", "sw090": "2015-03-31", "sw091": "2015-04-01"}
WEAR = {"sw119a": (697, 33363), "sw119b": (0, 31572),
        "sw090a": (0, 36851), "sw090b": (0, 32423),
        "sw091a": (0, 31504), "sw091b": (5373, 29500)}
MODELS = ("repeat", "B/B", "B/other", "other/B", "other/other", "all/B", "all/other")
TOL = 1e-9


def checked_csv(path, expected, normalize=False):
    data = path.read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))


def number(text):
    try:
        value = Decimal(text)
        return value if value.is_finite() else None
    except (TypeError, InvalidOperation):
        return None


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    rec: str
    start: Decimal
    end: Decimal
    role: Decimal
    pace: float | None
    valid: bool


def load(source):
    plan = (HERE / "plan.md").read_text(encoding="utf-8")
    faults = set(map(int, plan.split("Locators: ", 1)[1].split(".", 1)[0].split(", ")))
    rows = defaultdict(list)
    for line, item in enumerate(checked_csv(source, SOURCE_SHA), 2):
        tag = item["Tag"]
        if tag not in WEAR:
            continue
        start = number(item["TsTo"])
        if start is None:
            raise ValueError(f"No sortable start at line {line}")
        count = number(item["nClicks"])
        if count is None or count != int(count) or count < 1:
            raise ValueError(f"No declared click count at line {line}")
        gaps = []
        for index in range(1, min(int(count), 41)):
            gap = number(item[f"ICI{index}"])
            if gap is None or gap <= 0:
                break
            gaps.append(gap)
        end = start + sum(gaps)
        role = number(item["Focal"])
        valid = (line not in faults and role in (0, 1) and 3 <= count <= 41
                 and len(gaps) == count - 1 and min(gaps) >= Decimal(".015")
                 and WEAR[tag][0] <= start <= end < WEAR[tag][1])
        pace = math.log(float((gaps[0] + gaps[1]) / 2)) if valid else None
        rows[tag].append(Row(line, tag, item["REC"].strip(), start, end, role, pace, valid))
    for listing in rows.values():
        listing.sort(key=lambda row: (row.start, row.line))

    links = defaultdict(list)
    file = HERE.parents[1] / "tools" / "coda-pairs.csv"
    for item in checked_csv(file, LINK_SHA, normalize=True):
        a, b = item["tag"], item["other_tag"]
        if item["table"] != "S19A" or a not in WEAR or b not in WEAR or a[:-1] != b[:-1]:
            continue
        left, right = int(item["line"]), int(item["other_line"])
        good = item["part"] == "0" and not item["click_twice"].strip()
        links[left].append((right, good))
        links[right].append((left, good))
    peers = {}
    for left, matches in links.items():
        if len(matches) == 1:
            right, good = matches[0]
            if good and links[right] == [(left, True)]:
                peers[left] = right
    return rows, peers


def predictions(prior, cue, wearer):
    """Use the prior and cue views only."""
    own = mean(row.pace for row in prior)
    first, second = cue[wearer], cue[1 - wearer]
    nudges = mean((own, first.pace)), mean((own, second.pace))
    votes = (first.role == 0, second.role == 1)
    values = (own, *(value if vote else own for vote in votes for value in nudges), *nudges)
    return values, votes


def crosses_skip(tag, start, end):
    return tag == "sw091a" and start <= 6450 and end >= 6420


def opportunities(rows, peers, margin, trace=None):
    cases = {}
    counts = {}
    for stem in DATES:
        measures = counts[stem] = Counter()
        a, b = (rows[stem + letter] for letter in "ab")
        positions = {row.line: index for index, row in enumerate(b)}
        unique = [Counter(row.start for row in listing) for listing in (a, b)]
        for i, (prior, cue) in enumerate(zip(a, a[1:])):
            j = positions.get(peers.get(prior.line))
            if j is None or j + 1 >= len(b) or peers.get(cue.line) != b[j + 1].line:
                continue
            measures["paired prefixes"] += 1
            prefixes = (a[i:i + 2], b[j:j + 2])
            if any(not first.valid or not second.valid or not first.rec or first.rec != second.rec
                   or unique[side][first.start] != 1 or unique[side][second.start] != 1
                   or second.start - first.end < margin
                   or crosses_skip(first.tag, first.start, second.end + margin)
                   or second.end + margin >= WEAR[second.tag][1]
                   or any(row.end >= first.start - margin for row in listing[:pos])
                   for side, ((first, second), listing, pos) in
                   enumerate(zip(prefixes, (a, b), (i, j)))):
                measures["prefix screen"] += 1
                continue
            prior_pair, cue_pair = zip(*prefixes)
            if prior_pair[0].role == prior_pair[1].role:
                measures["prior credit"] += 1
                continue
            wearer = int(prior_pair[1].role)
            values, votes = predictions(prior_pair, cue_pair, wearer)
            if trace is not None:
                trace[stem, prior_pair[0].line, cue_pair[0].line, prior_pair[1].line, cue_pair[1].line] = values, votes
            measures["issued"] += 1
            measures["issued credit disagreement"] += votes[0] != votes[1]
            if i + 2 >= len(a) or j + 2 >= len(b) or peers.get(a[i + 2].line) != b[j + 2].line:
                measures["no paired successor"] += 1
                continue
            targets = a[i + 2], b[j + 2]
            if any(not target.valid or target.rec != second.rec or unique[side][target.start] != 1
                   or not margin <= target.start - second.end <= margin + 8
                   or crosses_skip(target.tag, first.start, target.end)
                   for side, ((first, second), target) in enumerate(zip(prefixes, targets))):
                measures["successor screen"] += 1
                continue
            if targets[wearer].role != 1 or targets[1 - wearer].role != 0:
                measures["successor credit"] += 1
                continue
            measures["scored"] += 1
            key = stem, tuple(row.line for pair in zip(prior_pair, cue_pair, targets) for row in pair)
            cases[key] = values, votes, (targets[wearer].pace, targets[1 - wearer].pace)
    return cases, counts


def summarize(cases, counts, outcome, margin):
    segments = [(DATES[stem], {stem}) for stem in DATES]
    segments += [("090+091", {"sw090", "sw091"}), ("all cases", set(DATES))]
    values_by_segment = {}
    print(f"margin={margin} outcome={outcome}")
    print("loss columns:", " ".join(MODELS))
    for name, stems in segments:
        subset = [case for (stem, _), case in cases.items() if stem in stems]
        screens = Counter()
        for stem in stems:
            screens.update(counts[stem])
        print(name, " ".join(f"{key}={value}" for key, value in sorted(screens.items())))
        if not subset:
            continue
        loss = []
        wins = Counter()
        disagreements = Counter()
        for values, votes, targets in subset:
            result = mean(targets) if outcome == "both" else targets[outcome]
            errors = tuple(abs(value - result) for value in values)
            loss.append(errors)
            disagreements["credit"] += votes[0] != votes[1]
            for label, left, right in (("credit/B", 1, 3), ("credit/other", 2, 4),
                                       ("pace/B", 1, 2), ("pace/other", 3, 4),
                                       ("both", 1, 4)):
                disagreements[label] += abs(values[left] - values[right]) > TOL
            for model, error in zip(MODELS[1:], errors[1:]):
                difference = errors[0] - error
                wins[(model, "W" if difference > TOL else "L" if difference < -TOL else "T")] += 1
        segment_means = [mean(errors) for errors in zip(*loss)]
        values_by_segment[name] = segment_means
        print(" MAE", " ".join(f"{value:.9f}" for value in segment_means))
        print(" repeat-minus", " ".join(f"{segment_means[0] - value:+.9f}" for value in segment_means[1:]))
        print(" differences", " ".join(f"{k}={v}/{len(subset)}" for k, v in disagreements.items()))
        print(" wins/ties/losses", " ".join(
            f"{model}={wins[model, 'W']}/{wins[model, 'T']}/{wins[model, 'L']}" for model in MODELS[1:]))
    groups = [values_by_segment[name] for name in ("2014-04-29", "090+091")
              if name in values_by_segment]
    if groups:
        print(" equal-group MAE", " ".join(f"{mean(column):.9f}" for column in zip(*groups)))
    if len(cases) < 10 or len(groups) < 2:
        print(" inconclusive coverage")
    elif all(loss[1] < min(loss[0], loss[5]) and loss[4] < min(loss[0], loss[6]) for loss in groups):
        print(" stable improvement on both views")
    else:
        print(" stable improvement criterion missed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--locators", type=Path, help="write case-level audit locally")
    args = parser.parse_args()
    rows, peers = load(args.source)
    cases, counts = opportunities(rows, peers, Decimal(".005"))
    for outcome in ("both", 0, 1):
        summarize(cases, counts, outcome, "5ms")
    strict, strict_counts = opportunities(rows, peers, Decimal(".010"))
    summarize(strict, strict_counts, "both", "10ms")
    if args.locators:
        args.locators.write_text(json.dumps([(key, value) for key, value in cases.items()], indent=2)
                                 + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
