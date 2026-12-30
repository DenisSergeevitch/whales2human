"""Recount S23 from adjacent rows, then compare every admissible pair."""

import csv
import hashlib
import itertools
import json
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

PIN = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
PROTOCOL = {"SON 05": ("sonar", 0), "MFAS": ("sonar", 0), "LFAS": ("sonar", 0),
            "LFAS-DS": ("sonar", 0), "Control approach": ("sonar", 1),
            "Killer whale sound PB": ("playback", 0), "Noise control PB": ("playback", 1)}


def count(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PIN
    timelines = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as data:
        rows = csv.reader(data)
        names = next(rows)
        tag, elapsed, experiment = map(names.index, ("tagid", "sfromtot", "experiment"))
        for values in rows:
            raw = Decimal(values[elapsed])
            seconds = int(round(raw))
            assert abs(raw - seconds) <= Decimal(".01") and seconds % 60 == 0
            timelines[values[tag]].append((seconds // 60, values[experiment].strip()))

    pools = defaultdict(list)
    excluded = defaultdict(lambda: defaultdict(int))
    totals = defaultdict(lambda: defaultdict(int))
    for name, timeline in timelines.items():
        timeline.sort()
        assert len({minute for minute, _ in timeline}) == len(timeline)
        for i, (start, label) in enumerate(timeline):
            if label not in PROTOCOL:
                continue
            if (i == 0 or timeline[i - 1][0] != start - 1 or not timeline[i - 1][1]):
                excluded["left_censored"][label] += 1
                continue
            if timeline[i - 1][1] == label:
                continue
            stage = 1
            window = timeline[max(0, i - 5):i + 6]
            if ([m for m, _ in window] == list(range(start - 5, start + 6))
                    and all(value for _, value in window)
                    and {value for _, value in window[5:]} == {label}):
                stage = 2
                if {value for _, value in window[:5]} == {"Baseline"}:
                    stage = 3
                else:
                    excluded["prior_not_baseline"][label] += 1
            else:
                excluded["incomplete_or_label_change"][label] += 1
            for tier in range(1, stage + 1):
                totals[str(tier)][label] += 1
                pools[(str(tier), *PROTOCOL[label], name)].append(start)

    pairs = {}
    for tier in ("1", "2", "3"):
        pairs[tier] = {}
        for modality in ("sonar", "playback"):
            selected = {"first": [], "nearest": [], "all": []}
            for name in sorted(timelines):
                active = pools[tier, modality, 0, name]
                sham = pools[tier, modality, 1, name]
                possible = [[name, a, b] for a, b in itertools.product(active, sham)
                            if tier == "1" or abs(a - b) > 10]
                if possible:
                    selected["all"] += possible
                    selected["first"].append(possible[0])
                    selected["nearest"].append(sorted(possible, key=lambda p: abs(p[1] - p[2]))[0])
            pairs[tier][modality] = selected
    return pairs, totals, excluded


def verify(summary, pairs, group):
    vectors = {(1, 1 if a > b else -1) for _, a, b in pairs}
    determinants = {a * d - b * c for (a, b), (c, d) in itertools.product(vectors, repeat=2)}
    rank = 0 if not vectors else 2 if any(determinants) else 1
    active = [group(tag) for tag, a, b in pairs if a < b]
    control = [group(tag) for tag, a, b in pairs if a > b]
    distance = sorted(abs(a - b) for _, a, b in pairs)
    assert summary["rank"] == rank
    assert summary["active_first"] == len(active) and summary["sham_first"] == len(control)
    assert summary["active_first_groups"] == sorted(set(active))
    assert summary["sham_first_groups"] == sorted(set(control))
    assert summary["opposite_group_orders"] == any(a != b for a, b in itertools.product(active, control))
    assert summary["separation_minutes"] == ([distance[0], distance[-1]] if distance else None)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    expected, totals, excluded = count(path)
    scorer = Path(__file__).with_name("score.py")
    output = subprocess.check_output([sys.executable, "-I", str(scorer), str(path), "--pairs"])
    primary = json.loads(output)
    assert expected == primary["pairs"]
    assert excluded == primary["summary"]["exclusions"]
    for tier, by_modality in expected.items():
        summary = primary["summary"]["stages"][tier]
        assert totals[tier] == summary["starts"]
        for modality, by_rule in by_modality.items():
            for rule, rows in by_rule.items():
                table = summary[modality][rule]
                verify(table, rows, lambda tag: tag[:-1])
                verify(table["by_year"], rows, lambda tag: tag[2:4])
                for removed, rank in table["drop_encounter_ranks"].items():
                    assert rank == len({a < b for tag, a, b in rows if tag[:-1] != removed})
            if tier in ("1", "2"):
                first = summary[modality]["first"]
                print(f"Stage {tier} {modality}: active first {first['active_first']}, "
                      f"control first {first['sham_first']}, rank {first['rank']}")
    print("CHECK PASS: start exclusions, all pair lists and design ranks agree")
