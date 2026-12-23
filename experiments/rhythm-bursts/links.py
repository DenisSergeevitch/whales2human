"""T-1520. Retrospective two-tag audit of the scored openings and their predecessors."""

import csv
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate, product
from pathlib import Path
from runpy import run_path
from statistics import mean
from typing import NamedTuple

EXPERIMENTS = Path(__file__).resolve().parents[1]
AUDIT = run_path(str(EXPERIMENTS / "incoming" / "audit.py"))
RELEASE = AUDIT["LIMIT"]
TOLERANCE = AUDIT["TOL"]
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


class Call(NamedTuple):
    tag: str
    onset: Decimal
    gaps: tuple
    wearer: bool
    count: int


def similar(first, second):
    return first.count == second.count and all(
        abs(left - right) <= TOLERANCE for left, right in zip(first.gaps, second.gaps))


def breakdown(label, groups):
    """Evaluate frozen predictions. Each date contributes one mean error."""
    daily = {}
    print(label, "tag n wins history augmented gain earlier_gain")
    for tag, records in sorted(groups.items()):
        daily[tag] = tuple(mean(float(record[key]) for record in records)
                           for key in ("history_loss", "augmented_loss", "earlier_gain"))
        history, augmented, earlier = daily[tag]
        wins = sum(float(record["history_loss"]) > float(record["augmented_loss"]) for record in records)
        print(tag, len(records), wins, history, augmented, history-augmented, earlier)
    for omit in [None, *daily]:
        history, augmented, earlier = map(mean, zip(*(losses for tag, losses in daily.items() if tag != omit)))
        print("omit", omit, "history, augmented, gain, earlier gain",
              history, augmented, history-augmented, earlier)


def displace(groups):
    """Shift held-out change counts within excerpts, keeping all other inputs fixed."""
    alternatives = []
    movable = spaced = 0
    for records in groups.values():
        excerpts = defaultdict(list)
        last = Decimal("-Infinity")
        for record in records:
            issue = Decimal(record["issue"])
            if issue - last >= 11:
                last = issue
                spaced += 1
            excerpts[record["recording"]].append(record)
        for excerpt in excerpts.values():
            changes = [int(record["change"]) for record in excerpt]
            if len(set(changes)) > 1:
                movable += len(changes)
            gains = []
            for offset in range(len(excerpt)):
                total = 0
                for index, record in enumerate(excerpt):
                    difference = changes[index-offset] - changes[index]
                    prediction = float(record["augmented"]) + float(record["slope"]) * difference
                    total += float(record["history_loss"]) - (float(record["observed"])-prediction)**2
                gains.append(total / len(records) / len(groups))
            alternatives.append(gains)
    observed = sum(gains[0] for gains in alternatives)
    scores = [sum(values) for values in product(*alternatives)]
    print("Linked excerpts, movable, spaced", len(alternatives), movable, spaced)
    print("Actual gain, mean over offsets, at least as good, combinations",
          observed, mean(scores), sum(score >= observed - 1e-12 for score in scores), len(scores))


def audit(root, forecast_path):
    run_path(str(EXPERIMENTS / "check_inputs.py"))["verify"](TABLE, root / TABLE)
    calls, marks = {}, defaultdict(list)
    with (root / TABLE).open(encoding="utf-8-sig", newline="") as stream:
        for line, record in enumerate(csv.DictReader(stream), 2):
            tag = record["Tag"][2:]
            if tag[:3] not in {"106", "114", "119", "061", "078", "085", "090"}:
                continue
            onset = Decimal(record["TsTo"])
            gaps = tuple(Decimal(record[f"ICI{index}"] or 0) for index in range(1, 41))
            count = int(record["nClicks"])
            calls[line] = Call(tag, onset, gaps[:count-1], record["Focal"] == "1.0", count)
            marks[tag].extend((time, line) for time in accumulate(filter(bool, gaps), initial=onset))

    def clear(line):
        tag, onset, gaps, wearer, count = calls[line]
        if count > 41 or not gaps or min(gaps) <= 0:
            return False
        if tag in RELEASE and onset + sum(gaps) >= RELEASE[tag] - 30:
            return False
        if wearer and any(other.wearer and other.tag != tag and other.tag[:3] == tag[:3]
                          and similar(calls[line], other) for other in calls.values()):
            return False
        return not any(abs(time - mark) <= TOLERANCE for time in accumulate(gaps, initial=onset)
                       for mark, source in marks[tag] if source != line)

    with forecast_path.open(encoding="utf-8-sig", newline="") as stream:
        forecasts = list(csv.DictReader(stream))
    current = [int(record["s19"]) for record in forecasts]
    prior = [int(record["prior_s19"]) for record in forecasts]
    openings = set(current + prior)
    if len(set(current)) != len(forecasts) or any(calls[line].wearer for line in openings):
        raise ValueError("Expected unique current calls and nonwearer labels throughout")
    print("forecasts, distinct prior, distinct total", len(current), len(set(prior)), len(openings))

    def counts(panel, links):
        return (sum(now in links for now, _ in panel), sum(before in links for _, before in panel),
                sum(now in links and before in links for now, before in panel))

    # #688 used the opposite receiver on 119 and 090. Match each opening only once.
    matches, decoys = {}, {shift: {} for shift in range(-10, 11) if shift}
    for first, (second, offset) in AUDIT["PAIRS"].items():
        receiver, alternate, delay = first, second, Decimal(offset)
        if first in {"119b", "090b"}:
            receiver, alternate, delay = second, first, -delay
        panel = [(now, before) for now, before in zip(current, prior) if calls[now].tag == receiver]
        selected = {line for pair in panel for line in pair}
        eligible = sorted(line for line in selected if clear(line))
        donors = [line for line, call in calls.items() if call.tag == alternate and call.wearer
                  and clear(line)]
        candidates = [(line, donor, calls[donor].onset - calls[line].onset - delay)
                      for line in eligible for donor in donors if similar(calls[line], calls[donor])]

        linked = dict(AUDIT["links"](candidates, 0))
        matches.update(linked)
        print(receiver, "forecasts, unique calls, clear, linked", len(panel), len(selected),
              len(eligible), len(linked), "current/prior/both", counts(panel, linked))
        for shift, displaced in decoys.items():
            displaced.update(AUDIT["links"](candidates, shift))

    panel = list(zip(current, prior))
    print("current/prior/both", counts(panel, matches))
    print("decoys -10..-1,+1..+10", [counts(panel, displaced) for displaced in decoys.values()])
    current_links, both_links = defaultdict(list), defaultdict(list)
    print("S01 current, S19A current/alternate, S19A prior/alternate (0 = no link)")
    for record, now, before in zip(forecasts, current, prior):
        if now in matches or before in matches:
            print(record["row"], now, matches.get(now, 0), before, matches.get(before, 0))
        if now in matches:
            current_links[calls[now].tag].append(record)
            if before in matches:
                both_links[calls[now].tag].append(record)
    breakdown("current", current_links)
    breakdown("both", both_links)
    displace(current_links)


if __name__ == "__main__":
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
