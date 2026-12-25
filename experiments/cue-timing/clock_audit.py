"""T-804. Independent clock audit with the original #88 program and Python only."""

import argparse
import sys
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

parent = Path(__file__).resolve().parents[1]
if sha256((parent / "third_click.py").read_bytes()).hexdigest() != (
    "5c79b0ff88474fdea353650484e468c001230f153dc04029af4e3641ea5256cd"
):
    raise ValueError("Expected the pinned #88 reader and eligibility rules")
sys.path.insert(0, str(parent))
try:
    import third_click as original
finally:
    sys.path.pop(0)


def recount(root):
    calls = original.read(root / "S01/sperm-whale-dialogues.csv")
    bank = original.opportunities(calls)
    groups = defaultdict(list)
    for q in bank:
        b2 = q.b.start + q.b.gaps[0]
        a3 = q.a.start + sum(q.a.gaps[:2])
        assert a3 < b2
        groups[q.day, q.b.rec, q.a.role, q.b.role].append((b2, b2 + q.b.gaps[1], a3))
    gaps = [
        (after[0] - b2, after[2] - b2, after[2] - b3)
        for g in groups.values()
        for (b2, b3, _), after in combinations(sorted(g), 2)
    ]
    # At the first slot only its own cue has arrived. Induct in time. This
    # argument requires one cue per slot, no extras, no skips and no reuse.
    mins = tuple(map(min, zip(*gaps, strict=True)))
    print(
        "slots, blocks, singletons, pairs:",
        len(bank),
        len(groups),
        sum(len(g) == 1 for g in groups.values()),
        len(gaps),
    )
    print("minimum later B2 - current B2, later A3 - B2, later A3 - B3 (us):", *mins)
    assert len(gaps) == 3003 and len(bank) == 509 and len(groups) == 133 and min(mins) > 0
    return bank


def single_step(bank):
    """Replay the reported step, without searching for knots or calling our solver."""
    from fractions import Fraction
    from statistics import mean

    blocks = defaultdict(list)
    for f in original.predict(bank):
        q = f.case
        predicted = min(600_000, f.base + 23_581)
        y = q.b.gaps[1]
        gain = abs(y - f.base) - abs(y - predicted)
        blocks[q.day, q.b.rec, q.a.role, q.b.role].append((f.surprise >= 33_708, gain))
    by_date = defaultdict(lambda: [0, 0, 0])
    for (day, *_), items in blocks.items():
        # A bijection must use exactly k shifts here. Select the k largest
        # gains, even when some are negative. This uses the answers.
        k = sum(on for on, _ in items)
        by_date[day][0] += len(items)
        by_date[day][1] += sum(g for on, g in items if on)
        by_date[day][2] += sum(sorted((g for _, g in items), reverse=True)[:k])
    direct, oracle = [mean(Fraction(t[j], 1000 * t[0]) for t in by_date.values()) for j in (1, 2)]
    assert direct < 2 < oracle
    print("frozen step, original / best reassigned savings (ms):", float(direct), float(oracle))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    single_step(recount(parser.parse_args().data))
