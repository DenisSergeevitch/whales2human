"""Score the frozen S23 destination contrast. The case ledger stays private."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from math import isfinite, log2
from pathlib import Path
from statistics import mean, median


DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = set("""sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a
              sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a""".split())
ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS"}
INTERVENTIONS = ACTIVE | {"Control approach", "Killer whale sound PB", "Noise control PB"}
YEARS = ("2005", "2008", "2009", "2010")
BASELINE = "Baseline"


@dataclass(frozen=True)
class Transition:
    tag: str
    minute: int
    regime: str
    cell: tuple
    destination: int

    @property
    def year(self):
        return "20" + self.tag[2:4]


def number(value):
    try:
        return float(value)
    except ValueError:
        return float("nan")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S23 digest mismatch")
    tags = defaultdict(dict)
    with path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            tag = row["tagid"].strip()
            seconds = number(row["sfromtot"])
            if tag not in TAGS or not isfinite(seconds):
                raise ValueError("Unexpected tag or invalid timestamp")
            second = round(seconds)
            minute = second // 60
            if abs(second - seconds) > 0.01 or second % 60 or minute in tags[tag]:
                raise ValueError("Timestamp is off grid or repeated")
            tags[tag][minute] = (
                number(row["state"]), number(row["depth"]), row["experiment"].strip()
            )
    return tags


def extract(tags, persistent):
    transitions = []
    exclusions = Counter()
    for tag, rows in sorted(tags.items()):
        cutoff = min((minute for minute, row in rows.items() if row[2] in INTERVENTIONS),
                     default=float("inf"))
        for minute, (state, _, regime) in sorted(rows.items()):
            if regime not in ACTIVE and regime != BASELINE:
                continue
            end = minute + (2 if persistent else 1)
            window = [rows.get(time) for time in range(minute - 4, end + 1)]
            depths = [row[1] for row in window[:5] if row is not None]
            if any(row is None or row[2] != regime for row in window):
                exclusions["coverage_or_label"] += 1
            elif regime == BASELINE and end >= cutoff:
                exclusions["baseline_at_or_after_intervention"] += 1
            elif any(row[0] not in range(1, 7) for row in window):
                exclusions["invalid_state"] += 1
            elif any(not isfinite(depth) or depth < 0 for depth in depths):
                exclusions["invalid_depth"] += 1
            elif window[5][0] == state:
                exclusions["unchanged"] += 1
            elif persistent and window[6][0] != window[5][0]:
                exclusions["destination_not_repeated"] += 1
            else:
                depth = median(depths)
                pace = (depths[-1] - depths[0]) / 4
                cell = (int(state), (depth >= 100) + (depth >= 500),
                        -1 if pace < -10 else int(pace > 10))
                transitions.append(Transition(tag, minute, regime, cell, int(window[5][0])))
    return transitions, dict(exclusions)


def compare(transitions):
    cases = {}
    campaign = {}
    for year in YEARS:
        training = defaultdict(Counter)
        baseline = defaultdict(list)
        active = []
        for item in transitions:
            if item.regime == BASELINE:
                if item.year != year:
                    training[item.cell][item.destination] += 1
                else:
                    baseline[item.tag, item.cell].append(item)
            elif item.year == year:
                active.append(item)

        def surprise(item):
            counts = training[item.cell]
            return -log2((counts[item.destination] + 1) / (sum(counts.values()) + 5))

        supported = {(item.tag, item.cell) for item in active} & baseline.keys()
        references = {key: mean(map(surprise, baseline[key])) for key in supported}
        by_tag = defaultdict(list)
        for item in active:
            key = (item.tag, item.cell)
            value = surprise(item)
            reference = references.get(key)
            if reference is not None:
                by_tag[item.tag].append((value, reference))
            cases[f"{item.tag}/{item.minute}"] = [
                item.regime, list(item.cell), item.destination, value,
                len(baseline.get(key, ())), reference
            ]
        for key, items in baseline.items():
            for item in items:
                cases[f"{item.tag}/{item.minute}"] = [
                    item.regime, list(item.cell), item.destination, surprise(item),
                    0, references.get(key)
                ]
        target = [mean(value for value, _ in pairs) for pairs in by_tag.values()]
        reference = [mean(value for _, value in pairs) for pairs in by_tag.values()]
        campaign[year] = {
            "eligible": dict(Counter(item.regime for item in active)
                             + Counter({BASELINE: sum(map(len, baseline.values()))})),
            "supported_active": sum(map(len, by_tag.values())),
            "supported_baseline": sum(len(baseline[key]) for key in supported),
            "supported_tags": len(by_tag),
            "active_empty_training": sum(not training[item.cell] for item in active),
            "baseline_empty_training": sum(len(items) for (_, cell), items in baseline.items()
                                          if not training[cell]),
            "active_surprise": mean(target) if target else None,
            "baseline_surprise": mean(reference) if reference else None,
            "contrast": mean(t - b for t, b in zip(target, reference)) if target else None,
        }
    contrasts = {year: row["contrast"] for year, row in campaign.items()
                 if row["contrast"] is not None}
    leave_out = {year: mean(score for other, score in contrasts.items() if other != year)
                 for year in contrasts} if len(contrasts) > 1 else {}
    return {
        "campaign": campaign, "cases": cases,
        "contrast": mean(contrasts.values()) if contrasts else None,
        "leave_one_out": leave_out,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("private_json", type=Path)
    args = parser.parse_args()
    tags = load(args.csv)
    results = {}
    for name, persistent in (("primary", False), ("persistent", True)):
        transitions, exclusions = extract(tags, persistent)
        results[name] = compare(transitions)
        results[name]["exclusions"] = exclusions
        print(name, json.dumps({k: v for k, v in results[name].items() if k != "cases"},
                               sort_keys=True))
    panels = list(results.values())
    if any(len(panel["leave_one_out"]) < 2 for panel in panels):
        verdict = "INCONCLUSIVE: fewer than two supported campaigns in a comparison"
    elif (panels[0]["contrast"] >= 0.25
          and all(row["contrast"] > 0 for panel in panels for row in panel["campaign"].values()
                  if row["contrast"] is not None)):
        verdict = "DESCRIPTIVE PATTERN MET"
    else:
        verdict = "REGISTERED PATTERN UNSUPPORTED"
    print(verdict)
    args.private_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
