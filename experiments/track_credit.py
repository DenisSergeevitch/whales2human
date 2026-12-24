"""Repeat the 100 ms comparison after a conservative cross-recorder screen."""
from collections import defaultdict
from datetime import date
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import json
import runpy
import sys

roles = runpy.run_path(str(Path(__file__).with_name("track_roles.py")))
src = roles["records"]


def conflicts(block):
    bad = set()
    for (x, g), (y, h) in combinations(block, 2):
        if x[0] == y[0] or 2 not in (x[-1], y[-1]):
            continue
        if all(abs(a - b) <= Fraction(1, 500) for a, b in zip(g, h, strict=True)):
            bad.update((x, y))
    return bad


def screen(root):
    dates = {}
    for r in src["read"](root / "S01/DominicaCodas.csv", src["DATES"]):
        d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
        dates[r["codaNUM2018"]] = date(y, m, d).isoformat()
    tags = defaultdict(set)
    rows = []
    for r in src["read"](root / "S19A/retagged.csv", src["CODAS"]):
        tag = r["Tag"].removeprefix("sw")
        if r["codaNUM2018"] in dates:
            tags[tag].add(dates[r["codaNUM2018"]])
        n = int(r["nClicks"])
        gaps = tuple(Fraction(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41)))
        role = {"0.0": 1, "1.0": 2, "": None}[r["Focal"]]
        key = (tag, round(Fraction(r["TsTo"]) * src["PS"]), int(Fraction(r["Whale"])), role)
        rows.append((key, n, gaps))
    assert len(rows) == len(set(x for x, n, g in rows)) == 3933
    blocks = defaultdict(list)
    for x, n, g in rows:
        day, = tags[x[0]]
        blocks[day, n].append((x, g))
    return set().union(*(conflicts(block) for block in blocks.values()))


def restrict(items, bad):
    kept = []
    for (day, tag, _), seq, _ in items:
        marks = [(t, n, r) for t, n, r in seq if (tag, t, n, r) not in bad]
        if marks:
            a = {n for _, n, r in marks if r == 1}
            b = {n for _, n, r in marks if r == 2}
            choices = list(b) + sorted(a) if b else [None]
            kept.append((day, marks, choices))
    return kept


def run(root):
    source = src["sections"](root, keyed=True)
    bad = screen(root)
    panels = {k: restrict(v, bad) for k, v in source.items()}
    for k, items in panels.items():
        assert len({d for d, _, _ in items}) == 7
        print(k, len(items), sum(len(seq) for _, seq, _ in items),
              sum(len(c) > 1 for _, _, c in items))
    train = [(d, ep) for d, seq, c in panels["dev"] for ep in src["episodes"](seq, c[0], 1)]
    print("screened rows across all tags", len(bad), "training issues", sum(len(e) for d, e in train))
    fits = roles["model"]["train"](train, 1)
    for panel in ("later", "alt"):
        result = roles["evaluate_panel"](fits, panels[panel], 1)
        print(json.dumps(dict(panel=panel, **result), allow_nan=False))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and --test or a data folder")
    if sys.argv[1:] == ["--test"]:
        x, y = ("one", 2), ("two", 1)
        assert conflicts([(x, (0,)), (y, (Fraction(2, 1000),))]) == {x, y}
        assert not conflicts([(x, (0,)), (y, (Fraction(21, 10000),))])
        assert not conflicts([(x, (0,)), (("one", 1), (0,))])
        print("Inclusive gap and distinct tag checks passed")
    else:
        run(Path(sys.argv[1]))
