"""Post-score caller-order sensitivity of the frozen median-dispersion vote."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
from runpy import run_path


def mean_distance(rows):
    points = [tuple(x / sum(row) for x in row) for row in rows]
    distances = [sum(abs(x - y) for x, y in zip(a, b)) for a, b in combinations(points, 2)]
    return sum(distances) / len(distances)


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("idcall", "s01", "links"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    checker = run_path(str(Path(__file__).with_name("check.py")))
    profiles, _ = checker["parse_links"](args.idcall, args.s01, json.loads(args.links.read_text(encoding="utf-8")))
    orders = {}
    for key, cells in profiles.items():
        if min(map(len, cells)) < 2:
            continue
        a, b = (mean_distance(list(cell.values())) for cell in cells)
        if a == b:
            raise ValueError("Caller order is tied")
        orders[key] = a > b
    table = Counter()
    pairs = []
    for (panel, early), (other, later) in combinations(sorted(orders), 2):
        if panel != other:
            continue
        cells = profiles[panel, early] + profiles[panel, later]
        vote = checker["choice"](*(checker["dispersion"](list(cell.values())) for cell in cells))
        same = orders[panel, early] == orders[panel, later]
        table[vote, same] += 1
        pairs.append((early, later, same))
    dates = sorted(day for _, day in orders)
    if len(set(dates)) != len(dates):
        raise ValueError("Date occurs in multiple panels")
    observed = sum(same for _, _, same in pairs)
    tail = 0
    for flips in product((False, True), repeat=len(dates)):
        flip = dict(zip(dates, flips))
        count = sum(same ^ flip[a] ^ flip[b] for a, b, same in pairs)
        tail += count >= observed
    total = 2 ** len(dates)
    print("Median vote (win, tie, loss), same / opposite mean-distance order:")
    for vote in (1, Fraction(1, 2), 0):
        print(vote, table[vote, True], table[vote, False])
    print(f"Order alone: {observed}/{len(pairs)}; date-flip upper tail: {tail}/{total} = {tail / total:.6f}")


if __name__ == "__main__":
    main()
