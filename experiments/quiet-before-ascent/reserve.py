"""For the two proposed protected lists export counts per endpoint block only."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blind import study
from windows import cheapest


def summarize(root):
    out = {}
    for kind in ["terminal", "local"]:
        groups, selected, total, stats = study(root, kind)
        costs = {}
        for key, (x, slots, L) in groups.items():
            kept = sorted(x[i] for n, i, t in selected if n == key)
            assert len(kept) == stats["selected_by_tag"][key]
            costs[key] = [
                [cheapest(kept, a, b, L)[0] for _, b in slots[: j + 1]]
                for j, (a, _) in enumerate(slots)
            ]
        out[kind] = costs
    (root / "failure.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    summarize(Path(sys.argv[1]))
