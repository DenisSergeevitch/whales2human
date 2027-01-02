"""The same 2,000 studies under two references: which studies change their answer.

Written by the supervisor after the results were seen; it is not in the plan.

A new cell and its matched cell are the same studies, with the same listeners,
strangers and cues. Only the reference differs. So the fair question about one cell
is not whether its count of 2,000 clears the bench's line at 120, but how many
studies are found under the other reference and not under the matched one (`more`),
and how many the other way (`fewer`). If the reference made no difference to the
rate, a study that changes would go either way equally often. The line gives the
exact two-sided binomial p of that split and marks it at .05 and at .05 / 40.
Forty cells are read, the three references of one cue world share their studies, and
two of forty would be marked at .05 by chance: the marks are a description of this
run, not forty tests.

It uses the second count (`recount.py`), not `mismatch.py`, and it stops if a count
it makes is not the count in `recount.txt`. It prints and writes nothing:

    python3 -I -B experiments/tag-ref-mismatch/paired.py | diff experiments/tag-ref-mismatch/paired.txt -
"""

import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import recount  # noqa: E402


def flags(data, scores, cue, ref, size):
    """Found or not, for each of the 2,000 studies of the cue world's published seeds."""
    enc = data["encounters"]
    base = recount.base_of(cue, size)
    out = np.zeros(recount.STUDIES, dtype=bool)
    for n, seed in enumerate(range(base, base + recount.STUDIES)):
        rng = recount.stream(seed, 0)
        if size == 7:
            picks = [int(i) for i in rng.integers(0, len(enc), size=7)]
        else:
            picks = list(range(len(enc)))
        rows = []
        for i in picks:
            listener = enc[i][1]
            rows.append((listener, int(rng.integers(0, len(data["pool"][listener])))))
        own = [scores[cue][listener][j] for listener, j in rows]
        kept = [v for v in own if not math.isnan(v)]
        observed = sum(kept) / len(kept) if kept else None
        rng = recount.stream(seed, 13)
        columns = []
        for listener, _ in rows:
            alt = scores[ref][listener]
            columns.append(alt[rng.integers(0, alt.size, size=recount.SETS)] if alt.size else np.full(recount.SETS, np.nan))
        mat = np.vstack(columns)
        count = np.sum(~np.isnan(mat), axis=0)
        sets = np.full(recount.SETS, np.nan)
        np.divide(np.nansum(mat, axis=0), count, out=sets, where=count > 0)
        out[n] = recount.nearer_side(observed, sets) <= 0.05 + 1e-12
    return out


def split_p(more, fewer):
    """Exact two-sided binomial p of a split of `more + fewer` at one half."""
    n = more + fewer
    if n == 0:
        return 1.0
    low = min(more, fewer)
    tail = sum(math.comb(n, i) for i in range(low + 1)) / 2**n
    return min(1.0, 2 * tail)


def committed_counts():
    out = {}
    for line in (HERE / "recount.txt").read_text().splitlines():
        m = re.match(r"(MATCHED|NEW) .*cue=(\S+) ref=(\S+) size=(\d+) found=(\d+)/2000", line)
        if m:
            out[(m.group(2), m.group(3), int(m.group(4)))] = int(m.group(5))
    return out


def main():
    data = recount.tb.ensure()
    recount.between.install_worlds(data)
    scores = {world: recount.list_scores(data, world) for world in recount.WORLDS}
    committed = committed_counts()
    lines = ["tag-ref-mismatch paired"]
    marked = 0
    strict = 0
    for group, cue, ref in recount.cells():
        for size in (7, 29):
            matched = flags(data, scores, cue, cue, size)
            other = flags(data, scores, cue, ref, size)
            for key, got in (((cue, cue, size), int(matched.sum())), ((cue, ref, size), int(other.sum()))):
                if committed[key] != got:
                    raise SystemExit(f"count of {key} is {got}, recount.txt has {committed[key]}")
            more = int(np.count_nonzero(other & ~matched))
            fewer = int(np.count_nonzero(matched & ~other))
            p = split_p(more, fewer)
            mark = ""
            if p <= 0.05 / 40:
                mark = " marked-at-.05/40"
                strict += 1
                marked += 1
            elif p <= 0.05:
                mark = " marked-at-.05"
                marked += 1
            lines.append(
                f"PAIR group={group} cue={cue} ref={ref} size={size} matched={int(matched.sum())}/2000 "
                f"other={int(other.sum())}/2000 both={int(np.count_nonzero(other & matched))} "
                f"more={more} fewer={fewer} p={p:.4f}{mark}"
            )
    lines.append(f"SUMMARY cells=40 marked-at-.05={marked} of-which-at-.05/40={strict}")
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
