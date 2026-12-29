"""Post-review audit of @abarsegov's joint echo test. See README for assumptions."""

import argparse
from collections import Counter
import csv
from functools import cache
from itertools import permutations
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import duckdb
import numpy as np

import inputs
import paths
import sectors
import witness
from signals import FS, Recorder

C = 1500
DEPTHS = (868, 900)
LIMITS = (20, 5)
RADII = np.arange(5.0, 10001.0, 5.0)
CAP = np.radians(5 - 1e-8)


def key(row):
    return row["phase"], int(row["index"])


def read_window(data, db, meta, changes, row, box, position):
    rec, stamp, t = row["rec"], row["stamp"], row["epoch"]
    assert (stamp[:8], rec, inputs.HEIGHT[rec]) == (box["day"], box["device"], 868)
    sensor = Recorder(data / f"raw/sound/{rec}_{stamp}.flac", meta, changes, rec, stamp)
    points = paths.peaks(db, data, stamp, rec)
    vectors = {round(z[0] * FS): z[1:4] for z in points}
    assert len(vectors) == len(points)
    mark = row["mark"]
    beam = [int(mark[f"late{k}_us"]) for k in range(1, 5)]
    a = sensor.views(round(t * FS), sensor.direction(beam), True)
    target = row["target"][0]
    tick = round(target * FS)
    b = sensor.views(tick, vectors[tick])
    assert a.valid and b.valid and sensor.rapid_sequence(t, beam, float(mark["lasts_s"]))
    timing = a.compare(b, target - t)
    for field in ("A100", "B100", "Z100", "cross100", "ceiling", "min_ms"):
        assert timing[field] == int(box[field])
    pairs = paths.anchors(points, t, row["center"], 868)
    original = witness.check(sensor, a, b, pairs, vectors, target - t, timing["ceiling"] + 52)
    assert not original["central_rail"] and not original["anchor_rails"]
    assert all(float(position[k]) == v for k, v in original.items())
    assert all(original[f"fits{d}"] > 0 for d in DEPTHS)  # Includes the A check at 500 m.
    seen, anchors = [], []
    for i, j, _, _ in pairs:
        direct = sensor.views(i, vectors[i])
        echo = sensor.views(j, vectors[j])
        if direct.valid and echo.valid:
            seen.append(f"{direct.height}/{echo.height}/{(tick - i + 15) // 16 + 1}")
            anchors.append(
                (i, j - i, witness.local(sensor, direct), witness.local(sensor, echo))
            )
    assert seen == box["triplets"].split() and len(seen) == int(box["anchors"])
    assert all(i < tick and 0 < lag * C / FS < 2 * min(DEPTHS) for i, lag, *_ in anchors)
    assert np.all(np.diff([z[0] for z in anchors]) > 0)
    return dict(b=witness.local(sensor, b), anchors=anchors)


def recover(data):
    root = inputs.verify(data)
    metadata = root / "raw/experiments/whale-minutes"
    meta = {r["recorder"]: r for r in inputs.table(metadata / "recorders.csv")}
    changes = inputs.table(metadata / "moved.csv")
    boxes = [r for r in inputs.table(HERE / "boxes.csv") if r["passed"] == "1"]
    positions = {key(r): r for r in inputs.table(HERE / "positions.csv")}
    panel, _ = sectors.roster(root, sectors.inventory(root)[0])
    by_key = {key(r): r for r in panel}
    assert len(panel) == len(by_key) and len(boxes) == len({key(r) for r in boxes}) == 12
    selected = [by_key[key(r)] for r in boxes]
    assert len({r["mark"]["buzz"] for r in selected}) == 12
    assert len({(r["rec"], r["stamp"]) for r in selected}) == 9
    assert len({r["stamp"][:8] for r in selected}) == 6
    with duckdb.connect(":memory:", config=sectors.CFG) as db:
        for box in sorted(boxes, key=key):
            row = by_key[key(box)]
            yield box, read_window(root, db, meta, changes, row, box, positions[key(box)])


def caps(readings, reference, elevation):
    """Intersect three caps by half-angle distance. Only readings are in degrees."""
    az, el = np.moveaxis(np.radians(readings), -1, 0)
    center = (az - reference + np.pi) % (2 * np.pi) - np.pi
    # Data-specific unwrap guard. These caps are far from both poles and the cut.
    assert np.abs(center).max() < np.pi / 4 and np.abs(el).max() < np.pi / 3
    e = elevation[..., None]
    room = np.sin(CAP / 2) ** 2 - np.sin((e - el) / 2) ** 2
    width = 2 * np.arcsin(np.sqrt(np.clip(room / (np.cos(e) * np.cos(el)), 0, 1)))
    low = np.where(room >= 0, center - width, np.inf)
    return low.max(axis=-1), (center + width).min(axis=-1)


def geometry(window, depth):
    times, delays, direct, echo = zip(*window["anchors"])
    radius = RADII[:, None]
    excess = np.array(delays) * C / FS
    # Reflected minus direct distance decreases with height above the recorder.
    low = np.zeros((len(radius), len(times)))
    high = low + depth
    for _ in range(54):
        h = (low + high) / 2
        more = np.hypot(radius, 2 * depth - h) - np.hypot(radius, h) > excess
        low, high = np.where(more, h, low), np.where(more, high, h)
    slant = np.hypot(radius, h)
    aim = np.radians(window["b"][0][0])
    elevation = np.arctan2(h, radius)
    u, v = caps(direct, aim, elevation)
    x, y = caps(echo, aim, np.arctan2(2 * depth - h, radius))
    physical = (np.hypot(radius, 2 * depth) - radius > excess) & (h > 0) & (h < depth)
    start = np.where(physical, np.maximum(u, x), np.inf)
    end = np.minimum(v, y)
    finish = caps(window["b"], aim, elevation)
    return np.array(times), h, slant, start, end, finish


def longest(times, h, slant, start, end, finish, speed):
    """Relax the common angle to bound prefixes, then enforce it backwards."""
    times = (times - times[0]) / FS
    allowed = start <= end
    prefix = allowed.astype(int)
    edges = []
    for j in range(len(times)):
        dt = times[j] - times[:j] - (slant[:, j, None] - slant[:, :j]) / C
        step = (dt > 0) & (np.abs(h[:, j, None] - h[:, :j]) <= speed * dt)
        edges.append(step)
        prefix[:, j] += allowed[:, j] * (step * prefix[:, :j]).max(axis=1, initial=0)
    terminal = np.maximum(start, finish[0]) <= np.minimum(end, finish[1])
    bound = prefix * terminal
    best, solution = (), None

    def extend(r, j, left, right, tail):
        nonlocal best, solution
        if prefix[r, j] + len(tail) <= len(best):
            return
        left, right = max(left, start[r, j]), min(right, end[r, j])
        if left > right:
            return
        chain = (j,) + tail
        if len(chain) > len(best):
            best, solution = chain, (r, (left + right) / 2, chain)
        for i in range(j - 1, -1, -1):
            if edges[j][r, i] and prefix[r, i] and prefix[r, i] + len(chain) > len(best):
                extend(r, i, left, right, chain)

    for index in np.argsort(-bound.ravel(), kind="stable"):
        if bound.flat[index] <= len(best):
            break
        r, j = np.unravel_index(index, bound.shape)
        extend(r, j, finish[0][r, j], finish[1][r, j], ())
    return solution


def common_radii(start, end, finish):
    """All pairs and the later B share an azimuth. The last package stays fixed."""
    low = np.maximum(start.max(axis=1), finish[0][:, -1])
    high = np.minimum(end.min(axis=1), finish[1][:, -1])
    return low <= high


def full_orders(times, h, slant, start, end, finish, speed, orders):
    """Retest motion for each order at every geometrically feasible radius."""
    common = common_radii(start, end, finish)
    passed = np.zeros(len(orders), bool)
    gaps = np.diff(times) / FS
    for r in np.flatnonzero(common):
        elapsed = gaps - np.diff(slant[r, orders], axis=1) / C
        ok = (elapsed > 0) & (np.abs(np.diff(h[r, orders], axis=1)) <= speed * elapsed)
        passed |= ok.all(axis=1)
    return passed


def verify_path(window, depth, speed, solution):
    """Check a positive solution with closed-form heights and scalar dot products."""
    assert solution is not None, "Expected at least one compatible pair"
    r, offset, chain = solution
    radius = float(RADII[r])
    bearing = math.radians(window["b"][0][0]) + offset
    assert chain and tuple(sorted(set(chain))) == chain

    def check(readings, height):
        el = math.atan2(height, radius)
        for az, level in readings:
            angle = bearing - math.radians(az)
            obs = math.radians(level)
            dot = math.sin(el) * math.sin(obs) + math.cos(el) * math.cos(obs) * math.cos(angle)
            assert dot >= math.cos(math.radians(5))

    previous = None
    for i in chain:
        tick, delay, direct, echo = window["anchors"][i]
        d = delay * C / (2 * FS)
        h = depth - d * math.sqrt(1 + radius**2 / (depth**2 - d**2))
        assert 0 < h < depth
        b = math.hypot(radius, h)
        assert abs(math.hypot(radius, 2 * depth - h) - b - 2 * d) < 1e-8
        check(direct, h)
        check(echo, 2 * depth - h)
        emitted = tick / FS - b / C
        if previous is not None:
            t0, h0 = previous
            assert emitted > t0 and abs(h - h0) <= speed * (emitted - t0)
        previous = emitted, h
    check(window["b"], h)


def order_cost(g, speed):
    """Verify edgewise dominance on this grid before counting complete orders."""
    _, h, slant, start, end, finish = g
    feasible = common_radii(start, end, finish)
    assert feasible.any()
    height, distance = h[feasible], slant[feasible]
    cost = (
        np.abs(height[:, None, :] - height[:, :, None]) / speed
        + (distance[:, None, :] - distance[:, :, None]) / C
    )
    assert np.all(cost >= cost[0])
    return cost[0]


def count_orders(cost, gaps):
    """Count labelled interior orders. The two endpoint packages cannot move."""
    n = len(gaps) + 1
    assert 2 <= n <= 15  # only the full fits in this audit

    @cache
    def ways(i, remaining):
        if not remaining:
            return int(cost[i, -1] <= gaps[-1])
        k = n - 2 - remaining.bit_count()
        return sum(
            ways(j, remaining ^ (1 << j))
            for j in range(1, n - 1)
            if remaining & (1 << j) and cost[i, j] <= gaps[k]
        )

    total = ways(0, (1 << (n - 1)) - 2)
    ways.cache_clear()
    return total


def audit(window, rng):
    n = len(window["anchors"])
    orders = np.stack(
        [np.arange(n)]
        + [np.r_[0, rng.permutation(np.arange(1, n - 1)), n - 1] for _ in range(199)]
    )
    grids = [geometry(window, d) for d in DEPTHS]
    result = {"n": n}
    draws = {}
    for speed in LIMITS:
        both = np.ones(len(orders), bool)
        lengths = []
        for depth, g in zip(DEPTHS, grids, strict=True):
            path = longest(*g, speed)
            verify_path(window, depth, speed, path)
            kept = len(path[2])
            result[f"kept_{depth}_{speed}"] = kept
            lengths.append(kept)
            passed = full_orders(*g, speed, orders)
            assert passed[0] == (kept == n)
            both &= passed
        draws[speed] = both[1:]
        result[f"all_{speed}"] = int(both[0])
        result[f"majority_{speed}"] = int(2 * min(lengths) > n)
        result[f"shuffled_{speed}"] = int(both[1:].sum())

    # Additional diagnostic only for windows fitting all pairs at 20 m/s.
    if result["all_20"]:
        gaps = np.diff(grids[0][0]) / FS
        for speed in LIMITS:
            cost = np.maximum(*(order_cost(g, speed) for g in grids))
            matches = (cost[orders[:, :-1], orders[:, 1:]] <= gaps).all(axis=1)
            assert np.array_equal(matches[1:], draws[speed])
            assert matches[0] == result[f"all_{speed}"]
            count = count_orders(cost, gaps)
            if n <= 9:
                brute = np.array([(0, *p, n - 1) for p in permutations(range(1, n - 1))])
                direct = np.logical_and.reduce([full_orders(*g, speed, brute) for g in grids])
                assert count == direct.sum()
            result[f"orders_{speed}"] = count
        result["possible"] = math.factorial(n - 2)
    return result, draws


def run(data):
    rng = np.random.default_rng(440028)
    totals = {v: np.zeros(199, int) for v in LIMITS}
    rows = []
    for box, window in recover(data):
        row = {k: box[k] for k in ("phase", "index", "day", "file")}
        values, draws = audit(window, rng)
        row.update(values)
        rows.append(row)
        for v in LIMITS:
            totals[v] += draws[v]
    fields = ["phase", "index", "day", "file", "n"]
    fields.extend(f"kept_{d}_{v}" for d in DEPTHS for v in LIMITS)
    fields.extend(f"{k}_{v}" for v in LIMITS for k in ("all", "majority", "shuffled"))
    writer = csv.DictWriter(
        sys.stdout, [*fields, "orders_20", "orders_5", "possible"], lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)
    days = {r["day"] for r in rows}
    print("Windows, days, pairs", len(rows), len(days), sum(r["n"] for r in rows))
    for v in LIMITS:
        print(
            "Limit",
            v,
            "totals by depth",
            *[sum(r[f"kept_{d}_{v}"] for r in rows) for d in DEPTHS],
        )
        print(
            "Full windows per shuffle, frequency", sorted(Counter(totals[v].tolist()).items())
        )
        print("Omit, remaining, full, full dates, majority")
        for day in ["none", *sorted(days)]:
            keep = [r for r in rows if r["day"] != day]
            full = [r for r in keep if r[f"all_{v}"]]
            print(
                day,
                len(keep),
                len(full),
                len({r["day"] for r in full}),
                sum(r[f"majority_{v}"] for r in keep),
            )
    return rows


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    run(cli.parse_args().data)
