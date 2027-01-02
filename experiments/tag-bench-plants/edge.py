#!/usr/bin/env python3
"""Is the honest share the most a cut with the same null count can find?

By the supervisor, after a review of #5655 by the maintainer. Not in the plan.

The honest cut is the largest null p at which at most 5% of the null studies are
found. Any cut from there up to just under the next larger null p finds the same
null studies, and it can find more planted studies. This file runs the same cells
as plants.py (no check is repeated here) and prints, for every result line, the
planted count at the honest cut and the planted count at a cut just under the next
null p. The second is the most that any cut with the same null count finds in
these studies. It also prints the cell and cut the maintainer named.

    python3 -I experiments/tag-bench-plants/edge.py --jobs 12
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import plants  # noqa: E402

runs = plants.runs
tb = plants.tb
EPS = 1e-12


def edge_counts(null_ps, planted_ps):
    """(honest cut, null found, planted found, next null p, planted found under it)."""
    share, cut = tb.honest_cut(null_ps, planted_ps)
    if share is None:
        return None
    null_k = sum(p <= cut + EPS for p in null_ps)
    k = sum(p <= cut + EPS for p in planted_ps)
    above = [p for p in null_ps if p > cut + EPS]
    if not above:
        return cut, null_k, k, None, len(planted_ps)
    nxt = min(above)
    k_under = sum(p < nxt - EPS for p in planted_ps)
    return cut, null_k, k, nxt, k_under


def main(argv):
    jobs = 1
    if argv[:1] == ["--jobs"]:
        jobs = max(1, int(argv[1]))
    elif argv:
        raise SystemExit("usage: edge.py [--jobs K]")
    nulls = runs._execute(plants.null_cells(), jobs)
    planted = runs._execute(runs.plant_cells(), jobs)
    null_index = {(r.cell["world"], r.cell["size"], r.cell["gap"]): r for r in nulls}
    lines = ["tag-bench-plants edge"]
    total = more = 0
    largest = 0
    for result in planted:
        cell = result.cell
        null = null_index[(cell["world"], cell["size"], cell["gap"])]
        gap = "none" if cell["gap"] is None else cell["gap"]
        for comp in plants.RESULT_COMPS:
            null_ps = plants.result_ps(null, comp)
            planted_ps = plants.result_ps(result, comp)
            got = edge_counts(null_ps, planted_ps)
            head = f"world={cell['world']} size={cell['size']} gap={gap} share={cell['share']:.1f} {comp}"
            if got is None:
                lines.append(f"{head} honest=missing")
                continue
            cut, null_k, k, nxt, k_under = got
            total += 1
            extra = k_under - k
            if extra > 0:
                more += 1
                largest = max(largest, extra)
            nxt_txt = "none" if nxt is None else f"{nxt:.6f}"
            lines.append(
                f"{head} cut={cut:.6f} null={null_k}/{len(null_ps)} planted={k}/{len(planted_ps)} "
                f"next_null_p={nxt_txt} planted_under_next={k_under}/{len(planted_ps)} more={extra}"
            )
            if (cell["world"], cell["size"], cell["gap"], cell["share"], comp) == ("W0", 7, runs.MR_GAP, 0.2, "Zt"):
                at = 0.0638
                named = (
                    f"NAMED {head} cut=0.063800 null={sum(p <= at + EPS for p in null_ps)}/{len(null_ps)} "
                    f"planted={sum(p <= at + EPS for p in planted_ps)}/{len(planted_ps)}"
                )
    lines.append(named)
    lines.append(f"SUMMARY lines={total} with_more={more} largest_more={largest}")
    text = "\n".join(lines) + "\n"
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
