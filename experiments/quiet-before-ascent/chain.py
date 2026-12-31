"""The direct six-mark certificate. Only counts and inequalities are exported."""

from pathlib import Path
import sys
import json
from itertools import pairwise

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blind import study
from tags import US


def validate(root):
    groups, points, total, summary = study(root, "terminal")
    assert total == 55 and len(points) == 210
    seen = used = 0
    by = []
    for name, (x, slots, L) in groups.items():
        assert L == 28 * US
        anchors = sorted(u for n, i, u in points if n == name)
        prior = None
        for a, b in slots:
            if prior is not None:
                by.append(a - prior)
            prior = a
            assert b == a + 150 * US
            # Relevant mark times for coverage with a one-second margin.
            kept = [u for u in anchors if a - 29 * US < u <= b - US]
            if not kept:
                continue
            assert len(kept) == 6
            assert kept[0] + US <= a and kept[-1] + 29 * US > b
            assert all(v - u <= 28 * US for u, v in pairwise(kept))
            # Six disjoint probes at 0,30,...,150.
            for t in range(a, b + 1, 30 * US):
                assert sum(u + US <= t < u + 29 * US for u in kept) == 1
            seen += 1
            used += len(kept)
    assert seen == 35 and used == 210
    assert min(by) > 180 * US
    fees = json.loads((root / "exit.json").read_text())["exact"]["individual"]
    assert sum(max(0, 31 - u) for u in fees) == 572 and sum(fees[:28]) == 296
    counts = dict(
        total=total,
        covered=seen,
        confirmed_if_accepted=used,
        span_seconds=150,
        minimum_same_tag_start_separation_s=min(by) // US,
        mark_margin_s=1,
        probes_per_target=6,
        price=31,
        discount=572,
    )
    (root / "chain.json").write_text(json.dumps(counts) + "\n")
    print(counts)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    validate(Path(sys.argv[1]))
