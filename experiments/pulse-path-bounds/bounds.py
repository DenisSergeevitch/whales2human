"""April 1, 2015. Feasible first-arrival differences by later pulse profile."""
from collections import Counter
import csv
from itertools import combinations
from math import inf
from pathlib import Path
from statistics import median
import sys
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck-reciprocal-range"))
import score as parent


class Point(NamedTuple):
    line: int
    time: float
    lag: float
    short: bool


def profile(row, mode):
    n = int(row["nClicks"])
    pulses = [parent.number(row[f"IPI{i}"]) for i in range(1, min(n, 40)+1)
              if not (mode == "first" and i == 1 or mode == "last" and i == n)]
    valid = [x for x in pulses if x is not None and 0 < x < 65535]
    if len(valid) >= 3:
        m = median(valid)
        if abs(m-3) <= .75 and m != 3:
            return m < 3


def panels(path):
    streams, counts, incomplete = parent.load(path)
    candidates, _, within, links = parent.matches(streams)
    blocks = parent.block_links(links)
    # Only pre-credit exclusions from #3004, never the attribution verdict.
    reasons = parent.attribution(streams, candidates, links)[-1]
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    print("input complete candidates in-window unique blocks", sum(counts.values()),
          sum(map(len, streams.values())), len(candidates), len(within), len(links), len(blocks))
    for mode in ("first", "all", "last"):
        panel, losses = {}, Counter()
        for i, block in enumerate(blocks, 1):
            panel[i] = []
            for p in block:
                why = reasons.get(p.lines)
                if why in ("overlap", "tie"):
                    losses[why] += 1
                    continue
                a, b = (profile(rows[j], mode) for j in p.lines)
                if a is None or b is None or a != b:
                    losses["unassigned" if None in (a, b) else "disagree"] += 1
                    continue
                t, u = ((p.a.end, p.b.end) if mode == "last" else (p.a.start, p.b.start))
                panel[i].append(Point(p.a.line, float(t), float((u-t)*1000), a))
        print(mode, "excluded", dict(losses))
        yield mode, panel


def bound(panel, scale):
    # Pairwise lower and upper constraints before adding 2e per pair.
    lower, upper, same = (-inf, ()), (inf, ()), (0., ())
    one = 0.
    for block in panel.values():
        for a, b in combinations(block, 2):
            if b.short:
                a, b = b, a
            dt = abs(a.time-b.time)
            radius = .05*scale*(dt+.002*scale)
            d = a.lag-b.lag
            pair = (a.line, b.line)
            one = max(one, abs(d)-radius)
            if a.short == b.short:
                same = max(same, (abs(d)-radius, pair))
            else:
                lower = max(lower, (d-radius, pair))
                upper = min(upper, (d+radius, pair))
    lo, hi = lower[0], upper[0]
    return (one/2, max(same[0]/2, (lo-hi)/4), lo-2*scale, hi+2*scale,
            same[0]/2, same[1], lower[1], upper[1])


def main(path):
    for name, panel in panels(path):
        for k in ([1, 2] if name == "first" else [1]):
            print(name, k, "block n short e_one e_two interval_ms same_floor limiting_A_lines(same,low,high)")
            groups = [("all", panel)] + [(str(i), {i: block}) for i, block in panel.items()]
            groups += [("omit"+str(i), {j: v for j, v in panel.items() if j != i}) for i in panel]
            for label, subset in groups:
                pts = sum(subset.values(), [])
                one, two, lo, hi, same, *w = bound(subset, k)
                interval = "empty" if two > k else f"[{lo:.6f},{hi:.6f}]"
                print(label, len(pts), sum(p.short for p in pts), f"{one:.6f} {two:.6f}",
                      interval, f"{same:.6f}", *w)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
