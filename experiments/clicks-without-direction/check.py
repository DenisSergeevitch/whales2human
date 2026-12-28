"""T-3557. Independent reconstruction. No imports from score.py or T-2648.

Read deployments from the written plan and compare every score difference.
Run the verified scorer first to create the external CSV.
"""

import csv
import hashlib
import itertools
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse_plan(table, folder):
    text = (ROOT / "plan.md").read_text(encoding="utf-8")
    manifest = (ROOT.parent / "behaviour-labels" / "inputs.sha256").read_bytes()
    check(hashlib.sha256(manifest.replace(b"\r\n", b"\n")).hexdigest() in text, "pins")
    with table.open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() in text, table.name)
    days = []
    by_name, files = {}, {}
    for line in text.splitlines():
        if line.startswith("| 20"):
            _, _, kind, first, second, delta, _ = map(str.strip, line.split("|"))
            items = {}
            for entry in (first, second):
                if entry == "—":
                    continue
                tag, span = entry.split()
                bounds = tuple(map(int, span.split("–")))
                if kind == "O":
                    days.append(({tag: bounds}, 0.0))
                else:
                    items[tag] = bounds
                path = next(folder.glob(tag + "prh*.mat"))
                with path.open("rb") as f:
                    digest = hashlib.file_digest(f, "sha256").hexdigest()
                check((digest + "  " + path.name).encode() in manifest.splitlines(), path.name)
                files[tag] = path
                by_name[tag if tag != "sw16_134a" else "sw16_134ad"] = tag
            if items:
                days.append((items, float(delta)))
    check(len(files) == 22 and len(days) == 17, "Plan table")
    marks = {t: set() for t in files}
    with table.open(encoding="ascii", newline="") as f:
        records = csv.reader(f, delimiter=" ", skipinitialspace=True)
        next(records)
        for _, when, who, _ in records:
            if who in by_name:
                marks[by_name[who]].add(float(when))
    return days, files, {tag: sorted(rows) for tag, rows in marks.items()}


def near(first, second):
    hits = set()
    for i, t in enumerate(first[:-4]):
        x = first[i : i + 5]
        dx = [b - a for a, b in itertools.pairwise(x)]
        if min(dx) <= 0.2:
            continue
        j = bisect_left(second, t - 3)
        while j + 4 < len(second) and second[j] < t + 3:
            y = second[j : j + 5]
            if all(abs((b - a) - g) < 0.002 for (a, b), g in zip(itertools.pairwise(y), dx)):
                hits.update((a, b - a) for a, b in zip(x, y))
            j += 1
    chains = []
    for t, d in sorted(hits):
        choices = [
            k for k, (_, end, lag, _) in enumerate(chains) if t - end <= 60 and abs(d - lag) < 0.02
        ]
        if choices:
            k = max(choices)
            start, _, _, n = chains[k]
            chains[k] = (start, t, d, n + 1)
        else:
            chains.append((t, t, d, 1))
    return [(lo - 60, hi + 60) for lo, hi, _, n in chains if n >= 12]


def scan(bounds, offset, marks):
    tags = list(bounds)
    times = {t: [k + (offset if j else 0) for k in marks[t]] for j, t in enumerate(tags)}
    spans = near(*times.values()) if offset else []
    limits = []
    for j, t in enumerate(tags):
        start, stop = bounds[t]
        limits.append((start + j * offset, stop + j * offset + (11.23 if t == "sw15_091a" else 0)))
    center = (max(a for a, _ in limits) + min(b for _, b in limits)) / 2
    halves = {t: [[], []] for t in tags}
    for t in tags:
        run = []
        for mark in times[t]:
            if run and not 0.25 <= mark - run[-1] <= 1.5:
                run = []
            run.append(mark)
            if len(run) < 48:
                continue
            block, run = run, []
            if not (block[47] < center - 60 or block[0] > center + 60):
                continue
            if any(not (block[0] > end or block[47] < start) for start, end in spans):
                continue
            if "sw15_091a" in tags and not (block[47] < 6414 or block[0] > 6461.23):
                continue
            native = {}
            for j, name in enumerate(tags):
                shift = j * offset + (11.23 if name == "sw15_091a" and block[0] > 6443.23 else 0)
                low, high = bounds[name]
                if block[0] - shift < low + 48 or block[47] - shift > high - 48:
                    break
                native[name] = np.asarray(block) - shift
            else:
                halves[t][int(block[0] > center)].append(native)
    return halves


def signals(path, tag, interval, pair):
    item = loadmat(path, variable_names=["A", "M", "fs"])
    fs = item["fs"].item()
    check(fs == (12.5 if tag == "sw16_134a" else 10), tag)
    a, m = [np.asarray(item[k], dtype=float) for k in "AM"]
    r, h = [np.sqrt((v * v).sum(axis=1)) for v in (a, m)]
    direction = a / r[:, None]
    yield "A", a, fs
    yield "direction", direction, fs
    yield "length", r[:, None], fs
    yield "field", h[:, None], fs
    if pair:
        return
    yield "M", m, fs
    if tag in ("sw14_106b", "sw14_114b"):
        m[:, 0] *= -1
    yield "cosine", (a * m).sum(axis=1, keepdims=True) / (r * h)[:, None], fs
    x, y, z = direction.T
    zmat = np.array([x * y, x * z, y * z, x * x, y * y, x, y, z, np.ones_like(x)]).T
    fit = slice(math.ceil((interval[0] + 48) * fs), math.ceil((sum(interval) * 0.5 - 60) * fs))
    q, upper = np.linalg.qr(zmat[fit])
    beta = np.linalg.solve(upper, q.T @ r[fit])
    yield "residual", (r - zmat @ beta)[:, None], fs


def block_vectors(arr, fs, times, shifts):
    stencil = arr[2:] + arr[:-2] - 2 * arr[1:-1]
    pos = (times[:, None, :] + np.asarray(shifts)[None, :, None]) * fs
    query = pos[..., None] + np.arange(-2, 3)
    check(query.min() >= 1 and query.max() <= len(stencil), "Range")
    grid = np.arange(1, len(arr) - 1)
    # Component first, reverse the five positions. An orthogonal reindexing.
    f = np.concatenate([np.interp(query[..., ::-1], grid, col) for col in stencil.T], axis=3)
    amount = np.sqrt((f * f).sum(axis=3, keepdims=True))
    amount[amount == 0] = 1
    return (f / amount).sum(axis=2) / 48


def train(blocks):
    samples = blocks[:, 0] - 0.5 * blocks[:, 1] - 0.5 * blocks[:, 2]
    avg = samples.mean(axis=0)
    x = (samples - avg) / math.sqrt(len(samples))
    ridge = math.sqrt(0.1 * np.sum(x * x) / x.shape[1])
    design = np.concatenate((x, np.identity(x.shape[1]) * ridge))
    upper = np.linalg.qr(design, mode="r")
    whitened = np.linalg.solve(upper.T, avg)
    return np.linalg.solve(upper, whitened / np.linalg.norm(whitened))


def compare_day(bounds, halves, files):
    tags = list(bounds)
    usable = [s for s in (0, 1) if min(len(halves[t][s]) for t in tags) >= 20]
    check(usable == ([1] if "sw15_078a" in tags else [0, 1]), tags)
    pair = len(tags) > 1
    for side in [0, 1] if pair else [1]:
        if 1 - side not in usable:
            continue
        forecasts = [(t, row) for t in tags for row in halves[t][side]]
        owners = np.array([t for t, _ in forecasts])
        clocks = {}
        for tag in tags:
            teach = np.array([row[tag] for row in halves[tag][1 - side]])
            test = np.array([row[tag] for _, row in forecasts])
            reverse = test[:, 0:1] + (test[:, -1:] - test[:, ::-1])
            reverse[:, (0, 47)] = test[:, (0, 47)]
            local = test.copy()
            for k in range(1, 47, 2):
                local[:, k] = test[:, k - 1] + (test[:, k + 1] - test[:, k])
            for key, arr, fs in signals(files[tag], tag, bounds[tag], pair):
                shifts = [0, -17, 17]
                if pair:
                    shifts += [-0.25, 0.25]
                    if key in ("length", "A"):
                        shifts += [-1, 1]
                weight = train(block_vectors(arr, fs, teach, shifts[:3]))
                real = block_vectors(arr, fs, test, shifts) @ weight
                rev = block_vectors(arr, fs, reverse, shifts[:3]) @ weight
                if pair:
                    clocks[tag, key] = (real, real[:, :3] - rev)
                else:
                    swapped = block_vectors(arr, fs, local, shifts) @ weight
                    yield "order", key, tag, side, real - rev
                    yield "adjacent", key, tag, side, real - swapped
        if pair:
            for (tag, key), (a, ar) in clocks.items():
                ix = owners == tag
                other = tags[1 - tags.index(tag)]
                b, br = clocks[other, key]
                same = a[ix].copy()
                same[:, 5:] = same[:, 0:1]
                yield "list", key, tag, side, same - b[ix]
                yield "listed", key, tag, side, ar[ix]
                yield "other", key, tag, side, br[ix]


def main(table, folder, path):
    days, files, marks = parse_plan(table, folder)
    reference = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        for task, key, tag, side, k, *scores in reader:
            name = task, key, tag, int(side), int(k)
            check(name not in reference, "Duplicate case")
            reference[name] = np.asarray(scores, dtype=float)
    done, checks, claims = Counter(), Counter(), defaultdict(lambda: defaultdict(list))
    worst = 0.0
    for bounds, offset in days:
        halves = scan(bounds, offset, marks)
        print(" | ".join(f"{tag} {len(a)} {len(b)}" for tag, (a, b) in halves.items()))
        for task, key, tag, side, matrix in compare_day(bounds, halves, files):
            for row in matrix:
                short = tag[5:]
                done[task, key, short] += 1
                name = (task, key, short, side, done[task, key, short])
                target = reference.pop(name)
                check(row.shape == target.shape and np.isfinite(row).all(), name)
                check(np.array_equal(np.sign(row), np.sign(target)), name)
                worst = max(worst, max(abs(row - target)))
                checks[task] += len(row)
                if short != "078a" and task in ("order", "list"):
                    credits = [1.0 if x > 0 else 0.0 if x < 0 else 0.5 for x in row[:3]]
                    claims[task, key][short].append((credits[0], sum(credits[1:]) / 2))
    check(not reference and worst < 1e-6, "Margin mismatch")
    print("case rows", sum(done.values()), "decisions", sum(checks.values()), "differences", 0)
    print("comparisons by task", sorted(checks.items()))
    print("largest absolute margin difference", format(worst, ".3g"))
    for (task, key), scores in sorted(claims.items()):
        days = defaultdict(list)
        count = correct = 0
        for tag, rows in scores.items():
            days[tag[:3]].append(np.mean(rows, axis=0))
            count += len(rows)
            correct += sum(x for x, _ in rows)
        real, shifted = np.mean([np.mean(v, axis=0) for v in days.values()], axis=0)
        print(task, key, f"{correct:g}", count, f"{real:.8f}", f"{shifted:.8f}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
