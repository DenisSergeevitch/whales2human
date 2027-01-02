"""T-1627 follow-up. Search for eight marks with other detections between them."""
import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

SOURCE_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PARENT_SHA = "5d7929cd724c7781efaf345c3ca3c47f43b48ddfabdeb86b7dd35aebc5702b6c"
TOL = .002


def inputs(path):
    parent = Path(__file__).resolve().parents[1] / "broken_clocks.py"
    if hashlib.sha256(parent.read_bytes()).hexdigest() != PARENT_SHA:
        raise ValueError("Use the T-1627 version at bd0fae907")
    old = SimpleNamespace(**run_path(str(parent)))
    wanted = set(old.DAYS + ["sw03_253", "sw14_119"])
    stamps = defaultdict(set)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SOURCE_SHA:
            raise ValueError("Unexpected clall.txt")
        f.seek(0)
        next(f)
        for line in f:
            _, t, name, _ = line.split()
            tag = name[1:-1].decode()
            if tag[:8] in wanted:
                stamps[tag].add(float(t))
    return old, {tag: np.array(sorted(v)) for tag, v in stamps.items()}


def extended(source, y):
    """Index three relative times, then exhaust all valid continuations."""
    anchors, elapsed = source
    tree = cKDTree(elapsed[:, :3])
    for steps in product((1, 2, 3), repeat=3):
        path = np.cumsum((0, *steps))
        indices = np.arange(len(y) - path[-1])[:, None] + path
        times = y[indices]
        gaps = np.diff(times, axis=1)
        valid = ((gaps >= .1) & (gaps <= 2)).all(axis=1)
        times = times[valid]
        choices = cKDTree(times[:, 1:] - times[:, :1])
        hit = tree.sparse_distance_matrix(choices, TOL, p=np.inf, output_type="ndarray")
        x, seq = hit["i"], indices[valid][hit["j"]]
        for j in range(3, 7):
            if not len(x):
                break
            nxt = seq[:, -1:] + np.arange(1, 4)
            inside = nxt < len(y)
            t = y[np.minimum(nxt, len(y)-1)]
            delta = t - y[seq[:, -1:]]
            error = t - y[seq[:, :1]] - elapsed[x, j, None]
            keep = inside & (delta >= .1) & (delta <= 2) & (abs(error) <= TOL)
            i, k = np.nonzero(keep)
            x, seq = x[i], np.column_stack((seq[i], nxt[i, k]))
        if len(x):
            valid = np.diff(y[seq], axis=1).std(axis=1) > .025
            yield from zip(anchors[x[valid]].tolist(), seq[valid, 0].tolist())


def separated(minutes):
    keep = []
    for m in sorted(set(minutes)):
        if not keep or m >= keep[-1] + 2:
            keep.append(m)
    return keep


def peak(hits, x, y):
    entries = sorted((x[i] - y[j], int(x[i] // 60)) for i, j in hits)
    best, edge = 0, None
    for start, (low, _) in enumerate(entries):
        minutes = []
        for k in range(start, len(entries)):
            if entries[k][0] - low > 2:
                break
            minutes.append(entries[k][1])
        n = len(separated(minutes))
        if n > best:
            best, edge = n, low
    return best, None if edge is None else float(edge)


def score(old, x, y, collect=None):
    a, b = old.windows(x, 8), old.windows(y, 8)
    exact = set(old.matches(a, b, False))
    base = exact | set(old.matches(a, old.windows(y, 7), True))
    base.update((j, i) for i, j in old.matches(b, old.windows(x, 7), True))
    all_hits = base | set(extended(a, y))
    all_hits.update((j, i) for i, j in extended(b, x))
    if collect is not None:
        collect.update(all_hits)
    return len(exact), len(base), len(all_hits), peak(base, x, y), peak(all_hits, x, y)


def plant(old, x, y, seed, minimum=3):
    """Same 32 marks on a cleared background and on the intact one."""
    rng = np.random.default_rng(seed)
    starts, _ = old.windows(x, 8)
    center = (x[0] + x[-1])/2 - (y[0] + y[-1])/2
    span = min(np.ptp(x), np.ptp(y))
    for _ in range(40):
        lag = center + rng.uniform(-.25, .25) * span
        first, end = x[starts] - lag, x[starts+7] - lag
        inner = np.searchsorted(y, end) - np.searchsorted(y, first, side="right")
        ok = starts[(first >= y[0]) & (end <= y[-1]) & (inner >= minimum)]
        minutes = (x[ok] // 60).astype(int)
        valid = separated(minutes)
        if len(valid) >= 4:
            break
    else:
        return None
    indices = [rng.choice(ok[minutes == valid[j*(len(valid)-1)//3]]) for j in range(4)]
    target = x[np.array(indices)[:, None] + np.arange(8)] - lag
    added = (target + rng.normal(0, .0005, target.shape)).ravel()
    keep = np.ones(len(y), bool)
    for a in target:
        keep &= (y < a[0] - .05) | (y > a[-1] + .05)
    return lag, np.union1d(y[keep], added), np.union1d(y, added), indices, added.reshape(4, 8)


def recover(result, expected):
    return [int(n >= 3 and abs(edge - expected) <= 2) for n, edge in result[-2:]]


def slow_gap_screen(t):
    short = np.diff(t) <= .25
    return t[~(np.r_[False, short] | np.r_[short, False])]


def diagnose(old, x, y, index, counts, occupancy):
    lag, _, union, starts, copied = plant(old, x, y, 352600 + index)
    hits = set()
    result = score(old, x, union, hits)
    paths = []
    for i, actual in zip(starts, copied):
        intended = x[i:i+8]
        positions = np.searchsorted(union, actual)
        gaps = np.diff(actual)
        if max(abs((intended - intended[0]) - (actual - actual[0]))) > TOL:
            reason = "time"
        elif min(gaps) < .1 or max(gaps) > 2 or gaps.std() <= .025:
            reason = "shape"
        elif max(np.diff(positions)) > 3:
            reason = "crowded"
        else:
            reason = "ok"
            if (i, positions[0]) not in hits:
                raise ValueError("Admissible direct path missed")
        counts[reason] += 1
        paths.append(reason)
        if reason != "ok" and any(k == i and abs(x[k]-union[j]-lag) <= 2 for k, j in hits):
            counts["other_path_at_same_origin"] += 1
    trial = plant(old, x, y, 352600 + index, minimum=0)
    if trial is None:
        print(index, paths, "unselected unsupported")
        return [0] * 4
    shift, replacement, addition, origins, _ = trial
    for i in origins:
        inner = y.searchsorted(x[i+7] - shift) - y.searchsorted(x[i] - shift, "right")
        occupancy[min(3, int(inner))] += 1
    wins = recover(score(old, x, replacement), shift) + recover(score(old, x, addition), shift)
    print(index, paths, "support", result[4][0], "unselected hits", *wins, flush=True)
    return wins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clall", type=Path)
    parser.add_argument("--controls-only", action="store_true")
    parser.add_argument("--diagnose", action="store_true", help="post hoc background checks")
    args = parser.parse_args()
    old, stamps = inputs(args.clall)
    tags = lambda day: sorted(k for k in stamps if k[:8] == day)
    if args.diagnose:
        reasons, occupancy = Counter(), Counter()
        wins = [diagnose(old, stamps[tags(d)[0]], stamps[tags(e)[0]], i, reasons, occupancy)
                for i, (d, e) in enumerate(combinations(old.DAYS, 2))]
        print("original paths", dict(reasons))
        print("unselected, original counts (3 means 3+)", dict(sorted(occupancy.items())))
        print("unselected replacement and addition hits (baseline/new)", *np.sum(wins, axis=0))
        return
    control = score(old, *(stamps[k] for k in tags("sw14_119")))
    print("reference: origins exact/baseline/extended, separated minutes and lag")
    print(*control, flush=True)
    if control[0] != 21 or control[3][0] != 3:
        raise ValueError("Check reference against T-1627")
    print("decoys: original origins, baseline/new support, replacement and addition hits (baseline/new)")
    counts = []
    for i, (d, e) in enumerate(combinations(old.DAYS, 2)):
        a, b = tags(d)[0], tags(e)[0]
        x, y = stamps[a], stamps[b]
        blank = score(old, x, y)
        draws = plant(old, x, y, 352600+i)
        hits = [0, 0, 0, 0]
        if draws is not None:
            lag, replacement, addition, _, _ = draws
            hits = recover(score(old, x, replacement), lag) + recover(score(old, x, addition), lag)
        counts.append((d, e, blank[3][0], blank[4][0], draws is not None, *hits))
        print(i, a, b, *blank[:3], blank[3][0], blank[4][0],
              "supported" if draws is not None else "unsupported", *hits, flush=True)
    if max(v[2] for v in counts) != 1:
        raise ValueError("Check different-day baseline against T-1627")
    for omit in [None] + old.DAYS:
        left = [v for v in counts if omit is None or omit not in v[:2]]
        print("omit", omit, "n", len(left), "worst decoy", max(v[3] for v in left),
              "supported/replaced/added", *np.sum([v[4:] for v in left], axis=0), flush=True)
    ref, offset = control[4]
    worst = max(v[3] for v in counts)
    good = (ref >= 3 and abs(offset - 1870) <= 5 and worst < 3
            and sum(v[-1] for v in counts) >= 23
            and sum(v[-1] - v[-2] for v in counts) > 0)
    print("controls pass", good, flush=True)
    if args.controls_only:
        return
    print("real: origins exact/baseline/extended, support before/after, lag if supported")
    for day in [*old.DAYS, "sw03_253"]:
        for a, b in combinations(tags(day), 2):
            x, y = stamps[a], stamps[b]
            exact, n, m, (before, _), (after, edge) = score(old, x, y)
            solves = good and after >= 3 and after > max(before, worst)
            print(a, b, exact, n, m, before, after, f"{edge:.4f}" if solves else "-", flush=True)
            if solves:
                clean = score(old, slow_gap_screen(x), slow_gap_screen(y))
                print("  after removing marks bordering short gaps:", *clean, flush=True)


if __name__ == "__main__":
    main()
