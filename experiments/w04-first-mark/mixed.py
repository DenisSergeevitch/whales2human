"""Test whether any mixture of intact and left-deleted peers covers shifted sharp calls."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from runpy import run_path


method = run_path(str(Path(__file__).with_name('score.py')))
load, match, opening, scores = (method[name] for name in ('load', 'match', 'opening', 'scores'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    excluded, groups = load(args.input, minimum_gaps=3)
    assert sum(excluded.values()) + sum(map(len, groups.values())) == 24237

    audit = []
    intact_cases = {}
    for day, rows in sorted(groups.items()):
        intact = {index: (opening(gaps), gaps[:2], int(len(gaps) >= 6)) for index, gaps in rows}
        mild = [(index, "intact", gaps[:2]) for index, gaps in rows if intact[index][0] == "mild"]
        shifted = {index: gaps[1:] for index, gaps in rows if len(gaps) >= 4}
        mild.extend((index, "left", gaps[:2]) for index, gaps in shifted.items() if opening(gaps) == "mild")
        for index, (label, first_two, hit) in intact.items():
            if label == "sharp":
                intact_cases[index] = {"hit": hit, "peers": match(index, first_two, intact)}
        for index, gaps in shifted.items():
            if opening(gaps) != "sharp" or intact[index][0] == "sharp":
                continue
            distances = []
            for peer, view, opening_gaps in mild:
                if peer == index:
                    continue
                worst = max(max(a, b) / min(a, b) for a, b in zip(gaps[:2], opening_gaps))
                distances.append((worst, peer, view))
            nearest = min(distances, default=None)
            qualifying = sorted({peer for ratio, peer, _ in distances if ratio <= Decimal("1.15")})
            audit.append(dict(row=index, date=day, hit=int(len(gaps) >= 6),
                              candidate_rows=len({peer for _, peer, _ in distances}),
                              qualifying=qualifying, nearest=None if nearest is None else
                              dict(ratio=str(nearest[0]), row=nearest[1], view=nearest[2])))

    matched, hits, expected, excess = scores(intact_cases)
    print(json.dumps(dict(excluded=excluded, cases=audit, intact=dict(
        sharp=len(intact_cases), matched=matched, hits=hits, expected=str(expected), excess=str(excess))),
        indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
