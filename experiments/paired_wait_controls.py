"""Descriptive stress tests for paired_wait.py. CPython 3.13, standard library."""
from collections import Counter, defaultdict
from itertools import permutations, product
from math import fsum
from pathlib import Path
from random import Random
import json
import runpy
import sys


def load(root):
    calls = base["annotations"](root)
    known = {c.line:c for group in calls.values() for c in group}
    days, halves = {}, set()
    for day, a, b, _ in base["PAIRS"]:
        rows, side, _ = base["panel"](calls[a], calls[b],
                                   {t:base["pressure"](root, t) for t in (a, b)})
        days[day] = rows
        halves.update(side)
    assert len(halves) == 78
    return days, known, halves


def strata(days, known, halves, outcome):
    buckets = defaultdict(list)
    for day, rows in days.items():
        by_wait = defaultdict(list)
        for r in rows:
            by_wait[r.origin].append(r.y)
        for i, v in sorted(by_wait.items()):
            key = (day, known[i].tag)
            if outcome:
                key += (len(v), sum(v))
            buckets[key].append(i)
    return [(v, len(halves.intersection(v))) for v in buckets.values()]


def score(days, counts, train_half):
    # All test weights remain the same for both fits on the same resample.
    by_day = []
    for day, test in days.items():
        train = [r for d, v in days.items() if d != day for r in v if counts[r.origin]]
        mass = [counts[r.origin]*(1 if r.origin in train_half else 2) for r in train]
        models = [base["fit"](train, w, mass=mass) for w in (6, 9)]
        vals = list(base["predict"](test, models))
        n = sum(counts[i] for i in {r.origin for r in test})
        by_day.append([fsum(counts[r.origin]*v for r, v in zip(test, col, strict=True))/n
                       for col in zip(*vals, strict=True)])
    return [fsum(v)/len(days) for v in zip(*by_day, strict=True)]


def record(k, left, right, **extra):
    return dict(draw=k, original=left[4], altered=right[4], delta=right[4]-left[4],
                warning=right[3], own_change=left[0]-right[0],
                full_warn_change=left[1]-left[3]-right[1]+right[3], **extra)


def run(root, mode, n):
    days, known, halves = load(root)
    unit = {r.origin:1 for rows in days.values() for r in rows}
    left = score(days, unit, set())
    right = score(days, unit, halves)
    assert len(unit) == 337 and abs(left[4]-.000322846) < 1e-9 and abs(right[4]+.007849342) < 1e-9
    yield record(0, left, right)
    if mode in ("tag", "bin"):
        cells = strata(days, known, halves, mode == "bin")
        mobile = sum(len(v) for v, m in cells if 0 < m < len(v))
        movable = sum(m for v, m in cells if 0 < m < len(v))
        capacity = sum(min(m, len(v)-m) for v, m in cells)
        for k in range(1, n+1):
            rng = Random("paired-wait-v1/"+mode+"/"+str(k))
            fake = {i for v, m in cells for i in rng.sample(v, m)}
            assert len(fake) == 78
            yield record(k, left, score(days, unit, fake), mobile=mobile, movable=movable,
                         capacity=capacity, overlap=len(fake & halves))
        return
    if mode == "delete":
        for sec in (30, 10, 60):
            groups = {d:base["groups"](known, {r.origin for r in v}, sec) for d, v in days.items()}
            for day, blocks in groups.items():
                for j, block in enumerate(blocks, 1):
                    counts = dict(unit)
                    for i in block:
                        counts[i] = 0
                    yield record(j, score(days, counts, set()), score(days, counts, halves),
                                 day=day, gap=sec, size=len(block), paired=len(halves.intersection(block)))
        return
    assert mode in ("10", "30", "60")
    groups = {d:base["groups"](known, {r.origin for r in v}, int(mode)) for d, v in days.items()}
    for k in range(1, n+1):
        rng = Random("paired-wait-v1/"+mode+"/"+str(k))
        counts = Counter(i for blocks in groups.values() for _ in blocks
                         for i in rng.choice(blocks))
        yield record(k, score(days, counts, set()), score(days, counts, halves),
                     half_count=sum(counts[i] for i in halves))


def summarize(rows, observed):
    size = len(rows)
    delta = sorted(r["delta"] for r in rows)
    limits = [delta[0], delta[size//40], delta[size//2], delta[-1-size//40], delta[-1]]
    info = dict(count=size, min_q025_median_q975_max=limits,
                negative=sum(v < 0 for v in delta),
                at_or_below=sum(v <= observed for v in delta),
                original_wins=sum(r["original"] > 0 for r in rows),
                altered_wins=sum(r["altered"] > 0 for r in rows),
                win_to_loss=sum(r["original"] > 0 > r["altered"] for r in rows),
                loss_to_win=sum(r["original"] < 0 < r["altered"] for r in rows),
                positive_warning=sum(r["warning"] > 0 for r in rows))
    if "movable" in rows[0]:
        info.update(capacity=rows[0]["capacity"], movable=rows[0]["movable"], mobile=rows[0]["mobile"],
                    mean_overlap=fsum(r["overlap"] for r in rows)/size)
    return info


def variants(days, known, paired, held, active):
    labels = {}
    counts = defaultdict(list)
    for d, rows in days.items():
        if d != held:
            for r in rows:
                labels[r.origin] = d
                counts[r.origin].append(r.y)
    weights = {i: .5 if i in paired else 1. for i in labels}
    for bits in product((0, 1), repeat=len(active)):
        chosen = {d for d, b in zip(active, bits) if b}
        yield "".join(map(str, bits)), {i: weights[i] if d in chosen else 1.
                                       for i, d in labels.items()}
    for level in ("pool", "date", "tag", "bin"):
        cells = defaultdict(list)
        for i, d in labels.items():
            key = dict(pool=None, date=d, tag=known[i].tag,
                       bin=(known[i].tag, len(counts[i]), sum(counts[i])))[level]
            cells[key].append(i)
        for unit in ("wait", "tick"):
            constant, restored = {}, {}
            for ids in cells.values():
                n = {i: 1 if unit == "wait" else len(counts[i]) for i in ids}
                factor = fsum(n[i]*weights[i] for i in ids)/sum(n.values())
                for i in ids:
                    constant[i] = factor
                    restored[i] = weights[i]/factor
            if unit == "wait" or level in ("pool", "date"):
                yield level+"_"+unit, constant
            if level in ("pool", "date"):
                yield level+"_"+unit+"_restored", restored


def mix(root):
    days, known, paired = load(root)
    active = [d for d, rows in days.items() if any(r.origin in paired for r in rows)]
    assert len(active) == 3
    results = defaultdict(list)
    for held, test in days.items():
        train = [r for d, v in days.items() if d != held for r in v]
        n = len({r.origin for r in test})
        for name, weights in variants(days, known, paired, held, active):
            mass = [2*weights[r.origin] for r in train]
            models = [base["fit"](train, width, mass=mass) for width in (6, 9)]
            cols = zip(*base["predict"](test, models))
            values = [fsum(col)/n for col in cols]
            results[name].append(values)
            yield dict(name=name, held=held, values=values)
    gains = {}
    for name, rows in results.items():
        means = [fsum(col)/len(days) for col in zip(*rows)]
        gains[name] = means[4]
        yield dict(name=name, values=means)
    assert abs(gains["000"]-.000322846)<1e-9 and abs(gains["111"]+.007849342)<1e-9
    shifts = defaultdict(list)
    for order in permutations(range(3)):
        bits = ["0"]*3
        previous = gains["000"]
        for j in order:
            bits[j] = "1"
            current = gains["".join(bits)]
            shifts[active[j]].append(current-previous)
            previous = current
    out = {k: fsum(v)/6 for k, v in shifts.items()}
    assert abs(fsum(out.values())-gains["111"]+gains["000"]) < 1e-11
    yield dict(marginal=out)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4 or sys.argv[2] not in ("10", "30", "60", "delete", "tag", "bin", "mix"):
        raise SystemExit("Require assertions and DATA tag|bin|delete|10|30|60|mix DRAWS")
    n = int(sys.argv[3])
    assert n >= 1
    base = runpy.run_path(str(Path(__file__).with_name("paired_wait.py")))
    mode = sys.argv[2]
    if mode == "mix":
        for row in mix(Path(sys.argv[1])):
            print(json.dumps(row, allow_nan=False))
        raise SystemExit(0)
    gen = run(Path(sys.argv[1]), mode, n)
    observed = next(gen)
    print(json.dumps(observed, allow_nan=False), flush=True)
    records = list(gen)
    for gap in ((30, 10, 60) if mode == "delete" else (None,)):
        rows = [r for r in records if r.get("gap") == gap]
        result = summarize(rows, observed["delta"])
        print(json.dumps(dict(mode=mode, gap=gap, **result), allow_nan=False))
