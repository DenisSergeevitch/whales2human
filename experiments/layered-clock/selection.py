"""Post-score comparisons among shared recording conditions. No additional audio."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from acoustic import features, assess, slice4
from slices import centres, digest
from outside_data import requested
from study import load


def locations():
    all_marks = defaultdict(list)
    for k in ("", "zero-"):
        file = HERE.parent / f"s09-3of4-pace-{k}clicks.tsv"
        with file.open() as src:
            for r in csv.DictReader(src, delimiter="\t"):
                columns = [r[f"tau_{s}_ms"] for s in "ABCD"]
                if r["is_3of4"] != "0" or not all(columns):
                    continue
                start = int(r["seg_start"]) * 10**6 + round(F(r["t_rel_s"]) * 10**6)
                times = tuple(start + round(F(v) * 1000) for v in columns)
                all_marks[r["file"]].append(times)
    return all_marks


def comparisons(rows, selected, covered, split):
    cells = defaultdict(lambda: [[], []])
    for i in selected:
        cells[(rows[i].day, split(i))][int(not rows[i].parent)].append(i)
    valid = defaultdict(list)
    sizes = [0, 0]
    for (day, _key), both in cells.items():
        if all(both):
            a, b = [F(sum(covered[i] for i in part), len(part)) for part in both]
            valid[day].append(a - b)
            for j in range(2):
                sizes[j] += len(both[j])
    mean = lambda z: sum(z, F(0)) / len(z)
    dates = {k: mean(v) for k, v in sorted(valid.items())}
    return dict(
        used=sizes,
        unsupported=[47 - sizes[0], 111 - sizes[1]],
        matched_cells=sum(len(v) for v in valid.values()),
        cell_signs=dict(
            Counter(
                "higher" if x > 0 else "lower" if x < 0 else "tie"
                for v in valid.values()
                for x in v
            )
        ),
        by_day={k: round(float(100 * y), 6) for k, y in dates.items()},
        overall=round(float(100 * mean(list(dates.values()))), 6) if dates else None,
    )


def matched(rows, covered):
    used = set()
    keep = [[], []]
    for i, r in enumerate(rows):
        if used.isdisjoint(r.keys):
            used.update(r.keys)
            if r.strict:
                keep[int(not r.parent)].append(i)
    edges = []
    for i in keep[0]:
        for j in keep[1]:
            a, b = rows[i], rows[j]
            if a.group[0] != b.group[0]:
                continue
            ref = "ABCD".index(a.group[0][-1])
            t = abs(a.times[0][ref] - b.times[0][ref])
            duration = lambda s: s.times[1][ref] - s.times[0][ref]
            g = abs(duration(a) - duration(b))
            if t <= 60000000 and g <= 10000:
                edges.append((t, g, i, j))
    matched = set()
    daily = defaultdict(Counter)
    for _t, _g, i, j in sorted(edges):
        if i in matched or j in matched:
            continue
        matched.update([i, j])
        result = {
            (True, True): "both",
            (False, False): "neither",
            (True, False): "only_parent",
            (False, True): "only_other",
        }[covered[i], covered[j]]
        daily[rows[i].day][result] += 1
    return dict(
        total=len(matched) // 2,
        by_date=dict(daily),
        remaining=[len(x) - len(matched) // 2 for x in keep],
    )


def signal(root, k, verify=False):
    a = features(slice4(root, *k))
    f = assess(*a)
    level = bool(sum(z >= 3 for z in a[0][1:]) >= 2)
    coherent = any(x >= 0.55 for x in a[1][:3])
    top = sum(int(a[0][0] >= cut) for cut in (3, 10**0.65))
    if verify:
        from check_audio import block, independent

        decisions, v, e = independent(block(root, *k))
        assert decisions == f and level == (sum(z >= 3 for z in v[1:]) >= 2)
        assert coherent == any(value >= 0.55 for (i, j), value in e.items() if i != 0)
        assert top == sum(int(v[0] >= cut) for cut in (3, 10**0.65))
    return f["sides"], level, coherent, top


def analyse(rows, root, verify=False):
    v = {i for i, r in enumerate(rows) if r.strict}
    panel = locations()
    measurements = {
        q: signal(root, q, verify) for q in sorted({c for i in v for c in centres(rows[i])})
    }
    mark = defaultdict(Counter)
    hit = {}
    strength = {}
    shifts = []
    for i in sorted(v):
        r = rows[i]
        keys = list(centres(r))
        data = [measurements[q] for q in keys]
        hit[i] = all(x[0] for x in data)
        strength[i] = min(x[-1] for x in data)
        name = "original" if r.parent else "other"
        for j, col in enumerate(["full", "level", "coherent"]):
            mark[name][col + "_pairs"] += int(all(z[j] for z in data))
            for k, d in zip(keys, data):
                slot = "ref" if k[1] == r.group[0][-1] else "other"
                mark[name][col + "_" + slot] += int(d[j])
        for delta in [-13700, 13700]:
            if all(
                assess(*features(slice4(root, key, s, n + delta)))["sides"] for key, s, n in keys
            ):
                loc = r.group[0][3]
                counts = []
                for t in range(2):
                    aim = [(n + delta - 25) * 10 for _, _, n in keys[t::2]]
                    counts.append(
                        sum(all(abs(y - z) <= 1500 for y, z in zip(aim, x)) for x in panel[loc])
                    )
                shifts.append(dict(group=name, delta_ms=delta // 100, counts=counts))
    assert mark["original"]["full_pairs"] == 8 and mark["other"]["full_pairs"] == 46
    return dict(
        file=comparisons(rows, v, hit, lambda i: rows[i].group[0][3]),
        segment=comparisons(rows, v, hit, lambda i: rows[i].group[0]),
        tracks=comparisons(rows, v, hit, lambda i: rows[i].group),
        top_level=comparisons(rows, v, hit, lambda i: (rows[i].group[0], strength[i])),
        nearby=matched(rows, hit),
        marks=dict(mark),
        shifted=shifts,
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (5, 6):
        raise SystemExit("selection.py PARENT NAVIGATION AUDIO EXTERNAL_JSON [--verify]")
    p, n, w, o = map(Path, sys.argv[1:5])
    if o.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Use new output outside checkout")
    rows = load(p, n)
    if digest(requested(rows), w) != (
        3368,
        "42bbcce29370ef4f18f0d6cc1306aaf703a039fa88c55fec3ded8c57208e8f00",
    ):
        raise ValueError("Check complete audio input")
    result = analyse(rows, w, sys.argv[5:] == ["--verify"])
    with o.open("x") as f:
        f.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print("Within segments", result["segment"])
    print("Matched", result["nearby"])
