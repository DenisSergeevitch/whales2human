"""Independent source-row check for the W04 first-mark sensitivity."""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import log1p
from pathlib import Path


def source(path, minimum_gaps=4):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        day_field = header.index("date")
        first_gap = header.index("ICI1")
        for index, row in enumerate(reader, 2):
            if index == 19264 or 21927 <= index <= 21962:
                continue
            intervals = [Fraction(gap or "0") for gap in row[first_gap:first_gap + 30]]
            last_gap = max((i + 1 for i, gap in enumerate(intervals) if gap), default=0)
            gaps = intervals[:last_gap]
            if len(gaps) >= minimum_gaps and min(gaps) > 0:
                yield index, row[day_field], gaps


def class_of(opening):
    first, second, third = opening
    if first < Fraction(11, 50) or second < Fraction(11, 50):
        return "out"
    if third < Fraction(3, 200) or third >= Fraction(4, 25):
        return "out"
    return "sharp" if third < (first + second) / 6 else "mild"


def mixed_peer_check(rows):
    """Scan both peer states for every shifted sharp case using exact ratios."""
    by_day = defaultdict(list)
    for index, day, gaps in rows:
        by_day[day].append((index, gaps))
    result = {}
    for group in by_day.values():
        for index, gaps in group:
            if len(gaps) < 4 or class_of(gaps[1:4]) != "sharp" or class_of(gaps[:3]) == "sharp":
                continue
            peers = set()
            for peer, peer_gaps in group:
                if peer == index:
                    continue
                for start in (0, 1):
                    prefix = peer_gaps[start:start + 3]
                    if len(prefix) != 3 or class_of(prefix) != "mild":
                        continue
                    if all(100 * left <= 115 * right and 100 * right <= 115 * left
                           for left, right in zip(gaps[1:3], prefix[:2])):
                        peers.add(peer)
            result[index] = sorted(peers)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--compare", type=Path, help="Scorer JSON to check row by row")
    args = parser.parse_args()
    if sha256(args.input.read_bytes()).hexdigest() != (
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
    ):
        raise ValueError("Unexpected S02 version")

    by_day = defaultdict(list)
    changes = Counter()
    newcomers = []
    for index, day, gaps in source(args.input):
        native, shifted = class_of(gaps[:3]), class_of(gaps[1:4])
        changes[f"{native}->{shifted}"] += 1
        if shifted == "sharp" and native != "sharp" and len(gaps) >= 7:
            newcomers.append(index)
        by_day[day].append((index, gaps))

    results = {}
    row_checks = {}
    for name, case_offset, peer_offset in (
        ("intact", 0, 0), ("left", 1, 1), ("right", 0, 0), ("hybrid", 1, 0)
    ):
        threshold = 6 if name == "intact" else 7
        matches = []
        cases_by_day = {}
        for day, rows in by_day.items():
            cases = {}
            for case, seq in rows:
                if class_of(seq[case_offset:case_offset + 3]) != "sharp":
                    continue
                first_two = seq[case_offset:case_offset + 2]
                peers = []
                for peer, seq2 in rows:
                    if peer == case or class_of(seq2[peer_offset:peer_offset + 3]) != "mild":
                        continue
                    peer_first_two = seq2[peer_offset:peer_offset + 2]
                    ratios = [max(g1, g2) / min(g1, g2)
                              for g1, g2 in zip(first_two, peer_first_two)]
                    if max(ratios) <= Fraction(23, 20):
                        distance = sum(log1p(float(ratio - 1)) ** 2 for ratio in ratios)
                        peers.append((distance, peer, int(len(seq2) >= threshold)))
                chosen = [[peer, success] for _, peer, success in sorted(peers)[:3]]
                hit = int(len(seq) >= threshold)
                cases[str(case)] = {"hit": hit, "peers": chosen}
                if chosen:
                    matches.append((hit, Fraction(sum(yes for _, yes in chosen), len(chosen))))
            if cases:
                cases_by_day[day] = cases
        row_checks[name] = cases_by_day
        results[name] = (len(matches), sum(yes for yes, _ in matches),
                         str(sum((expectation for _, expectation in matches), Fraction())))
    if args.compare:
        other = json.loads(args.compare.read_text(encoding="utf-8"))
        assert other["bound"] == len(newcomers)
        assert other["donors"] == sum(changes.values())
        assert other["transitions"] == changes
        for name, (count, hits, expected) in results.items():
            row_detail = {day: cases[name] for day, cases in other["case_detail"].items() if cases[name]}
            assert row_detail == row_checks[name], f"Row disagreement for {name}"
            summary = other["summary"][name]
            assert (summary["matched"], summary["hits"], summary["expected"]) == (count, hits, expected)
    print(json.dumps(dict(bound=len(newcomers), newcomer_hits=newcomers, transitions=changes,
                          matched_hits_expected=results, mixed_peers=mixed_peer_check(source(args.input, 3))), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
