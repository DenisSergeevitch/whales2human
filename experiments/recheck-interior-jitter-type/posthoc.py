"""Post hoc contrasts and stress widths for the fixed primary cohort."""
import argparse
import importlib.util
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import random


def load_score():
    spec = importlib.util.spec_from_file_location("jitter_score", Path(__file__).with_name("score.py"))
    module = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def interval(cases, contrast):
    days = defaultdict(list)
    for case in cases:
        days[case["date"]].append(contrast(list(map(float, map(Fraction, case["retention"])))))
    years = defaultdict(list)
    for day, values in sorted(days.items()):
        years[day[:4]].append(sum(values) / len(values))
    blocks = [(sum(values), len(values)) for _, values in sorted(years.items())]
    rng = random.Random(782)
    draws = []
    for _ in range(10_000):
        selected = [blocks[rng.randrange(len(blocks))] for _ in blocks]
        draws.append(sum(x for x, _ in selected) / sum(n for _, n in selected))
    draws.sort()
    return [draws[249], draws[9749]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8"))["cases"]
    primary = [c for c in cases if c["clean"] and c["original"] == c["target"]]
    score = load_score()
    rows = score.read(args.source, {})
    fits = {(area, year): score.fit(rows, area, year)[0]
            for area, year in sorted({(r.area, r.day.year) for r in rows})}
    ids = {c["row"] for c in primary}
    by_id = {r.number: r for r in rows}
    widths = {}
    for ms in (5, 10, 20):
        changed = []
        for number in sorted(ids):
            r = by_id[number]
            centers = fits[r.area, r.day.year]
            values = [score.retention(centers, r.label, r.gaps, axis) for axis in score.AXES] if ms == 10 else None
            if ms != 10:
                old = score.LIMIT
                try:
                    score.LIMIT = Fraction(ms, 1000)
                    values = [score.retention(centers, r.label, r.gaps, axis) for axis in score.AXES]
                finally:
                    score.LIMIT = old
            changed.append({"date": r.day.isoformat(), "retention": list(map(str, values))})
        daily = defaultdict(list)
        for c in changed:
            a, b, j = map(Fraction, c["retention"])
            daily[c["date"]].append((a + b) / 2 - j)
        gain = sum(sum(v) / len(v) for v in daily.values()) / len(daily)
        widths[str(ms)] = {"gain": float(gain),
                           "interval": interval(changed, lambda v: (v[0] + v[1]) / 2 - v[2])}
    print(json.dumps({"post_hoc": True, "second_minus_joint": interval(primary, lambda v: v[0] - v[2]),
                      "third_minus_joint": interval(primary, lambda v: v[1] - v[2]),
                      "width_ms": widths}, indent=2))


if __name__ == "__main__":
    main()
