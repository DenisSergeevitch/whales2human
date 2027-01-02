"""Do published results hang on the order of equal values in the tracker? Reads the scores that ties_all.sh and ties_later.sh wrote in three orders. See ties.md.

    python3 ties_scores.py OUT > ties-scores.txt

First the line behind each verdict, then every number with an interval that lies on one side of zero in one order and not in another."""
import re
import sys
from pathlib import Path

import numpy as np

WAYS = ("machine", "come", "behind")
NUMBER = re.compile(r"([-+]\d+(?:\.\d+)?)(?:%| m)?\s*(?:95%)?\s*[\[(]\s*([-+]\d+(?:\.\d+)?)%?\s*(?:,|to)\s*([-+]\d+(?:\.\d+)?)")
VERDICTS = [   # what, file, beginning of the line, which number of it, verdict as published
    ("Common sideways speed, planned", "planned-course", "  all pairs ", 0, "held"),
    ("Depth in the same minute, planned", "planned-depth-same-minute", "  same minute ", 0, "held"),
    ("Side by side, planned", "planned-side-by-side", "  all ", 0, "held"),
    ("Up and down together, planned", "planned-up-and-down", "vertical  within 3 min", 0, "held"),
    ("Same hour, course", "planned-hour", "course          0.2 to 1.5 hours", 0, "held"),
    ("Same hour, depth", "planned-hour", "depth           0.2 to 1.5 hours", 0, "held"),
    ("Opposite ways, depth, planned", "planned-opposite-ways", "depth  at most 1.5 hours", 1, "held"),
    ("The same, pace same less opposite", "planned-opposite-ways", "pace   at most 1.5 hours", 2, "withdrawn before"),
    ("Depth of a later whale, planned", "ahead-test", "  earlier and later whale", 0, "held"),
    ("The same, surely two whales", "sure-depth", "  earlier and later whale", 0, "held"),
    ("The same by the hardest rule", "sure-hardest-rule", "  depth:", 0, "above 0"),
    ("Course by that rule", "sure-hardest-rule", "  sideways:", 0, "open"),
    ("Pace by that rule", "sure-hardest-rule", "  pace:", 0, "not shown"),
    ("Depth by distance, planned", "distance-test", "  nearer than 2 km less", 0, "not confirmed"),
    ("Newcomers, planned", "planned-newcomers", "  slope", 0, "not confirmed"),
    ("Dives in step, planned, for 100 whales", "planned-dive-step", "  ALL ", 0, "not found"),
    ("Course 3 km apart or more, planned", "planned-reach", "  3 km apart or more", 0, "held"),
    ("Neighbours beside older course, planned", "planned-group-course", "  neighbours, given older", 0, "held"),
    ("Tide and depth, planned, m", "planned-tide", "  M2,", 0, "above 0"),
    ("Next minutes, depth from another whale, %", "next-minutes", ("DEPTH", "  another whale "), 0, "held"),
    ("The same beside the own past, %", "next-minutes", ("DEPTH", "  what another whale adds"), 0, "touches 0"),
]


def line(text, start):
    if isinstance(start, tuple):
        text, start = text[text.index("\n" + start[0]):], start[1]
    return next(x for x in text.split("\n") if x.startswith(start))


if __name__ == "__main__":
    out = Path(sys.argv[1])
    read = lambda way, name: (out / way / "scores" / f"{name}.txt").read_text()
    show = lambda v: f"{v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f})"
    print(f"{'':44s}{'as published':28s}{'equals as they come':28s}{'equals from behind':28s}verdict")
    for what, name, start, k, verdict in VERDICTS:
        v = [tuple(map(float, NUMBER.findall(line(read(w, name), start))[k])) for w in WAYS]
        print(f"{what:44s}" + "".join(f"{show(x):28s}" for x in v) + verdict)
    n, moved, change = 0, [], []
    for f in sorted((out / WAYS[0] / "scores").glob("*.txt")):
        rows = [read(w, f.stem).split("\n") for w in WAYS]
        assert len({len(r) for r in rows}) == 1, f.name
        for x in zip(*rows):
            found = [NUMBER.findall(y) for y in x]
            assert len({len(m) for m in found}) == 1, x
            for t in zip(*found):
                v = [tuple(map(float, y)) for y in t]
                n += 1
                if len({(b > 0) - (c < 0) for _, b, c in v}) > 1:
                    change.append(f"  {f.stem:30s} {' '.join(x[0].split())[:52]:54s}" + " | ".join(map(show, v)))
                if v[0][2] > v[0][1]:
                    moved.append(max(abs(y[0] - v[0][0]) for y in v[1:]) / (v[0][2] - v[0][1]))
    print(f"\n{n} numbers with an interval in {len(list((out / WAYS[0] / 'scores').glob('*.txt')))} outputs. In 90 of 100 the estimate moves by less than {np.percentile(moved, 90):.2f} of the width of its interval, at most by {max(moved):.2f}")
    print(f"{len(change)} reach 0 in one order and not in another:")
    print("\n".join(change))
