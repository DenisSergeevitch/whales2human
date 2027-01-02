"""Post-review check of all same-number joins, including those without a named alternative."""
from bisect import bisect_left
from decimal import Decimal
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from verify import axes, cost
from contrast import fit


def main():
    check.check_inputs()
    old = check.unique(["moves-together/range-fix/development-whales.csv"])
    new = check.unique(["lander-moved/tables/development-whales.csv"])
    pace, before, _, after, days, _, literal, cleaned = check.inputs()
    verticals = json.loads((check.ROOT / "lander-moved/verticals.json").read_text())
    frames = [axes(verticals[k]) for k in ("season", "to 25 September 2019",
              "3 to 23 October 2019", "from 28 October 2019", "from 5 November 2019")]
    bins = [[], [], []]
    gaps = {}
    others = []
    by_file = {}
    for k in old:
        by_file.setdefault(k[0], []).append(k)
    for k in literal:
        if not k[0].startswith("AMAR384."):
            continue
        period = bisect_left(["20190930", "20191027", "20191104"], k[0].split(".")[1][:8])
        gap = cost(frames[0], frames[period+1], float(old[k]["bearing"]), float(new[k]["bearing"]))
        gaps[k] = gap
        x, y = old[k]["pace"], new[k]["pace"]
        if x and y:
            bins[(gap > 10) + (gap > 45)].append(abs(Decimal(x)-Decimal(y)))
        if y:
            for j in by_file.get(k[0], ()):
                if j != k and old[j]["pace"]:
                    others.append(abs(Decimal(old[j]["pace"])-Decimal(y)))
    print("All, over 10, over 45:", len(gaps), *(sum(x > t for x in gaps.values()) for t in (10, 45)))
    other_frames = {k: check.frame(v) for k, v in verticals.items()}
    links, costs = check.graph(old, new, before, after, other_frames, 10, 60, 0)
    assert all(abs(gaps[k] - costs[k, k]) < 1e-8 for k in gaps)
    unknown = [gaps[k] for k in gaps if k not in links]
    print("No partner, over 10, over 45:", len(unknown), *(sum(x > t for x in unknown) for t in (10, 45)))
    for group in bins + [others]:
        print("Below 0.1 / at most 0.1 / comparable:", sum(v < Decimal("0.1") for v in group),
              sum(v <= Decimal("0.1") for v in group), len(group))
    fit("Exclude gaps over 10 degrees", [k for k in cleaned if gaps.get(k, 0) <= 10], after, days, pace)


if __name__ == "__main__":
    main()
